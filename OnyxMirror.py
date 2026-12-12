"""OnyxMirror - control panel.
Android screen & audio mirroring over USB.
Developer: Zetheres Maverick
  Telegram: https://t.me/Zetheres
  Website : https://zetheres.pages.dev/
Chalate:  python OnyxMirror.py
"""
import hashlib
import json
import os
import queue
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import webbrowser

import customtkinter as ctk

APP_NAME = "OnyxMirror"
APP_VERSION = "1.0.3"
RELEASES_URL = "https://github.com/zetheres/OnyxMirror/releases/latest"
DOWNLOAD_URL = "https://github.com/zetheres/OnyxMirror/releases/download"
LATEST_API = "https://api.github.com/repos/zetheres/OnyxMirror/releases/latest"
DEV_NAME = "Zetheres Maverick"
TELEGRAM = "https://t.me/Zetheres"
WEBSITE = "https://zetheres.pages.dev/"

FROZEN = getattr(sys, "frozen", False)          # true hole installer-er exe theke chalche
DIR = (os.path.dirname(sys.executable) if FROZEN
       else os.path.dirname(os.path.abspath(__file__)))
ADB = os.path.join(DIR, "adb.exe")
SERVER = os.path.join(DIR, "scrcpy-server")
# installed version-e viewer alada exe, source version-e viewer.py
VIEWER = os.path.join(DIR, "viewer", "OnyxViewer.exe") if FROZEN else os.path.join(DIR, "viewer.py")
ASSETS = os.path.join(DIR, "assets")


def _user_folder(kind):
    """Program Files-e likha jay na, tai screenshot/recording user-er folder-e save hoy."""
    return os.path.join(os.path.expanduser("~"), kind, "OnyxMirror")


SHOT_DIR = _user_folder("Pictures")
REC_DIR = _user_folder("Videos")
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)

# ---------- Colors (dark theme) ----------
BG = "#0e1014"
CARD = "#161922"
CARD2 = "#1d212c"
BTN = "#252a37"
BTN_H = "#303748"
ACCENT = "#5b8cff"
ACCENT_H = "#4a78e6"
GREEN = "#2fa36b"
RED = "#e5484d"
RED_H = "#c93a3f"
WARN = "#f5a524"
TEXT = "#e8eaf0"
MUTED = "#8b93a7"

# ---------- Text ----------
STR = {'subtitle': 'Android screen & audio mirroring',
 'row_tools': 'Required files',
 'row_debug': 'USB debugging',
 'row_conn': 'Phone connection',
 'v_ready': 'Ready',
 'v_missing': 'Missing',
 'v_on': 'ON',
 'v_off': 'Not detected',
 'v_connected': 'Connected',
 'v_notconn': 'Not connected',
 'v_unauth': 'Waiting for permission',
 'v_offline': 'Offline',
 't_nophone': 'No phone detected',
 't_found': 'Phone found',
 't_stream': 'Mirroring is running',
 'h_tools': 'adb.exe, scrcpy-server and viewer.py must be in the same folder as this app. See '
            'README.txt.',
 'h_none': "Plug your phone in with a USB cable and turn on USB debugging. Open the 'How to "
           "connect' tab for step-by-step help.",
 'h_unauth': "Look at your phone screen and tap 'Allow' on the 'Allow USB debugging?' popup.",
 'h_offline': 'Unplug and re-plug the cable, then wait a few seconds.',
 'h_ready': 'All set! Press Start mirroring.',
 'h_starting': 'Starting... the first launch can take a few seconds.',
 'h_running': 'Use the controls below, or work directly in the phone window.',
 'btn_start': '▶  Start mirroring',
 'btn_stop': '■  Stop mirroring',
 'warn_blocked': "Touch control is blocked by your phone. Turn ON 'USB debugging (Security "
                 "settings)' in Developer options, then restart the phone.",
 'opt_title': 'Settings',
 'opt_res': 'Resolution',
 'opt_bit': 'Quality (bitrate)',
 'opt_fps': 'Frame rate',
 'opt_audio': 'Audio source',
 'opt_dup': 'Keep sound on the phone too (Android 13+)',
 'err_android13': 'Playback / phone sound needs Android 13 or newer.',
 'ctl_title': 'Phone controls',
 'ctl_switch': 'Touch & keyboard control',
 'open_shots': 'Screenshots folder',
 'open_recs': 'Recordings folder',
 'g1t': '1. Turn on Developer options',
 'g1b': "On your phone open Settings → About phone, then tap 'Build number' 7 times. You will "
        "see 'You are now a developer'.",
 'g2t': '2. Turn on USB debugging',
 'g2b': "Open Settings → (Additional settings →) Developer options and switch ON 'USB "
        "debugging'.",
 'g3t': '3. Xiaomi / Redmi / POCO only',
 'g3b': "Also switch ON 'USB debugging (Security settings)'. It is needed for touch control "
        'and may ask you to sign in to a Mi account. Restart the phone once afterwards.',
 'g4t': '4. Plug in the USB cable',
 'g4b': "Use a good data cable (not charge-only) and set the USB mode to 'File transfer'.",
 'g5t': '5. Allow this computer',
 'g5b': "When the phone shows 'Allow USB debugging?', tick 'Always allow' and tap Allow. The "
        'status on the Dashboard turns green: Connected.',
 'g6t': '6. Start mirroring',
 'g6b': "Press 'Start mirroring' on the Dashboard. The phone screen opens in a new window and "
        'the controls stay in this panel.',
 'gtt': 'Not detected? Try this',
 'gtb': '• Try another cable or USB port\n'
        "• USB mode must be 'File transfer'\n"
        '• Unplug and plug in again\n'
        "• Install your phone brand's USB driver on Windows\n"
        '• Make sure USB debugging is still ON',
 'about_desc': "Mirror your Android phone's screen and sound to your PC over USB, and control "
               'it with your mouse and keyboard.',
 'about_credit': 'Uses scrcpy-server by Genymobile (Apache License 2.0).',
 'about_dev': 'Developed by',
 'about_keys_t': 'Shortcuts (in the phone window)',
 'about_keys': 'Mouse: drag = swipe • wheel = scroll • right click = Back • middle click = '
               'Home\n'
               'Keyboard: type normally. Ctrl+A / C / X / V work, and copied text syncs '
               'between PC and phone.\n'
               'Ctrl+Shift+S screenshot • Ctrl+Shift+R record • Ctrl+Shift+T control on/off\n'
               'Ctrl+Shift+M mute • F11 fullscreen',
 'opt_awake': 'Keep phone screen awake while mirroring'}

PHONE_CTRL = {"back", "home", "recent", "volup", "voldown", "power", "notif", "screenoff"}
CONTROLS = [
    ("back", "Back"), ("home", "Home"), ("recent", "Recent apps"),
    ("volup", "Volume +"), ("voldown", "Volume −"), ("power", "Power"),
    ("notif", "Notifications"), ("screenoff", "Screen off"), ("fullscreen", "Fullscreen"),
    ("shot", "Screenshot"), ("rec", "Record"), ("mute", "Mute sound"),
]
RES_VALUES = ["Original (full)", "1920", "1280", "1024", "720"]
BIT_VALUES = ["8 Mbps", "16 Mbps", "24 Mbps", "32 Mbps"]
FPS_VALUES = ["30", "60"]
AUDIO_VALUES = ["Output (default)", "Playback (try if no sound)"]


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME}  -  by {DEV_NAME}")
        sh = self.winfo_screenheight()
        self.geometry(f"660x{min(860, sh - 90)}+80+20")
        self.minsize(560, 560)
        self.configure(fg_color=BG)

        self.i18n = []
        self.dev = {"state": "none", "serial": "", "name": "", "android": ""}
        self.proc = None
        self.q = queue.Queue()
        self.vstate = {}
        self.streaming = False
        self.last_error = ""
        self._toast_id = None
        self._stop = False
        self._props_serial = None
        self._props = ("", "")
        self._cfg_cache = {}
        self.want_control = False      # control-er sob sidhanto panel-er (single source of truth)
        self._ctl_sent = 0.0
        self._ctl_tries = 0
        self._blocked = False
        self._last_wrap = 0
        self._settings_open = False
        self.wrap_labels = []
        self._wrap_job = None

        self.up_btn = None
        self.up_win = None
        self._build()
        self.apply_lang()

        threading.Thread(target=self._monitor, daemon=True).start()
        self.after(250, self._set_icon)      # CTk nijer icon 200ms por bosay, tai deri kore
        self.after(150, self._pump)
        self.after(300, self._refresh)
        self.protocol("WM_DELETE_WINDOW", self._close)
        self.bind("<Configure>", self._on_resize)
        self.after(2000, self._check_update)

    # ---------------- helpers ----------------
    def _cfg(self, w, **kw):
        """Sudhu jokhon value bodlay tokhon-i configure kori (flicker/glitch komate)."""
        cache = self._cfg_cache.setdefault(id(w), {})
        changed = {k: v for k, v in kw.items() if k not in cache or cache[k] != v}
        if changed:
            w.configure(**changed)
            cache.update(changed)

    def _set_switch(self, sw, on):
        if bool(sw.get()) != bool(on):
            sw.select() if on else sw.deselect()

    def _on_resize(self, event):
        if event.widget is not self:
            return
        if self._wrap_job:
            self.after_cancel(self._wrap_job)
        self._wrap_job = self.after(120, self._apply_wrap)

    def _apply_wrap(self):
        wrap = max(260, self.winfo_width() - 130)
        if abs(wrap - self._last_wrap) < 24:
            return
        self._last_wrap = wrap
        for lbl in self.wrap_labels:
            self._cfg(lbl, wraplength=wrap)

    def t(self, key):
        return STR[key]

    def reg(self, widget, key):
        self.i18n.append((widget, key))
        return widget

    def apply_lang(self):
        for w, k in self.i18n:
            self._cfg(w, text=self.t(k))
        self._refresh_now()

    def _card(self, parent, color=CARD):
        return ctk.CTkFrame(parent, fg_color=color, corner_radius=14)

    def _load_logo(self, size):
        try:
            from PIL import Image
            img = Image.open(os.path.join(ASSETS, "logo.png"))
            return ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))
        except Exception:
            return None

    def _set_icon(self):
        try:
            self.iconbitmap(os.path.join(ASSETS, "icon.ico"))
        except Exception:
            pass

    def _font(self, size=13, bold=False):
        return ctk.CTkFont(size=size, weight="bold" if bold else "normal")

    # ---------------- UI ----------------
    # ---------- update ----------
    def _build_update(self, tab):
        card = self._card(tab)
        card.pack(fill="x", padx=6, pady=8)
        ctk.CTkLabel(card, text="Software update", font=self._font(20, True),
                     text_color=TEXT).pack(pady=(24, 4))
        ctk.CTkLabel(card, text=f"Installed version: v{APP_VERSION}", font=self._font(13),
                     text_color=MUTED).pack()
        self.check_status = ctk.CTkLabel(card, text="Click the button to check for a new version.",
                                         font=self._font(13), text_color=MUTED, wraplength=420)
        self.check_status.pack(padx=16, pady=16)
        self.check_btn = ctk.CTkButton(card, text="Check for updates", width=200, height=40,
                                       corner_radius=10, fg_color=ACCENT, hover_color=ACCENT_H,
                                       font=self._font(14, True),
                                       command=lambda: self._check_update(manual=True))
        self.check_btn.pack(pady=(0, 24))

    def _check_update(self, manual=False):
        if manual:
            self.check_btn.configure(state="disabled", text="Checking...")
            self.check_status.configure(text="Contacting GitHub...", text_color=MUTED)
        result = queue.Queue()

        def ver(text):
            parts = [int(x) for x in text.strip().lstrip("vV").split(".")]
            return tuple(parts + [0] * (3 - len(parts)))

        def fetch(url):
            req = urllib.request.Request(url, headers={"User-Agent": APP_NAME})
            return urllib.request.urlopen(req, timeout=15)

        def work():
            try:
                # API use korle IP proti limit thake, tai release page-er redirect theke tag nei
                with fetch(RELEASES_URL) as r:
                    final = r.geturl()
                tag = final.rsplit("/", 1)[-1]
                if "/releases/tag/" not in final or ver(tag) <= ver(APP_VERSION):
                    result.put("latest")
                    return
                name = f"{APP_NAME}_Setup_{tag.lstrip('vV')}.exe"
                base = f"{DOWNLOAD_URL}/{tag}/{name}"
                try:
                    fetch(base + ".sha256").close()
                except urllib.error.HTTPError as e:
                    if e.code != 404:
                        raise
                    result.put("building")  # workflow ekhono exe upload koreni
                    return
                notes = ""
                try:  # release note na pele-o update cholbe
                    with fetch(LATEST_API) as r:
                        notes = json.load(r).get("body") or ""
                except Exception:
                    pass
                result.put({"tag": tag, "name": name, "url": base,
                            "sha": base + ".sha256", "notes": notes})
            except Exception as e:
                result.put(f"error: {getattr(e, 'reason', e)}")

        def poll():
            try:
                info = result.get_nowait()
            except queue.Empty:
                self.after(500, poll)
                return
            new = isinstance(info, dict)
            if new:
                self.check_status.configure(text=f"New version {info['tag']} is available.",
                                            text_color=ACCENT)
                if self.up_btn is None:
                    self._show_banner(info)
                if str(self.up_btn.cget("state")) != "disabled":
                    self._show_popup(info)
            elif info == "latest":
                self.check_status.configure(text="You are using the latest version.",
                                            text_color=GREEN)
            elif info == "building":
                self.check_status.configure(text="A new version is being prepared. Try again soon.",
                                            text_color=WARN)
            elif manual:
                self.check_status.configure(text=f"Could not check.\n{info}",
                                            text_color=RED)
            if manual:
                self.check_btn.configure(state="normal", text="Check for updates")

        threading.Thread(target=work, daemon=True).start()
        poll()

    def _show_banner(self, info):
        """Update na howa porjonto ei notice app-e thakbe."""
        box = self._card(self, CARD2)
        box.configure(border_width=1, border_color=ACCENT)
        box.pack(fill="x", padx=20, pady=(2, 6), before=self.tabs)
        box.grid_columnconfigure(0, weight=1)
        self.up_text = ctk.CTkLabel(box, text=f"New version {info['tag']} is available",
                                    font=self._font(13, True), text_color=TEXT, anchor="w")
        self.up_text.grid(row=0, column=0, sticky="w", padx=14, pady=10)
        self.up_btn = ctk.CTkButton(box, text="Update now", width=110, fg_color=ACCENT,
                                    hover_color=ACCENT_H, font=self._font(13, True),
                                    command=lambda: self._start_update(info))
        self.up_btn.grid(row=0, column=1, padx=12, pady=10)
        self.up_bar = ctk.CTkProgressBar(box, progress_color=ACCENT)
        self.up_bar.set(0)

    def _show_popup(self, info):
        if self.up_win is not None and self.up_win.winfo_exists():
            self.up_win.focus()
            return
        win = self.up_win = ctk.CTkToplevel(self, fg_color=BG)
        win.title("Update available")
        win.geometry(f"420x360+{self.winfo_rootx() + 110}+{self.winfo_rooty() + 160}")
        win.resizable(False, False)
        win.transient(self)
        ctk.CTkLabel(win, text="Update available", font=self._font(22, True),
                     text_color=TEXT).pack(pady=(20, 2))
        ctk.CTkLabel(win, text=f"v{APP_VERSION}  \u2192  {info['tag']}",
                     font=self._font(13), text_color=ACCENT).pack()
        notes = ctk.CTkTextbox(win, height=170, fg_color=CARD, text_color=MUTED,
                               corner_radius=12, wrap="word", font=self._font(12))
        notes.pack(fill="x", padx=20, pady=12)
        # release note-er markdown chinho popup-e dekhabo na
        text = info["notes"].replace("**", "").replace("`", "").replace("\r", "")
        text = "\n".join(line.lstrip("# ") for line in text.split("\n")).strip()
        notes.insert("1.0", text or "Bug fixes and improvements.")
        notes.configure(state="disabled")

        def update():
            win.destroy()
            self._start_update(info)

        row = ctk.CTkFrame(win, fg_color="transparent")
        row.pack(fill="x", padx=20)
        ctk.CTkButton(row, text="Later", fg_color=BTN, hover_color=BTN_H,
                      command=win.destroy).pack(side="left", expand=True, fill="x", padx=(0, 6))
        ctk.CTkButton(row, text="Update now", fg_color=ACCENT, hover_color=ACCENT_H,
                      font=self._font(13, True),
                      command=update).pack(side="left", expand=True, fill="x", padx=(6, 0))
        win.after(200, lambda: win.winfo_exists() and win.grab_set())

    def _start_update(self, info):
        if not FROZEN:  # source (python) theke chalale install kora jabe na
            webbrowser.open(RELEASES_URL)
            return
        if str(self.up_btn.cget("state")) == "disabled":
            return
        self.up_btn.configure(state="disabled", text="Please wait")
        self.up_bar.grid(row=1, column=0, columnspan=2, sticky="ew", padx=14, pady=(0, 10))
        st = {"progress": 0.0, "path": None, "error": None}

        def work():
            try:
                headers = {"User-Agent": APP_NAME}
                req = urllib.request.Request(info["sha"], headers=headers)
                with urllib.request.urlopen(req, timeout=20) as r:
                    expected = r.read().decode("utf-8-sig").split()[0].lower()
                path = os.path.join(tempfile.mkdtemp(prefix="onyx_"), info["name"])
                digest, done = hashlib.sha256(), 0
                req = urllib.request.Request(info["url"], headers=headers)
                with urllib.request.urlopen(req, timeout=30) as r, open(path, "wb") as f:
                    total = int(r.headers.get("Content-Length") or 0)
                    while True:
                        chunk = r.read(262144)
                        if not chunk:
                            break
                        f.write(chunk)
                        digest.update(chunk)
                        done += len(chunk)
                        if total:
                            st["progress"] = done / total
                if digest.hexdigest() != expected:
                    raise ValueError("checksum mismatch")
                st["path"] = path
            except Exception as e:
                st["error"] = str(e)

        def poll():
            if st["error"]:
                self.up_bar.grid_remove()
                self.up_text.configure(text="Download failed. Check your internet.")
                self.up_btn.configure(state="normal", text="Try again")
                return
            if st["path"]:
                self.up_text.configure(text="Installing... app will restart")
                self.after(800, self._install_update, st["path"])
                return
            self.up_bar.set(st["progress"])
            self.up_text.configure(text=f"Downloading... {int(st['progress'] * 100)}%")
            self.after(150, poll)

        threading.Thread(target=work, daemon=True).start()
        poll()

    def _install_update(self, path):
        # cmd-er maddhome ektu deri kore chalai, jate app age bondho hoy
        subprocess.Popen(
            f'cmd /c ping -n 3 127.0.0.1 >nul & start "" "{path}" '
            '/SILENT /SUPPRESSMSGBOXES /NORESTART /RELAUNCH=1',
            creationflags=NOWIN)
        self._close()

    def _build(self):
        # header
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=20, pady=(16, 6))
        head.grid_columnconfigure(1, weight=1)
        self.logo_img = self._load_logo(46)
        if self.logo_img is not None:
            ctk.CTkLabel(head, image=self.logo_img, text="").grid(
                row=0, column=0, rowspan=2, padx=(0, 12))
        ctk.CTkLabel(head, text=APP_NAME, font=self._font(26, True),
                     text_color=TEXT, anchor="w").grid(row=0, column=1, sticky="w")
        sub = ctk.CTkLabel(head, text="", font=self._font(13), text_color=MUTED, anchor="w")
        self.reg(sub, "subtitle").grid(row=1, column=1, sticky="w")

        # footer (pack first so it stays at the bottom)
        foot = ctk.CTkFrame(self, fg_color="transparent")
        foot.pack(side="bottom", fill="x", padx=20, pady=(4, 10))
        ctk.CTkLabel(foot, text=f"Developed by {DEV_NAME}", font=self._font(12),
                     text_color=MUTED).pack(side="left")
        for label, url in (("Website", WEBSITE), ("Telegram", TELEGRAM)):
            ctk.CTkButton(foot, text=label, width=76, height=24, corner_radius=8,
                          fg_color="transparent", hover_color=BTN, text_color=ACCENT,
                          font=self._font(12, True),
                          command=lambda u=url: webbrowser.open(u)).pack(side="right", padx=2)

        # tabs
        self.tabs = ctk.CTkTabview(
            self, fg_color=BG, corner_radius=14,
            segmented_button_fg_color=CARD, segmented_button_selected_color=ACCENT,
            segmented_button_selected_hover_color=ACCENT_H,
            segmented_button_unselected_color=CARD,
            segmented_button_unselected_hover_color=BTN_H, text_color=TEXT)
        self.tabs.pack(fill="both", expand=True, padx=14, pady=(0, 4))
        for name in ("Dashboard", "How to connect", "Check update", "Log", "About"):
            self.tabs.add(name)
        self._build_dashboard(self.tabs.tab("Dashboard"))
        self._build_guide(self.tabs.tab("How to connect"))
        self._build_update(self.tabs.tab("Check update"))
        self._build_log(self.tabs.tab("Log"))
        self._build_about(self.tabs.tab("About"))

    def _build_dashboard(self, tab):
        dash = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        dash.pack(fill="both", expand=True)
        dash.grid_columnconfigure(0, weight=1)

        # ---- status card ----
        card = self._card(dash)
        card.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        card.grid_columnconfigure(1, weight=1)
        self.dot = ctk.CTkLabel(card, text="●", font=self._font(34), text_color=RED)
        self.dot.grid(row=0, column=0, rowspan=2, padx=(18, 12), pady=(14, 6))
        self.dev_title = ctk.CTkLabel(card, text="", font=self._font(17, True),
                                      text_color=TEXT, anchor="w")
        self.dev_title.grid(row=0, column=1, columnspan=2, sticky="w", pady=(14, 0))
        self.dev_sub = ctk.CTkLabel(card, text="", font=self._font(12),
                                    text_color=MUTED, anchor="w")
        self.dev_sub.grid(row=1, column=1, columnspan=2, sticky="w", pady=(0, 6))
        self.pills = []
        for i, key in enumerate(("row_tools", "row_debug", "row_conn")):
            lbl = ctk.CTkLabel(card, text="", text_color=MUTED, anchor="w", font=self._font(13))
            self.reg(lbl, key).grid(row=2 + i, column=0, columnspan=2, sticky="w",
                                    padx=(18, 0), pady=3)
            pill = ctk.CTkLabel(card, text="", width=170, height=26, corner_radius=8,
                                fg_color=RED, text_color="white", font=self._font(12, True))
            pill.grid(row=2 + i, column=2, sticky="e", padx=(0, 16), pady=3)
            self.pills.append(pill)
        self.hint = ctk.CTkLabel(card, text="", text_color=MUTED, font=self._font(12),
                                 wraplength=500, justify="left", anchor="nw", height=56)
        self.hint.grid(row=5, column=0, columnspan=3, sticky="w", padx=18, pady=(8, 14))
        self.wrap_labels.append(self.hint)

        # ---- start button ----
        self.btn_start = ctk.CTkButton(
            dash, text="", height=54, corner_radius=14, font=self._font(16, True),
            fg_color=ACCENT, hover_color=ACCENT_H, text_color_disabled="#7d869c",
            command=self._toggle_mirror)
        self.btn_start.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        # ---- settings card (collapsible, default minimized) ----
        oc = self._card(dash)
        oc.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        oc.grid_columnconfigure(0, weight=1)
        self.opt_hdr = ctk.CTkButton(
            oc, text="", anchor="w", height=44, corner_radius=14, fg_color="transparent",
            hover_color=BTN, text_color=TEXT, font=self._font(14, True),
            command=self._toggle_settings)
        self.opt_hdr.grid(row=0, column=0, sticky="ew", padx=6, pady=4)
        self.opt_body = ctk.CTkFrame(oc, fg_color="transparent")
        self.opt_body.grid(row=1, column=0, sticky="ew")
        self.opt_body.grid_columnconfigure((0, 1), weight=1)
        self.opt_body.grid_remove()

        def menu(key, values, default, r, c):
            lab = ctk.CTkLabel(self.opt_body, text="", text_color=MUTED,
                               font=self._font(12), anchor="w")
            self.reg(lab, key).grid(row=r, column=c, sticky="w", padx=16, pady=(6, 0))
            m = ctk.CTkOptionMenu(self.opt_body, values=values, height=32, corner_radius=8,
                                  fg_color=BTN, button_color=BTN_H, button_hover_color=ACCENT,
                                  dropdown_fg_color=CARD2, dropdown_hover_color=BTN_H,
                                  command=lambda v: self._refresh_now())
            m.set(default)
            m.grid(row=r + 1, column=c, sticky="ew", padx=16, pady=(2, 4))
            return m

        self.opt_res = menu("opt_res", RES_VALUES, RES_VALUES[0], 0, 0)
        self.opt_bit = menu("opt_bit", BIT_VALUES, "16 Mbps", 0, 1)
        self.opt_fps = menu("opt_fps", FPS_VALUES, "60", 2, 0)
        self.opt_audio = menu("opt_audio", AUDIO_VALUES, AUDIO_VALUES[0], 2, 1)
        self.sw_dup = ctk.CTkSwitch(self.opt_body, text="", progress_color=ACCENT,
                                    font=self._font(13), command=self._on_dup)
        self.reg(self.sw_dup, "opt_dup").grid(row=4, column=0, columnspan=2, sticky="w",
                                              padx=16, pady=(8, 4))
        self.sw_awake = ctk.CTkSwitch(self.opt_body, text="", progress_color=ACCENT,
                                      font=self._font(13))
        self.reg(self.sw_awake, "opt_awake").grid(row=5, column=0, columnspan=2, sticky="w",
                                                  padx=16, pady=(4, 14))
        self.sw_awake.select()

        # ---- controls card ----
        cc = self._card(dash)
        cc.grid(row=4, column=0, sticky="ew", pady=(0, 10))
        cc.grid_columnconfigure((0, 1, 2, 3), weight=1)
        ct = ctk.CTkLabel(cc, text="", font=self._font(14, True), text_color=TEXT, anchor="w")
        self.reg(ct, "ctl_title").grid(row=0, column=0, columnspan=4, sticky="w",
                                       padx=16, pady=(12, 0))
        self.btn_control = ctk.CTkButton(
            cc, text="Control: OFF", height=42, corner_radius=10, font=self._font(14, True),
            fg_color=BTN, hover_color=BTN_H, text_color_disabled="#7d869c",
            command=self._toggle_control)
        self.btn_control.grid(row=1, column=0, columnspan=4, sticky="ew", padx=10, pady=(8, 6))
        self.cbtns = {}
        for i, (name, label) in enumerate(CONTROLS):
            b = ctk.CTkButton(cc, text=label, height=38, corner_radius=10,
                              fg_color=BTN, hover_color=BTN_H, text_color=TEXT,
                              text_color_disabled="#5b6372", font=self._font(13),
                              command=lambda n=name: self.send(n))
            b.grid(row=2 + i // 4, column=i % 4, padx=5, pady=5, sticky="ew")
            self.cbtns[name] = b
        row = 2 + (len(CONTROLS) + 3) // 4
        f1 = ctk.CTkButton(cc, text="", height=32, corner_radius=8, fg_color="transparent",
                           hover_color=BTN, text_color=ACCENT, font=self._font(12, True),
                           command=lambda: self._open_folder(SHOT_DIR))
        self.reg(f1, "open_shots").grid(row=row, column=0, columnspan=2, padx=8, pady=(4, 12))
        f2 = ctk.CTkButton(cc, text="", height=32, corner_radius=8, fg_color="transparent",
                           hover_color=BTN, text_color=ACCENT, font=self._font(12, True),
                           command=lambda: self._open_folder(REC_DIR))
        self.reg(f2, "open_recs").grid(row=row, column=2, columnspan=2, padx=8, pady=(4, 12))

        # ---- live line ----
        self.live = ctk.CTkLabel(dash, text="", text_color=MUTED, font=self._font(12), height=20)
        self.live.grid(row=5, column=0, pady=(0, 2))
        self.toast = ctk.CTkLabel(dash, text="", text_color=ACCENT, font=self._font(12, True), height=20)
        self.toast.grid(row=6, column=0, pady=(0, 8))

    def _build_guide(self, tab):
        sc = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        sc.pack(fill="both", expand=True)
        sc.grid_columnconfigure(0, weight=1)
        for i in range(1, 7):
            card = self._card(sc)
            card.grid(row=i - 1, column=0, sticky="ew", pady=5)
            t = ctk.CTkLabel(card, text="", font=self._font(14, True), text_color=TEXT, anchor="w")
            self.reg(t, f"g{i}t").pack(padx=16, pady=(12, 0), anchor="w")
            b = ctk.CTkLabel(card, text="", font=self._font(12), text_color=MUTED, anchor="w",
                             justify="left", wraplength=480)
            self.reg(b, f"g{i}b").pack(padx=16, pady=(2, 12), anchor="w")
            self.wrap_labels.append(b)
        card = self._card(sc, "#2a2112")
        card.grid(row=6, column=0, sticky="ew", pady=5)
        t = ctk.CTkLabel(card, text="", font=self._font(14, True), text_color=WARN, anchor="w")
        self.reg(t, "gtt").pack(padx=16, pady=(12, 0), anchor="w")
        b = ctk.CTkLabel(card, text="", font=self._font(12), text_color=TEXT, anchor="w",
                         justify="left", wraplength=480)
        self.reg(b, "gtb").pack(padx=16, pady=(2, 12), anchor="w")
        self.wrap_labels.append(b)

    def _build_log(self, tab):
        self.log = ctk.CTkTextbox(tab, fg_color=CARD, text_color="#b9c0d4", corner_radius=12,
                                  font=ctk.CTkFont(family="Consolas", size=12))
        self.log.pack(fill="both", expand=True, padx=2, pady=2)
        self.log.configure(state="disabled")

    def _build_about(self, tab):
        sc = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        sc.pack(fill="both", expand=True)
        card = self._card(sc)
        card.pack(fill="x", pady=5)
        self.about_logo = self._load_logo(88)
        if self.about_logo is not None:
            ctk.CTkLabel(card, image=self.about_logo, text="").pack(padx=18, pady=(16, 0), anchor="w")
        ctk.CTkLabel(card, text=APP_NAME, font=self._font(24, True), text_color=TEXT
                     ).pack(padx=18, pady=(8, 0), anchor="w")
        ctk.CTkLabel(card, text=f"Version {APP_VERSION}", font=self._font(12),
                     text_color=MUTED).pack(padx=18, anchor="w")
        d = ctk.CTkLabel(card, text="", font=self._font(13), text_color=TEXT, anchor="w",
                         justify="left", wraplength=480)
        self.reg(d, "about_desc").pack(padx=18, pady=(10, 6), anchor="w")
        self.wrap_labels.append(d)
        cr = ctk.CTkLabel(card, text="", font=self._font(11), text_color=MUTED, anchor="w",
                          justify="left", wraplength=480)
        self.reg(cr, "about_credit").pack(padx=18, pady=(0, 14), anchor="w")
        self.wrap_labels.append(cr)

        dev = self._card(sc)
        dev.pack(fill="x", pady=5)
        l = ctk.CTkLabel(dev, text="", font=self._font(12), text_color=MUTED)
        self.reg(l, "about_dev").pack(padx=18, pady=(14, 0), anchor="w")
        ctk.CTkLabel(dev, text=DEV_NAME, font=self._font(20, True), text_color=ACCENT
                     ).pack(padx=18, anchor="w")
        row = ctk.CTkFrame(dev, fg_color="transparent")
        row.pack(padx=14, pady=(10, 16), anchor="w")
        ctk.CTkButton(row, text="Telegram", width=110, height=34, corner_radius=10,
                      fg_color=ACCENT, hover_color=ACCENT_H, font=self._font(13, True),
                      command=lambda: webbrowser.open(TELEGRAM)).pack(side="left", padx=4)
        ctk.CTkButton(row, text="Website", width=110, height=34, corner_radius=10,
                      fg_color=BTN, hover_color=BTN_H, font=self._font(13, True),
                      command=lambda: webbrowser.open(WEBSITE)).pack(side="left", padx=4)

        keys = self._card(sc)
        keys.pack(fill="x", pady=5)
        kt = ctk.CTkLabel(keys, text="", font=self._font(14, True), text_color=TEXT)
        self.reg(kt, "about_keys_t").pack(padx=18, pady=(14, 0), anchor="w")
        kb = ctk.CTkLabel(keys, text="", font=self._font(12), text_color=MUTED, anchor="w",
                          justify="left", wraplength=480)
        self.reg(kb, "about_keys").pack(padx=18, pady=(4, 14), anchor="w")
        self.wrap_labels.append(kb)

    # ---------------- device monitor (background) ----------------
    def _adb(self, *args, timeout=8):
        return subprocess.run([ADB, *args], capture_output=True, text=True, timeout=timeout,
                              encoding="utf-8", errors="replace", creationflags=NOWIN)

    def _monitor(self):
        while not self._stop:
            info = {"state": "none", "serial": "", "name": "", "android": ""}
            if os.path.exists(ADB):
                try:
                    out = self._adb("devices", "-l").stdout
                    found = []
                    for line in out.splitlines():
                        if line.startswith("*") or line.startswith("List"):
                            continue
                        parts = line.split()
                        if len(parts) >= 2:
                            model = ""
                            for p in parts[2:]:
                                if p.startswith("model:"):
                                    model = p[6:].replace("_", " ")
                            found.append((parts[0], parts[1], model))
                    if found:
                        found.sort(key=lambda x: 0 if x[1] == "device" else 1)
                        serial, st, model = found[0]
                        info.update(serial=serial, state=st, name=model)
                        if st == "device":
                            if self._props_serial != serial:
                                r = self._adb(
                                    "-s", serial, "shell",
                                    "getprop ro.product.manufacturer; getprop ro.product.model; "
                                    "getprop ro.build.version.release")
                                lines = [x.strip() for x in r.stdout.splitlines() if x.strip()]
                                if len(lines) >= 3:
                                    self._props = (f"{lines[0].title()} {lines[1]}", lines[2])
                                    self._props_serial = serial
                            if self._props_serial == serial:
                                info["name"], info["android"] = self._props
                except Exception:
                    pass
            self.dev = info
            time.sleep(2)

    # ---------------- viewer process ----------------
    def _tools_ok(self):
        return all(os.path.exists(p) for p in (ADB, SERVER, VIEWER))

    def _running(self):
        return self.proc is not None and self.proc.poll() is None

    def _toggle_mirror(self):
        if self._running():
            self._stop_viewer()
            return
        if self.dev["state"] != "device" or not self._tools_ok():
            return
        self.last_error = ""
        res_v = self.opt_res.get()
        res = "0" if res_v.startswith("Original") else res_v
        bit = int(self.opt_bit.get().split()[0]) * 1_000_000
        fps = self.opt_fps.get()
        src = "playback" if (self.opt_audio.get().startswith("Playback")
                             or self.sw_dup.get()) else "output"
        try:
            if src == "playback" and self.dev["android"] and int(self.dev["android"].split(".")[0]) < 13:
                self.last_error = self.t("err_android13")
                self._refresh_now()
                return
        except ValueError:
            pass
        viewer_args = ["--serial", self.dev["serial"], "--max-size", res,
                       "--bitrate", str(bit), "--fps", fps, "--audio-source", src]
        if FROZEN:
            args = [VIEWER] + viewer_args
        else:
            exe = sys.executable
            if exe.lower().endswith("pythonw.exe"):
                exe = exe[:-5] + ".exe"
            args = [exe, "-u", VIEWER] + viewer_args
        if self.sw_dup.get():
            args.append("--audio-dup")
        if self.sw_awake.get():
            args.append("--stay-awake")
        try:
            self.proc = subprocess.Popen(
                args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace", bufsize=1,
                creationflags=NOWIN, cwd=DIR)
        except Exception as e:
            self.last_error = str(e)
            self.proc = None
            return
        self.streaming = False
        self.vstate = {}
        p = self.proc
        threading.Thread(target=self._read_proc, args=(p,), daemon=True).start()
        self._append_log(f"--- started: {' '.join(viewer_args)}")
        self.tabs.set("Dashboard")
        self._refresh_now()

    def _read_proc(self, p):
        try:
            for line in p.stdout:
                self.q.put(("line", line.rstrip("\n")))
        except Exception:
            pass
        code = p.wait()
        self.q.put(("exit", (p, code)))

    def _stop_viewer(self):
        self.send("quit")
        p = self.proc
        if p is not None:
            def killer():
                try:
                    p.wait(timeout=4)
                except Exception:
                    try:
                        p.terminate()
                    except Exception:
                        pass
            threading.Thread(target=killer, daemon=True).start()

    def send(self, cmd):
        p = self.proc
        if p is not None and p.poll() is None:
            try:
                p.stdin.write(cmd + "\n")
                p.stdin.flush()
            except Exception:
                pass

    def _toggle_control(self):
        if not self._running():
            return
        self.want_control = not self.want_control
        self._ctl_tries = 0
        self._send_control()
        self._refresh_control_ui()
        self._apply_button_states()

    def _send_control(self):
        self._ctl_sent = time.time()
        self.send("control 1" if self.want_control else "control 0")

    def _sync_control(self, st):
        """Viewer-er state alada hole shudhu abar command pathai. Button kokhono ulte jay na."""
        if bool(st.get("control")) == self.want_control:
            self._ctl_tries = 0
        elif time.time() - self._ctl_sent > 1.2 and self._ctl_tries < 5:
            self._ctl_tries += 1
            self._send_control()

    def _refresh_control_ui(self):
        if not self._running():
            self._cfg(self.btn_control, text="Control: OFF", fg_color=BTN, hover_color=BTN_H)
        elif self.want_control:
            self._cfg(self.btn_control, text="●  Control: ON   (click to turn OFF)",
                      fg_color=GREEN, hover_color="#26865a")
        else:
            self._cfg(self.btn_control, text="○  Control: OFF   (click to turn ON)",
                      fg_color="#8a2f33", hover_color=RED_H)

    def _on_dup(self):
        if self.sw_dup.get():
            self.opt_audio.set(AUDIO_VALUES[1])     # phone sound = Playback source
        self._refresh_now()

    def _toggle_settings(self):
        self._settings_open = not self._settings_open
        if self._settings_open:
            self.opt_body.grid()
        else:
            self.opt_body.grid_remove()
        self._refresh_now()

    def _settings_header(self):
        arrow = "▾" if self._settings_open else "▸"
        text = f"{arrow}  {self.t('opt_title')}"
        if not self._settings_open:
            res = self.opt_res.get().split()[0]
            parts = [res, self.opt_bit.get(), self.opt_fps.get() + " fps"]
            if self.sw_dup.get():
                parts.append("phone sound")
            text += "     " + "  •  ".join(parts)
        return text

    # ---------------- messages from viewer ----------------
    def _pump(self):
        try:
            while True:
                kind, data = self.q.get_nowait()
                if kind == "line":
                    self._handle_line(data)
                elif kind == "exit":
                    p, code = data
                    if p is self.proc:
                        self.proc = None
                        self.streaming = False
                        self.vstate = {}
                        self._append_log(f"--- viewer closed (code {code})")
                        self._refresh_now()
        except queue.Empty:
            pass
        self.after(100, self._pump)

    def _handle_line(self, line):
        if line.startswith("@@STATE "):
            try:
                st = json.loads(line[8:])
            except Exception:
                return
            self.vstate = st
            self._sync_control(st)
            self._update_live()
        elif line.startswith("@@CONTROL "):
            # viewer-e hotkey (Ctrl+Shift+T) diye toggle korle
            self.want_control = line[10:].strip() == "1"
            self._ctl_tries = 0
            self._refresh_control_ui()
            self._apply_button_states()
        elif line.startswith("@@TOAST "):
            self._set_toast(line[8:])
        elif line.startswith("@@READY"):
            self.streaming = True
            self._refresh_now()
        elif line.startswith("@@ERROR "):
            self.last_error = line[8:]
            self._append_log("ERROR: " + self.last_error)
        elif line.startswith("@@"):
            pass
        else:
            self._append_log(line)

    def _append_log(self, text):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n")
        try:
            if int(self.log.index("end-1c").split(".")[0]) > 600:
                self.log.delete("1.0", "200.0")
        except Exception:
            pass
        self.log.see("end")
        self.log.configure(state="disabled")

    def _set_toast(self, text):
        self._cfg(self.toast, text=text)
        if self._toast_id:
            self.after_cancel(self._toast_id)
        self._toast_id = self.after(3500, lambda: self._cfg(self.toast, text=""))

    # ---------------- refresh UI ----------------
    def _refresh(self):
        self._refresh_now()
        self.after(1000, self._refresh)

    def _pill(self, i, text, color):
        self._cfg(self.pills[i], text=text, fg_color=color)

    def _refresh_now(self):
        tools = self._tools_ok()
        st = self.dev["state"]
        running = self._running()

        self._pill(0, self.t("v_ready") if tools else self.t("v_missing"), GREEN if tools else RED)
        if st == "none":
            self._pill(1, self.t("v_off"), RED)
            self._pill(2, self.t("v_notconn"), RED)
        else:
            self._pill(1, self.t("v_on"), GREEN)
            if st == "device":
                self._pill(2, self.t("v_connected"), GREEN)
            elif st == "unauthorized":
                self._pill(2, self.t("v_unauth"), WARN)
            else:
                self._pill(2, self.t("v_offline"), WARN)

        hint_color = MUTED
        if running and self.streaming:
            dot, title, sub = GREEN, self.t("t_stream"), self._dev_text()
            hint = self.t("h_running")
        elif running:
            dot, title, sub = WARN, self.dev["name"] or self.t("t_found"), self._dev_text()
            hint = self.t("h_starting")
        elif st == "device":
            dot, title, sub = GREEN, self.dev["name"] or self.t("t_found"), self._dev_text()
            hint = self.t("h_ready")
        elif st in ("unauthorized", "offline"):
            dot, title, sub = WARN, self.t("t_found"), self.dev["serial"]
            hint = self.t("h_unauth") if st == "unauthorized" else self.t("h_offline")
        else:
            dot, title, sub = RED, self.t("t_nophone"), ""
            hint = self.t("h_none")
        if not tools:
            hint, hint_color = self.t("h_tools"), WARN
        if running and self._blocked:
            hint, hint_color = self.t("warn_blocked"), WARN
        if self.last_error and not running:
            hint, hint_color = self.last_error, RED
        self._cfg(self.dot, text_color=dot)
        self._cfg(self.dev_title, text=title)
        self._cfg(self.dev_sub, text=sub)
        self._cfg(self.hint, text=hint, text_color=hint_color)

        # start / stop button
        if running:
            self._cfg(self.btn_start, text=self.t("btn_stop"), fg_color=RED,
                      hover_color=RED_H, state="normal")
        else:
            ok = tools and st == "device"
            self._cfg(self.btn_start, text=self.t("btn_start"), fg_color=ACCENT,
                      hover_color=ACCENT_H, state="normal" if ok else "disabled")

        # settings
        self._cfg(self.opt_hdr, text=self._settings_header())
        dup = bool(self.sw_dup.get())
        for m in (self.opt_res, self.opt_bit, self.opt_fps):
            self._cfg(m, state="disabled" if running else "normal")
        self._cfg(self.opt_audio, state="disabled" if (running or dup) else "normal")
        self._cfg(self.sw_dup, state="disabled" if running else "normal")
        self._cfg(self.sw_awake, state="disabled" if running else "normal")

        # controls
        self._cfg(self.btn_control, state="normal" if running else "disabled")
        if not running:
            self.want_control = False                      # default OFF
            self.vstate = {}
            self._blocked = False
            self._cfg(self.live, text="")
            self._reset_dynamic_buttons()
        else:
            self._update_live()
        self._refresh_control_ui()
        self._apply_button_states()

    def _apply_button_states(self):
        running = self._running()
        ctl_on = self.want_control if running else False
        for name, b in self.cbtns.items():
            enabled = running and (name not in PHONE_CTRL or ctl_on)
            self._cfg(b, state="normal" if enabled else "disabled")

    def _dev_text(self):
        parts = []
        if self.dev["android"]:
            parts.append(f"Android {self.dev['android']}")
        if self.dev["serial"]:
            parts.append(self.dev["serial"])
        return "  •  ".join(parts)

    def _reset_dynamic_buttons(self):
        self._cfg(self.cbtns["rec"], text="Record", fg_color=BTN, hover_color=BTN_H)
        self._cfg(self.cbtns["mute"], text="Mute sound", fg_color=BTN, hover_color=BTN_H)
        self._cfg(self.cbtns["screenoff"], text="Screen off", fg_color=BTN, hover_color=BTN_H)

    def _update_live(self):
        st = self.vstate
        if not st or not self._running():
            return
        blocked = bool(st.get("blocked") and self.want_control)
        if blocked != self._blocked:
            self._blocked = blocked
            self._refresh_now()
            return

        if st.get("recording"):
            sec = st.get("rec_secs", 0)
            self._cfg(self.cbtns["rec"], text=f"■ Stop  {sec // 60:02d}:{sec % 60:02d}",
                      fg_color=RED, hover_color=RED_H)
        else:
            self._cfg(self.cbtns["rec"], text="Record", fg_color=BTN, hover_color=BTN_H)
        if st.get("muted"):
            self._cfg(self.cbtns["mute"], text="Unmute sound", fg_color="#7a5a1c",
                      hover_color="#946d22")
        else:
            self._cfg(self.cbtns["mute"], text="Mute sound", fg_color=BTN, hover_color=BTN_H)
        if st.get("screen_off"):
            self._cfg(self.cbtns["screenoff"], text="Screen on", fg_color="#7a5a1c",
                      hover_color="#946d22")
        else:
            self._cfg(self.cbtns["screenoff"], text="Screen off", fg_color=BTN,
                      hover_color=BTN_H)

        audio = {"ok": "Audio OK", "waiting": "Audio waiting...", "no_data": "Audio: no data"}
        size = st.get("size", [0, 0])
        self._cfg(self.live,
                  text=f"{audio.get(st.get('audio'), '')}   •   "
                       f"Control {'ON' if self.want_control else 'OFF'}   •   {size[0]}×{size[1]}")
        self._apply_button_states()

    # ---------------- misc ----------------
    def _open_folder(self, path):
        try:
            os.makedirs(path, exist_ok=True)
            os.startfile(path)
        except Exception:
            pass

    def _close(self):
        self._stop = True
        if self._running():
            self.send("quit")
            try:
                self.proc.wait(timeout=3)
            except Exception:
                try:
                    self.proc.terminate()
                except Exception:
                    pass
        self.destroy()


def _crash(exc_text):
    """Windowed exe-te console nai, tai error ekta log file-e likhe user-ke dekhai."""
    try:
        log_dir = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), APP_NAME)
        os.makedirs(log_dir, exist_ok=True)
        path = os.path.join(log_dir, "crash.log")
        with open(path, "a", encoding="utf-8") as f:
            f.write(time.strftime("[%Y-%m-%d %H:%M:%S]\n") + exc_text + "\n")
        from tkinter import messagebox
        messagebox.showerror(APP_NAME, f"{APP_NAME} crashed.\n\nDetails saved to:\n{path}")
    except Exception:
        pass


if __name__ == "__main__":
    try:
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        App().mainloop()
    except Exception:
        import traceback
        _crash(traceback.format_exc())
