@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title OnyxMirror - Build Installer
color 0B
echo.
echo  ================================================
echo    OnyxMirror - one click installer builder
echo    Developed by Zetheres Maverick
echo  ================================================
echo.

rem ---- 0. adb files: ei folder-e na thakle parent folder theke nei ----
set MISSING=0
for %%F in (adb.exe AdbWinApi.dll AdbWinUsbApi.dll scrcpy-server LICENSE.txt) do (
  if not exist "%%F" if exist "..\%%F" copy /y "..\%%F" "%%F" >nul
)
for %%F in (adb.exe AdbWinApi.dll AdbWinUsbApi.dll scrcpy-server) do (
  if not exist "%%F" (
    echo [MISSING] %%F
    set MISSING=1
  )
)
if "%MISSING%"=="1" goto :missing

python --version >nul 2>&1
if errorlevel 1 goto :nopython

echo [1/5] Installing build tools ... first time takes a few minutes
python -m pip install --upgrade pip >nul 2>&1
python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto :fail

echo.
echo [2/5] Building OnyxMirror.exe ...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist dist_viewer rmdir /s /q dist_viewer
python -m PyInstaller --noconfirm --clean --windowed --name OnyxMirror --icon "assets\icon.ico" --version-file "version_panel.txt" --collect-all customtkinter OnyxMirror.py
if errorlevel 1 goto :fail

echo.
echo [3/5] Building OnyxViewer.exe ...
python -m PyInstaller --noconfirm --clean --console --name OnyxViewer --icon "assets\icon.ico" --version-file "version_viewer.txt" --distpath "dist_viewer" --collect-all av --collect-all sounddevice viewer.py
if errorlevel 1 goto :fail
xcopy "dist_viewer\OnyxViewer" "dist\OnyxMirror\viewer\" /E /I /Y /Q >nul
if errorlevel 1 goto :fail

echo.
echo [4/5] Looking for Inno Setup ...
call :findiscc
if defined ISCC goto :compile
echo Inno Setup not found. Installing it automatically ...
winget install --id JRSoftware.InnoSetup -e --silent --accept-package-agreements --accept-source-agreements
call :findiscc
if defined ISCC goto :compile
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -UseBasicParsing -UserAgent 'Mozilla/5.0' -Uri 'https://jrsoftware.org/download.php/is.exe' -OutFile '%TEMP%\is_setup.exe'"
if exist "%TEMP%\is_setup.exe" "%TEMP%\is_setup.exe" /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP- /CURRENTUSER
call :findiscc
if defined ISCC goto :compile
goto :noinno

:compile
echo.
echo [5/5] Creating setup file ...
"%ISCC%" installer.iss
if errorlevel 1 goto :fail
echo.
echo  ================================================
echo    DONE!  Your installer is in the Output folder:
echo    Output\OnyxMirror_Setup_1.0.exe
echo    Share only this one file.
echo  ================================================
explorer "%~dp0Output"
pause
exit /b 0

:findiscc
set "ISCC="
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
exit /b 0

:missing
echo.
echo  These files must be in this folder (copy them from your scrcpy folder):
echo    adb.exe, AdbWinApi.dll, AdbWinUsbApi.dll, scrcpy-server, LICENSE.txt
echo.
pause
exit /b 1

:nopython
echo.
echo  Python was not found. Install Python 3.9+ from python.org
echo  and tick "Add Python to PATH", then run this file again.
echo.
pause
exit /b 1

:noinno
echo.
echo  Could not install Inno Setup automatically.
echo  Download it from https://jrsoftware.org/isdl.php , install it, then run this file again.
echo.
pause
exit /b 1

:fail
echo.
echo  Build failed. Scroll up to read the error, or send me the last lines.
echo.
pause
exit /b 1
