"""OnyxMirror - phone screen viewer.
Eta OnyxMirror.py (control panel) theke chalu hoy.
Developer: Zetheres Maverick  |  https://t.me/Zetheres  |  https://zetheres.pages.dev/
"""
import argparse
import ctypes
import json
import os
import queue
import socket
import struct
import subprocess
import sys
import threading
import time

import av
import numpy as np
import pygame
import sounddevice as sd

# ================= Setting =================
FROZEN = getattr(sys, "frozen", False)
if FROZEN:
    # installed: <app>\viewer\OnyxViewer.exe, adb.exe/scrcpy-server <app> folder-e
    DIR = os.path.dirname(os.path.dirname(sys.executable))
else:
    DIR = os.path.dirname(os.path.abspath(__file__))
ADB = os.path.join(DIR, "adb.exe")
SERVER = os.path.join(DIR, "scrcpy-server")
VERSION = "5.0.1"      # scrcpy-server er version, mil thakte hobe
PORT = 27183
SCID = "1a2b3c4d"
SHOT_DIR = os.path.join(os.path.expanduser("~"), "Pictures", "OnyxMirror")
REC_DIR = os.path.join(os.path.expanduser("~"), "Videos", "OnyxMirror")
ICON_PNG = os.path.join(DIR, "assets", "icon.png")
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)

parser = argparse.ArgumentParser()
parser.add_argument("--serial", default="")
parser.add_argument("--audio-source", default="output", choices=["output", "playback"])
parser.add_argument("--audio-dup", action="store_true")
parser.add_argument("--stay-awake", action="store_true")
parser.add_argument("--max-size", type=int, default=0)   # 0 = original (full) resolution
parser.add_argument("--bitrate", type=int, default=16_000_000)
parser.add_argument("--fps", type=int, default=60)
ARGS = parser.parse_args()

# "phone-eo sound bajano" (audio_dup) shudhu playback source-er sathe kaaj kore
if ARGS.audio_dup and ARGS.audio_source != "playback":
    ARGS.audio_source = "playback"

ADB_CMD = [ADB] + (["-s", ARGS.serial] if ARGS.serial else [])

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ---- Android key code / meta ----
KEY_HOME, KEY_BACK, KEY_POWER = 3, 4, 26
KEY_VOL_UP, KEY_VOL_DOWN, KEY_APP_SWITCH = 24, 25, 187
KEY_WAKEUP = 224
META_SHIFT, META_ALT, META_CTRL = 0x41, 0x12, 0x3000
TOUCH_DOWN, TOUCH_UP, TOUCH_MOVE = 0, 1, 2
SPECIAL_KEYS = {
    pygame.K_RETURN: 66, pygame.K_KP_ENTER: 66, pygame.K_BACKSPACE: 67,
    pygame.K_DELETE: 112, pygame.K_TAB: 61, pygame.K_ESCAPE: KEY_BACK,
    pygame.K_UP: 19, pygame.K_DOWN: 20, pygame.K_LEFT: 21, pygame.K_RIGHT: 22,
    pygame.K_HOME: 122, pygame.K_END: 123, pygame.K_PAGEUP: 92, pygame.K_PAGEDOWN: 93,
}

state = {
    "disp": None, "disp_view": (0, 0), "view": (0, 0), "last_frame": None,
    "frame_id": 0, "size": (0, 0),
    "control": False, "blocked": False,
    "audio_packets": 0, "audio_last": 0.0,
}
cmd_q = queue.Queue()
clip_q = queue.Queue()
ctx = {"ctl": None, "display_off": False}


# ================= Panel-er sathe kotha =================
_out_lock = threading.Lock()


def log(msg):
    with _out_lock:
        print(msg, flush=True)


def emit(tag, payload=""):
    with _out_lock:
        print(f"@@{tag} {payload}", flush=True)


def stdin_reader():
    try:
        for line in sys.stdin:
            cmd_q.put(line.strip())
    except Exception:
        pass
    cmd_q.put("quit")      # panel bondho hole amio bondho


# ================= PC clipboard (Windows) =================
if sys.platform == "win32":
    from ctypes import wintypes
    _user32 = ctypes.WinDLL("user32", use_last_error=True)
    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _user32.OpenClipboard.argtypes = [wintypes.HWND]
    _user32.OpenClipboard.restype = wintypes.BOOL
    _user32.CloseClipboard.restype = wintypes.BOOL
    _user32.EmptyClipboard.restype = wintypes.BOOL
    _user32.GetClipboardData.argtypes = [wintypes.UINT]
    _user32.GetClipboardData.restype = wintypes.HANDLE
    _user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    _user32.SetClipboardData.restype = wintypes.HANDLE
    _kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    _kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    _kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    _kernel32.GlobalLock.restype = wintypes.LPVOID
    _kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    _kernel32.GlobalUnlock.restype = wintypes.BOOL
    CF_UNICODETEXT = 13

    def _open_clip():
        for _ in range(20):
            if _user32.OpenClipboard(None):
                return True
            time.sleep(0.01)
        return False

    def clip_get():
        if not _open_clip():
            return ""
        try:
            h = _user32.GetClipboardData(CF_UNICODETEXT)
            if not h:
                return ""
            p = _kernel32.GlobalLock(h)
            if not p:
                return ""
            try:
                return ctypes.wstring_at(p)
            finally:
                _kernel32.GlobalUnlock(h)
        finally:
            _user32.CloseClipboard()

    def clip_set(text):
        data = (text + "\0").encode("utf-16-le")
        if not _open_clip():
            return
        try:
            _user32.EmptyClipboard()
            h = _kernel32.GlobalAlloc(0x0002, len(data))     # GMEM_MOVEABLE
            p = _kernel32.GlobalLock(h)
            ctypes.memmove(p, data, len(data))
            _kernel32.GlobalUnlock(h)
            _user32.SetClipboardData(CF_UNICODETEXT, h)
        finally:
            _user32.CloseClipboard()
else:
    def clip_get():
        return ""

    def clip_set(text):
        pass


# ================= adb / server =================
def run_adb(*args, check=True):
    r = subprocess.run(ADB_CMD + list(args), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", creationflags=NOWIN)
    if check and r.returncode != 0:
        raise RuntimeError(f"adb {' '.join(args)} failed: {r.stderr.strip() or r.stdout.strip()}")
    return r


def start_server():
    run_adb("shell", "pkill -f com.genymobile.scrcpy.Server", check=False)
    run_adb("forward", "--remove", f"tcp:{PORT}", check=False)
    run_adb("push", SERVER, "/data/local/tmp/scrcpy-server.jar")
    run_adb("forward", f"tcp:{PORT}", f"localabstract:scrcpy_{SCID}")
    opts = [
        f"scid={SCID}", "tunnel_forward=true",
        "audio=true", "audio_codec=opus", f"audio_source={ARGS.audio_source}",
        "control=true", "send_dummy_byte=true", "send_frame_meta=true",
        f"max_size={ARGS.max_size}", f"max_fps={ARGS.fps}",
        f"video_bit_rate={ARGS.bitrate}",
    ]
    if ARGS.audio_dup:
        opts.append("audio_dup=true")
    if ARGS.stay_awake:
        opts.append("stay_awake=true")
    cmd = (
        "CLASSPATH=/data/local/tmp/scrcpy-server.jar "
        f"app_process / com.genymobile.scrcpy.Server {VERSION} " + " ".join(opts)
    )
    return subprocess.Popen(
        ADB_CMD + ["shell", cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace", creationflags=NOWIN,
    )


def pump_server_log(proc):
    try:
        for line in proc.stdout:
            line = line.rstrip()
            if not line:
                continue
            log(line)
            if "INJECT_EVENTS" in line or "Security Settings" in line:
                state["blocked"] = True
    except Exception:
        pass


def recv_exact(sock, n):
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("connection bondho")
        buf += chunk
    return buf


def connect_one(name, first=False):
    for _ in range(300):
        try:
            s = socket.create_connection(("127.0.0.1", PORT))
            if first:
                s.settimeout(2)
                dummy = s.recv(1)
                s.settimeout(None)
                if not dummy:
                    s.close()
                    time.sleep(0.05)
                    continue
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            log(f"[{name}] connected")
            return s
        except (OSError, socket.timeout):
            time.sleep(0.05)
    raise RuntimeError(f"Could not connect to phone server ({name})")


# ================= Control (touch / key / clipboard) =================
class Control:
    def __init__(self, sock):
        self.sock = sock
        self.lock = threading.Lock()
        self.seq = 0

    def send(self, data):
        try:
            with self.lock:
                self.sock.sendall(data)
        except OSError:
            pass

    def key(self, keycode, meta=0):
        self.send(struct.pack(">BBiii", 0, 0, keycode, 0, meta))   # down
        self.send(struct.pack(">BBiii", 0, 1, keycode, 0, meta))   # up

    def text(self, text):
        raw = text.encode("utf-8")[:300]
        self.send(struct.pack(">BI", 1, len(raw)) + raw)

    def touch(self, action, x, y, w, h):
        pressure = 0 if action == TOUCH_UP else 0xFFFF
        buttons = 0 if action == TOUCH_UP else 1
        action_button = 0 if action == TOUCH_MOVE else 1
        self.send(struct.pack(">BBqiiHHHII", 2, action, -1, x, y, w, h,
                              pressure, action_button, buttons))

    def scroll(self, x, y, w, h, hs, vs):
        def fp(v):
            return int(max(-16.0, min(16.0, v)) / 16.0 * 32767)
        self.send(struct.pack(">BiiHHhhI", 3, x, y, w, h, fp(hs), fp(vs), 0))

    def notif_panel(self):
        self.send(struct.pack(">B", 5))

    def display_power(self, on):
        self.send(struct.pack(">BB", 10, 1 if on else 0))

    def get_clipboard(self, copy_key):
        # copy_key: 0 = shudhu porbe, 1 = phone-e COPY chapbe, 2 = CUT chapbe
        self.send(struct.pack(">BB", 8, copy_key))

    def set_clipboard(self, text, paste):
        raw = text.encode("utf-8")[:200000]
        self.seq += 1
        self.send(struct.pack(">BqBI", 9, self.seq, 1 if paste else 0, len(raw)) + raw)


def device_reader(sock):
    """Phone theke ashha message: clipboard (phone-e copy korle PC-te ashbe)."""
    try:
        while True:
            t = recv_exact(sock, 1)[0]
            if t == 0:                                   # clipboard text
                n = struct.unpack(">I", recv_exact(sock, 4))[0]
                clip_q.put(recv_exact(sock, n).decode("utf-8", "replace"))
            elif t == 1:                                 # clipboard ack
                recv_exact(sock, 8)
            elif t == 2:                                 # uhid output
                _id, size = struct.unpack(">HH", recv_exact(sock, 4))
                recv_exact(sock, size)
            else:
                break
    except Exception:
        pass


# ================= Audio =================
class AudioPlayer:
    def __init__(self):
        self.buf = bytearray()
        self.lock = threading.Lock()
        self.muted = False
        self.stream = None
        self.max_bytes = int(48000 * 4 * 0.25)
        self.keep_bytes = int(48000 * 4 * 0.08)

    def start(self):
        self.stream = sd.OutputStream(
            samplerate=48000, channels=2, dtype="int16",
            latency="low", callback=self._callback,
        )
        self.stream.start()

    def stop(self):
        try:
            if self.stream:
                self.stream.stop()
                self.stream.close()
        except Exception:
            pass

    def _callback(self, outdata, frames, time_info, status):
        need = frames * 4
        with self.lock:
            have = len(self.buf)
            if have >= need:
                chunk = bytes(self.buf[:need])
                del self.buf[:need]
            else:
                chunk = bytes(self.buf) + bytes(need - have)
                self.buf.clear()
        outdata[:] = np.frombuffer(chunk, dtype=np.int16).reshape(-1, 2)

    def push(self, pcm):
        if self.muted:
            return
        data = pcm.tobytes()
        with self.lock:
            self.buf += data
            if len(self.buf) > self.max_bytes:
                del self.buf[: len(self.buf) - self.keep_bytes]


player = AudioPlayer()


def audio_reader(sock):
    try:
        recv_exact(sock, 4)
        codec = av.CodecContext.create("libopus", "r")
        player.start()
        log("[audio] started")
        first = True
        err_shown = False
        while True:
            header = recv_exact(sock, 12)
            size = struct.unpack(">I", header[8:])[0]
            data = recv_exact(sock, size)
            state["audio_packets"] += 1
            state["audio_last"] = time.time()
            if first:
                first = False
                codec.extradata = data
                continue
            try:
                for frame in codec.decode(av.Packet(data)):
                    pcm = frame.to_ndarray()
                    if frame.format.is_planar:
                        pcm = pcm.T
                    else:
                        pcm = pcm.reshape(-1, 2)
                    if pcm.dtype != np.int16:
                        pcm = (np.clip(pcm, -1, 1) * 32767).astype(np.int16)
                    player.push(np.ascontiguousarray(pcm))
            except Exception as e:
                if not err_shown:
                    log("[audio] decode error: " + repr(e))
                    err_shown = True
    except Exception as e:
        log("[audio] ERROR: " + repr(e))


# ================= Recorder (video) =================
class Recorder:
    FPS = 30

    def __init__(self):
        self.lock = threading.Lock()
        self.container = None
        self.stream = None
        self.t0 = 0.0
        self.last_pts = -1
        self.path = ""
        self.src_size = (0, 0)

    @property
    def active(self):
        return self.container is not None

    def start(self, w, h):
        os.makedirs(REC_DIR, exist_ok=True)
        path = os.path.join(REC_DIR, time.strftime("rec_%Y%m%d_%H%M%S.mp4"))
        c = av.open(path, "w")
        try:
            s = c.add_stream("libx264", rate=self.FPS)
            s.options = {"preset": "ultrafast", "crf": "23"}
        except Exception:
            s = c.add_stream("mpeg4", rate=self.FPS)
        s.width = w - (w % 2)
        s.height = h - (h % 2)
        s.pix_fmt = "yuv420p"
        with self.lock:
            self.container, self.stream, self.path = c, s, path
            self.src_size = (w, h)
            self.t0, self.last_pts = time.time(), -1
        return path

    def write(self, frame):
        if not self.container:
            return
        with self.lock:
            if not self.container:
                return
            pts = int((time.time() - self.t0) * self.FPS)
            if pts <= self.last_pts:
                return
            self.last_pts = pts
            vf = frame.reformat(width=self.stream.width, height=self.stream.height,
                                format="yuv420p")
            vf.pts = pts
            for p in self.stream.encode(vf):
                self.container.mux(p)

    def stop(self):
        with self.lock:
            if not self.container:
                return ""
            try:
                for p in self.stream.encode(None):
                    self.container.mux(p)
                self.container.close()
            except Exception as e:
                log("[rec] close error: " + repr(e))
            path = self.path
            self.container = self.stream = None
            return path


rec = Recorder()


# ================= Video =================
def new_decoder():
    c = av.CodecContext.create("h264", "r")
    try:
        c.thread_type = "SLICE"          # kom delay
    except Exception:
        pass
    try:
        c.options = {"flags": "low_delay"}
    except Exception:
        pass
    return c


def render_frame(frame, view):
    """Frame ke window-er size-e (swscale diye, druto) rgb array banay."""
    fw, fh = frame.width, frame.height
    vw, vh = view
    if vw > 0 and vh > 0:
        scale = min(vw / fw, vh / fh)
        tw, th = max(2, int(fw * scale)), max(2, int(fh * scale))
    else:
        tw, th = fw, fh
    if (tw, th) == (fw, fh):
        rgb = frame.reformat(format="rgb24")
    else:
        rgb = frame.reformat(width=tw, height=th, format="rgb24")
    # row padding thakle array contiguous na-o hote pare, pygame-er jonno contiguous lage
    return np.ascontiguousarray(rgb.to_ndarray()), (fw, fh)


def video_reader(sock):
    try:
        recv_exact(sock, 64)    # device name
        recv_exact(sock, 4)     # codec id
        log("[video] started")
        codec = new_decoder()
        while True:
            header = recv_exact(sock, 12)
            if header[0] & 0x80:
                # session packet: rotation/size bodlale ashe, decoder notun kore nai
                codec = new_decoder()
                continue
            size = struct.unpack(">I", header[8:])[0]
            data = recv_exact(sock, size)
            for packet in codec.parse(data):
                for frame in codec.decode(packet):
                    state["size"] = (frame.width, frame.height)
                    view = state["view"]
                    state["disp"] = render_frame(frame, view)
                    state["disp_view"] = view
                    state["last_frame"] = frame
                    state["frame_id"] += 1
                    if rec.active:
                        try:
                            if rec.src_size != state["size"]:
                                log("[rec] orientation changed, new file")
                                rec.stop()
                                rec.start(*state["size"])
                            rec.write(frame)
                        except Exception as e:
                            log("[rec] ERROR: " + repr(e))
                            rec.stop()
    except Exception as e:
        log("[video] ERROR: " + repr(e))


def take_screenshot():
    frame = state["last_frame"]
    if frame is None:
        return None
    os.makedirs(SHOT_DIR, exist_ok=True)
    path = os.path.join(SHOT_DIR, time.strftime("shot_%Y%m%d_%H%M%S.png"))
    arr = frame.to_ndarray(format="rgb24")
    h, w = arr.shape[:2]
    pygame.image.save(pygame.image.frombuffer(arr.tobytes(), (w, h), "RGB"), path)
    return path


def audio_status():
    if state["audio_packets"] == 0:
        return "waiting"
    if time.time() - state["audio_last"] > 2:
        return "no_data"
    return "ok"


# ================= Main =================
def main():
    proc = None
    try:
        emit("STATUS", "starting")
        proc = start_server()
        threading.Thread(target=pump_server_log, args=(proc,), daemon=True).start()
        video_sock = connect_one("video", first=True)
        audio_sock = connect_one("audio")
        control_sock = connect_one("control")
        ctl = Control(control_sock)
        ctx["ctl"] = ctl

        threading.Thread(target=device_reader, args=(control_sock,), daemon=True).start()
        threading.Thread(target=video_reader, args=(video_sock,), daemon=True).start()
        threading.Thread(target=audio_reader, args=(audio_sock,), daemon=True).start()
        threading.Thread(target=stdin_reader, daemon=True).start()

        pygame.init()
        pygame.key.set_repeat(400, 40)
        try:
            pygame.display.set_icon(pygame.image.load(ICON_PNG))
        except Exception:
            pass
        font = pygame.font.Font(None, 24)       # default font: SysFont-er moto slow na
        clock = pygame.time.Clock()

        ui = {"dragging": False, "lx": 0, "ly": 0, "display_off": False,
              "toast": ("", 0.0), "off_toast": 0.0, "last_act": time.time()}
        clip = {"last": ""}
        cache = {"id": -1, "surf": None, "keep": None, "fsize": None}
        screen = None
        running = True
        ready_sent = False
        pub = {"t": 0.0}

        def toast(text):
            ui["toast"] = (text, time.time() + 2.5)
            emit("TOAST", text)

        def need_control():
            if not state["control"]:
                toast("Control is OFF")
                return False
            return True

        def push_clipboard(paste):
            text = clip_get()
            if not text:
                return False
            clip["last"] = text
            ctl.set_clipboard(text, paste)
            return True

        def do_action(cmd):
            parts = cmd.split()
            if not parts:
                return
            name = parts[0]
            d0 = state["disp"]
            w, h = d0[1] if d0 is not None else (1, 1)
            if name == "control":
                new = (parts[1] == "1") if len(parts) > 1 else (not state["control"])
                state["control"] = new
                if len(parts) == 1:                 # hotkey diye toggle: panel-ke janiye dao
                    emit("CONTROL", "1" if new else "0")
                if not new and ui["dragging"]:
                    ctl.touch(TOUCH_UP, ui["lx"], ui["ly"], w, h)
                    ui["dragging"] = False
                toast("Control ON" if new else "Control OFF")
            elif name in ("back", "home", "recent", "volup", "voldown", "power"):
                if need_control():
                    code = {"back": KEY_BACK, "home": KEY_HOME, "recent": KEY_APP_SWITCH,
                            "volup": KEY_VOL_UP, "voldown": KEY_VOL_DOWN,
                            "power": KEY_POWER}[name]
                    ctl.key(code)
            elif name == "notif":
                if need_control():
                    ctl.notif_panel()
            elif name == "screenoff":
                if need_control():
                    ui["display_off"] = not ui["display_off"]
                    ctx["display_off"] = ui["display_off"]
                    ctl.display_power(not ui["display_off"])
            elif name == "shot":
                path = take_screenshot()
                toast("Saved: " + os.path.basename(path) if path else "No frame yet")
            elif name == "rec":
                if rec.active:
                    path = rec.stop()
                    toast("Saved: " + os.path.basename(path))
                elif d0 is not None:
                    try:
                        rec.start(w, h)
                        toast("Recording started")
                    except Exception as e:
                        toast("Record error: " + str(e)[:40])
                        log("[rec] start error: " + repr(e))
            elif name == "mute":
                player.muted = not player.muted
                if player.muted:
                    with player.lock:
                        player.buf.clear()
                toast("Sound muted" if player.muted else "Sound ON")
            elif name == "fullscreen":
                try:
                    pygame.display.toggle_fullscreen()
                except Exception:
                    pass
            ui["last_act"] = time.time()
            pub["t"] = 0.0     # panel-ke sathe sathe notun state pathao

        while running:
            # ---- panel theke command ----
            while True:
                try:
                    cmd = cmd_q.get_nowait()
                except queue.Empty:
                    break
                if cmd == "quit":
                    running = False
                else:
                    do_action(cmd)

            # ---- phone clipboard -> PC clipboard ----
            while True:
                try:
                    text = clip_q.get_nowait()
                except queue.Empty:
                    break
                if text and text != clip["last"]:
                    clip["last"] = text
                    clip_set(text)
                    toast("Phone clipboard copied to PC")

            if proc.poll() is not None:
                emit("ERROR", "Phone server stopped (cable unplugged or USB debugging turned off?)")
                break

            disp = state["disp"]
            fid = state["frame_id"]
            if disp is not None:
                fw, fh = disp[1]
                if cache["fsize"] != (fw, fh):
                    # prothombar ba portrait/landscape bodlale window fit kori
                    try:
                        dw, dh = pygame.display.get_desktop_sizes()[0]
                    except Exception:
                        dw, dh = 1366, 768
                    sc = min(1.0, dh * 0.85 / fh, dw * 0.85 / fw)
                    screen = pygame.display.set_mode(
                        (max(int(fw * sc), 200), max(int(fh * sc), 200)),
                        pygame.RESIZABLE)
                    pygame.display.set_caption("OnyxMirror - Phone Screen")
                    cache["fsize"] = (fw, fh)
                    cache["id"] = -1
                    ui["dragging"] = False
                if not ready_sent:
                    ready_sent = True
                    emit("READY")

            if screen is not None:
                screen = pygame.display.get_surface()
                W, H = screen.get_size()
                state["view"] = (W, H)
                # window size bodlale (ba screen static thakle-o) abar scale kori
                if state["disp_view"] != (W, H) and state["last_frame"] is not None:
                    try:
                        state["disp"] = render_frame(state["last_frame"], (W, H))
                        state["disp_view"] = (W, H)
                        state["frame_id"] += 1
                        disp = state["disp"]
                        fid = state["frame_id"]
                    except Exception:
                        pass
                arr_d, (w, h) = disp
                th, tw = arr_d.shape[:2]
                scale = tw / w
                vx, vy = (W - tw) // 2, (H - th) // 2

            def to_phone(pos, clamp=False):
                x, y = (pos[0] - vx) / scale, (pos[1] - vy) / scale
                if not clamp and not (0 <= x < w and 0 <= y < h):
                    return None
                return min(max(int(x), 0), w - 1), min(max(int(y), 0), h - 1)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    continue
                if screen is None:
                    continue

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if not state["control"]:
                        if time.time() - ui["off_toast"] > 4:
                            ui["off_toast"] = time.time()
                            toast("Control is OFF  (Ctrl+Shift+T or panel switch)")
                        continue
                    p = to_phone(event.pos)
                    if p is None:
                        continue
                    ui["last_act"] = time.time()
                    if event.button == 1:
                        ui["dragging"] = True
                        ui["lx"], ui["ly"] = p
                        ctl.touch(TOUCH_DOWN, p[0], p[1], w, h)
                    elif event.button == 3:
                        ctl.key(KEY_BACK)
                    elif event.button == 2:
                        ctl.key(KEY_HOME)

                elif event.type == pygame.MOUSEMOTION:
                    if ui["dragging"] and state["control"]:
                        p = to_phone(event.pos, clamp=True)
                        ui["lx"], ui["ly"] = p
                        ctl.touch(TOUCH_MOVE, p[0], p[1], w, h)
                        ui["last_act"] = time.time()
                    elif (state["control"] and not ui["display_off"]
                          and time.time() - ui["last_act"] > 30):
                        ctl.key(KEY_WAKEUP)         # phone ghumiye gele mouse sorale jagay
                        ui["last_act"] = time.time()

                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1 and ui["dragging"]:
                        ui["dragging"] = False
                        p = to_phone(event.pos, clamp=True)
                        ctl.touch(TOUCH_UP, p[0], p[1], w, h)

                elif event.type == pygame.WINDOWLEAVE:
                    if ui["dragging"]:                # drag-er shomoy mouse window-er baire gele
                        ui["dragging"] = False
                        ctl.touch(TOUCH_UP, ui["lx"], ui["ly"], w, h)

                elif event.type == pygame.WINDOWFOCUSGAINED:
                    if state["control"]:              # PC-te copy kora text phone-e ready rakhi
                        text = clip_get()
                        if text and text != clip["last"]:
                            push_clipboard(False)

                elif event.type == pygame.MOUSEWHEEL:
                    if state["control"]:
                        p = to_phone(pygame.mouse.get_pos())
                        if p is not None:
                            ctl.scroll(p[0], p[1], w, h, event.x, event.y)
                            ui["last_act"] = time.time()

                elif event.type == pygame.TEXTINPUT:
                    if state["control"]:
                        ctl.text(event.text)
                        ui["last_act"] = time.time()

                elif event.type == pygame.KEYDOWN:
                    mod = event.mod
                    ctrl = bool(mod & pygame.KMOD_CTRL)
                    shift = bool(mod & pygame.KMOD_SHIFT)
                    alt = bool(mod & pygame.KMOD_ALT)
                    key = event.key
                    if ctrl and shift:
                        # app hotkey: Ctrl+Shift+S/R/T/M
                        if key == pygame.K_s:
                            do_action("shot")
                        elif key == pygame.K_r:
                            do_action("rec")
                        elif key == pygame.K_t:
                            do_action("control")
                        elif key == pygame.K_m:
                            do_action("mute")
                    elif key == pygame.K_F11:
                        do_action("fullscreen")
                    elif state["control"]:
                        ui["last_act"] = time.time()
                        meta = (META_SHIFT if shift else 0) | (META_ALT if alt else 0)
                        if ctrl and not alt:
                            if key == pygame.K_c:
                                ctl.get_clipboard(1)          # phone-e Copy -> PC clipboard
                            elif key == pygame.K_x:
                                ctl.get_clipboard(2)          # phone-e Cut -> PC clipboard
                            elif key == pygame.K_v:
                                push_clipboard(True)          # PC clipboard -> phone-e Paste
                            elif pygame.K_a <= key <= pygame.K_z:
                                ctl.key(29 + key - pygame.K_a, META_CTRL | meta)   # Ctrl+A, Z, Y...
                            elif key in SPECIAL_KEYS:
                                ctl.key(SPECIAL_KEYS[key], META_CTRL | meta)
                        elif key in SPECIAL_KEYS:
                            ctl.key(SPECIAL_KEYS[key], meta)

            # ---- draw ----
            if screen is not None:
                screen.fill((12, 13, 16))
                if fid != cache["id"]:
                    cache["surf"] = pygame.image.frombuffer(arr_d, (tw, th), "RGB")
                    cache["keep"] = arr_d
                    cache["id"] = fid
                screen.blit(cache["surf"], (vx, vy))

                text, until = ui["toast"]
                if text and time.time() < until:
                    t = font.render(text, True, (255, 255, 255))
                    box = t.get_rect(midbottom=(W // 2, H - 14)).inflate(24, 12)
                    pygame.draw.rect(screen, (20, 22, 28), box, border_radius=10)
                    screen.blit(t, t.get_rect(center=box.center))
                pygame.display.flip()

            # ---- panel-ke status pathano ----
            now = time.time()
            if now - pub["t"] > 0.5:
                pub["t"] = now
                emit("STATE", json.dumps({
                    "control": state["control"],
                    "blocked": state["blocked"],
                    "audio": audio_status(),
                    "muted": player.muted,
                    "recording": rec.active,
                    "rec_secs": int(now - rec.t0) if rec.active else 0,
                    "screen_off": ui["display_off"],
                    "size": list(state["size"]),
                }))
            clock.tick(60)
    except Exception as e:
        emit("ERROR", str(e))
        log("[viewer] ERROR: " + repr(e))
    finally:
        try:
            if ctx["display_off"] and ctx["ctl"] is not None:
                ctx["ctl"].display_power(True)     # phone-er screen abar on kore dao
                time.sleep(0.2)
        except Exception:
            pass
        try:
            rec.stop()
            player.stop()
        except Exception:
            pass
        if proc is not None:
            try:
                proc.terminate()
            except Exception:
                pass
        run_adb("shell", "pkill -f com.genymobile.scrcpy.Server", check=False)
        run_adb("forward", "--remove", f"tcp:{PORT}", check=False)
        pygame.quit()


if __name__ == "__main__":
    main()
