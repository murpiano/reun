@echo off
chcp 65001 >nul
echo [REUN] Installing dependencies...
pip install pynput pyperclip pystray Pillow pywebview pyinstaller --quiet

echo [REUN] Generating icon...
python generate_icon.py

echo [REUN] Building REUN.exe...
pyinstaller ^
  --onedir ^
  --windowed ^
  --name REUN ^
  --icon icon.ico ^
  --add-data "resources/logo/REUN-logo.png;resources/logo" ^
  --add-data "web/settings.html;web" ^
  --hidden-import pystray._win32 ^
  --hidden-import pynput.keyboard._win32 ^
  --hidden-import pynput.mouse._win32 ^
  --hidden-import PIL._imaging ^
  --collect-all webview ^
  --collect-all clr_loader ^
  reun.py

if not exist dist\REUN\REUN.exe (
    echo ERROR: build failed.
    pause
    exit /b 1
)

echo.
echo [REUN] Building installer...
set ISCC="C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if exist %ISCC% (
    %ISCC% /DAppVersion=0.0.0-local reun.iss
    echo.
    echo Done: dist\REUN-Setup.exe
) else (
    echo Inno Setup not found.
    exit /b 1
)
pause
