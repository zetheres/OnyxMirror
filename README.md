<div align="center">

<img src="assets/logo.png" width="128" alt="OnyxMirror logo">

# OnyxMirror

**Your Android phone, on your Windows PC.**<br>
Screen and sound over USB, controlled with your mouse and keyboard.

[![Latest release](https://img.shields.io/github/v/release/zetheres/OnyxMirror?style=flat-square&color=5b8cff)](https://github.com/zetheres/OnyxMirror/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/zetheres/OnyxMirror/total?style=flat-square&color=2fa36b)](https://github.com/zetheres/OnyxMirror/releases)
![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0e1014?style=flat-square)
[![License](https://img.shields.io/badge/license-MIT-8b93a7?style=flat-square)](LICENSE)

<br>

<a href="https://github.com/zetheres/OnyxMirror/releases/download/v1.0.3/OnyxMirror_Setup_1.0.3.exe"><img src="assets/download-windows.svg" height="72" alt="Download for Windows"></a>

<sub>v1.0.3 &middot; Windows 10 / 11 (64-bit) &middot; <a href="https://github.com/zetheres/OnyxMirror/releases">All releases</a></sub>

[Features](#features) &nbsp;&bull;&nbsp; [Quick start](#quick-start) &nbsp;&bull;&nbsp; [Shortcuts](#keyboard-shortcuts) &nbsp;&bull;&nbsp; [Build](#build-from-source) &nbsp;&bull;&nbsp; [License](#credits--licenses)

</div>

---

## Features

> [!NOTE]
> **Mirroring and control**
> - **Live mirroring:** screen and sound over USB at original resolution, with low latency
> - **Full control:** tap, swipe, scroll and type with your mouse and keyboard
> - **Clipboard sync:** copy and paste between your PC and phone
> - **Smart window:** separate phone window with auto portrait / landscape

> [!NOTE]
> **Tools and updates**
> - **Capture:** screenshots and screen recording
> - **Phone controls:** volume, power, navigation, mute and screen off
> - **In-app updates:** get new versions from the **Check update** page

## Quick start

> [!IMPORTANT]
> 1. **Install** OnyxMirror using the download button above.
> 2. On your phone, tap **Build number** 7 times (in **Settings → About phone**).
> 3. In **Developer options**, turn on **USB debugging**.
> 4. Connect the USB cable and tap **Allow** on the phone.
> 5. Open OnyxMirror and click **Start mirroring**.

> [!TIP]
> Xiaomi, Redmi and POCO users: also turn on **USB debugging (Security settings)**, then restart the phone.

> [!WARNING]
> The app is not code-signed, so Windows SmartScreen may show a warning. Click **More info → Run anyway**. You can verify the download with the `.sha256` file on the release page.

**You need:** Windows 10 or 11 (64-bit), an Android phone and a USB data cable.

## Keyboard shortcuts

> [!TIP]
> These work in the phone window.
> - <kbd>Ctrl</kbd> <kbd>Shift</kbd> <kbd>S</kbd> Screenshot
> - <kbd>Ctrl</kbd> <kbd>Shift</kbd> <kbd>R</kbd> Start or stop recording
> - <kbd>Ctrl</kbd> <kbd>Shift</kbd> <kbd>T</kbd> Control on or off
> - <kbd>Ctrl</kbd> <kbd>Shift</kbd> <kbd>M</kbd> Mute
> - <kbd>Ctrl</kbd> <kbd>A</kbd> / <kbd>C</kbd> / <kbd>X</kbd> / <kbd>V</kbd> Select all, copy, cut, paste
> - <kbd>F11</kbd> Fullscreen

## Build from source

> [!TIP]
> **Run it with Python**
> ```powershell
> git clone https://github.com/zetheres/OnyxMirror.git
> cd OnyxMirror
> python -m pip install -r requirements.txt
> powershell -ExecutionPolicy Bypass -File scripts\get_tools.ps1   # downloads adb + scrcpy-server
> python OnyxMirror.py
> ```

> [!NOTE]
> **Build the installer**
> - **On your PC:** double-click `BUILD INSTALLER.bat` (needs Python; Inno Setup is installed automatically).
> - **With GitHub Actions:** push a tag like `v1.0` and the installer appears under **Releases**.

## How it works

> [!IMPORTANT]
> 1. **Control panel:** `OnyxMirror.py` (CustomTkinter) starts `viewer.py` / `OnyxViewer.exe` (pygame window) and talks to it over stdin/stdout.
> 2. **Phone connection:** the viewer pushes `scrcpy-server` to the phone with `adb`.
> 3. **Streaming:** it connects to the video, audio and control sockets.
> 4. **Playback:** PyAV decodes the stream and sounddevice plays the audio.

## Credits & licenses

> [!NOTE]
> - **OnyxMirror** is released under the [MIT License](LICENSE).
> - **scrcpy-server** by [Genymobile](https://github.com/Genymobile/scrcpy) (Apache-2.0).
> - **adb** from Android SDK Platform-Tools (Apache-2.0).
>
> See [THIRD_PARTY_NOTICE.txt](THIRD_PARTY_NOTICE.txt). OnyxMirror is an independent project and is not affiliated with Genymobile or Google.

---

<div align="center">

### Developed by Zetheres Maverick

[![Telegram](https://img.shields.io/badge/Telegram-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/Zetheres)
[![Website](https://img.shields.io/badge/Website-5b8cff?style=for-the-badge&logo=googlechrome&logoColor=white)](https://zetheres.pages.dev/)

<sub>If you like OnyxMirror, give it a ⭐ on GitHub.</sub>

</div>
