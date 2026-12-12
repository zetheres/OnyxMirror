<p align="center">
  <img src="assets/logo.png" width="120" alt="OnyxMirror logo">
</p>

<h1 align="center">OnyxMirror</h1>
<p align="center">Mirror your Android phone's screen <b>and sound</b> to your Windows PC over USB, and control it with your mouse and keyboard.</p>

## Features
- Live screen + audio over USB, full (original) resolution, low latency
- Phone screen opens in its own window, controls live in a separate dark panel
- Mouse = touch / swipe / scroll, full keyboard (`Ctrl+A / C / X / V`), clipboard sync PC <-> phone
- Screenshot, screen recording, mute, phone screen off, volume / power / navigation buttons
- Auto landscape / portrait window, optional "keep sound playing on the phone"
- Step-by-step "How to connect" guide inside the app
- Installer with desktop-shortcut option. No Python needed for users.

## Download
Go to the **[Releases](../../releases/latest)** page and download `OnyxMirror_Setup_x.x.exe`, then run it.
(Windows 10/11, 64-bit. Windows SmartScreen may warn because the app is not code-signed: click *More info -> Run anyway*.)
Verify the download with the `.sha256` file next to it if you like.

## Quick start
1. Phone: *Settings -> About phone -> tap "Build number" 7 times*.
2. *Developer options -> turn on **USB debugging*** (Xiaomi / Redmi / POCO: also **USB debugging (Security settings)**, then restart the phone).
3. Connect the USB cable, tap **Allow** on the phone.
4. Open OnyxMirror -> status turns green -> **Start mirroring**.

Keyboard shortcuts (phone window): `Ctrl+Shift+S` screenshot, `Ctrl+Shift+R` record, `Ctrl+Shift+T` control on/off, `Ctrl+Shift+M` mute, `F11` fullscreen.

## Build from source
```powershell
git clone https://github.com/<your-username>/OnyxMirror.git
cd OnyxMirror
python -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File scripts\get_tools.ps1   # downloads adb + scrcpy-server
python OnyxMirror.py
```
Build the installer yourself: double-click `BUILD INSTALLER.bat` (needs Python; Inno Setup is installed automatically).

Releases are built automatically by GitHub Actions: push a tag like `v1.0` and the installer appears under *Releases*.

## How it works
`OnyxMirror.py` (CustomTkinter panel) starts `viewer.py` / `OnyxViewer.exe` (pygame window) and talks to it over stdin/stdout.
The viewer pushes `scrcpy-server` to the phone with `adb`, connects to its video / audio / control sockets, decodes with PyAV and plays audio with sounddevice.

## Credits & licenses
OnyxMirror is released under the [MIT License](LICENSE).
It uses **scrcpy-server** by [Genymobile](https://github.com/Genymobile/scrcpy) (Apache-2.0) and adb from Android SDK Platform-Tools (Apache-2.0).
See [THIRD_PARTY_NOTICE.txt](THIRD_PARTY_NOTICE.txt). OnyxMirror is an independent project and is not affiliated with Genymobile or Google.

## Developer
**Zetheres Maverick** - [Telegram](https://t.me/Zetheres) - [Website](https://zetheres.pages.dev/)
