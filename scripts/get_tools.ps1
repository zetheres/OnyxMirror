# Downloads adb + scrcpy-server (Genymobile/scrcpy, Apache-2.0) into the project root.
# Usage:  powershell -ExecutionPolicy Bypass -File scripts\get_tools.ps1
# NOTE: $Version must match VERSION in viewer.py
param([string]$Version = "5.0.1")
$ErrorActionPreference = "Stop"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$root = Split-Path -Parent $PSScriptRoot
$tmp  = Join-Path $env:TEMP "onyx_scrcpy"
if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
New-Item -ItemType Directory $tmp | Out-Null

$zip = Join-Path $tmp "scrcpy.zip"
$url = "https://github.com/Genymobile/scrcpy/releases/download/v$Version/scrcpy-win64-v$Version.zip"
Write-Host "Downloading $url"
Invoke-WebRequest -Uri $url -OutFile $zip -UseBasicParsing
Expand-Archive $zip -DestinationPath $tmp -Force

foreach ($f in "adb.exe", "AdbWinApi.dll", "AdbWinUsbApi.dll", "scrcpy-server", "LICENSE.txt") {
    $p = Get-ChildItem $tmp -Recurse -File -Filter $f | Select-Object -First 1
    if (-not $p) { throw "$f not found in the scrcpy package" }
    Copy-Item $p.FullName (Join-Path $root $f) -Force
}
Write-Host "Done. adb + scrcpy-server copied to $root"
