<h1><img src="docs/logo.png" width="48" valign="middle"> REUN</h1>

---

REUN fixes text typed with the wrong Russian or English keyboard layout. It is a Windows tray app built with Python and WebView2.

[![Release](https://img.shields.io/github/v/release/murpiano/reun?color=informational)](https://github.com/murpiano/reun/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-informational)](LICENSE)

[Download](https://github.com/murpiano/reun/releases/latest)

[What you can do](#what-you-can-do) · [Install](#install) · [Requirements](#requirements) · [Rough edges](#rough-edges)

## What you can do

Select text in any app and press **Ctrl+Alt+Space**. REUN replaces text typed in the wrong layout, in either RU-to-EN or EN-to-RU direction. Case, punctuation, and spaces are preserved. Change the shortcut and Windows autostart from the tray icon's settings menu.

## How it works

### Layout conversion

`reun.py` maps ЙЦУКЕН and QWERTY characters in both directions. It chooses the direction from the number of Cyrillic and Latin letters in the selected text.

### Shortcut and clipboard

`pynput` registers the global shortcut. REUN copies the selection, converts it, pastes the result, and restores the previous clipboard content after two seconds.

### Settings window

`web/settings.html` runs in a `pywebview` window backed by WebView2. The window stays available while hidden, so opening the settings does not create another WebView2 instance. `reun.py` stores the shortcut and autostart preference in `%APPDATA%\REUN\config.json`.

## Install

### Get the app

Download the installer from the link above. It installs REUN, creates a Start menu shortcut, and can add a desktop shortcut or enable autostart. The build is unsigned, so Windows SmartScreen may require **More info** and **Run anyway**. REUN checks GitHub Releases for updates at startup and offers the newest installer in the tray menu.

### Build from source

Requires Windows 10 or 11, Python 3.12+, and [Inno Setup 6](https://jrsoftware.org/isinfo.php) for the installer.

```bat
git clone https://github.com/murpiano/reun.git
cd reun
pip install -r requirements.txt
build.bat
```

`build.bat` creates `dist\REUN\REUN.exe` and `dist\REUN-Setup.exe`. Run `python reun.py` to start from source. Release builds use [`.github/workflows/build.yml`](.github/workflows/build.yml).

### Uninstall

Remove REUN through Windows Installed apps. User settings and the log remain in `%APPDATA%\REUN\`.

## System access

| What it touches | Why |
|---|---|
| Global keyboard shortcut and selected text | Copies selected text when the shortcut is pressed, then pastes the converted text. |
| Clipboard | Temporarily holds the copied text and conversion result; restores previous content after two seconds. |
| `%APPDATA%\REUN\` | Stores `config.json`, `reun.log`, and WebView2 profile data. |
| `HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Run` | Adds or removes per-user autostart when requested. |
| GitHub Releases | Checks for updates at startup and downloads an installer when the user chooses Update. |

Selected text stays on this computer.

## Requirements

| Requirement | Required | Why |
|---|---|---|
| Windows 10 or 11 | Yes | Uses Windows keyboard, clipboard, and tray APIs. |
| [WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/) | For settings | Bundled with Windows 11; usually installed with Edge on Windows 10. |
| Administrator rights | No | Installs and runs for the current user. |

## Settings

| What | Where |
|---|---|
| Settings | `%APPDATA%\REUN\config.json` |
| Log | `%APPDATA%\REUN\reun.log` |

On first launch, REUN copies settings from an earlier version, when present.

## Testing

There are no automated behavior tests. GitHub Actions audits Python dependencies and scans changed files and commits. Windows installer builds run for release tags; the app and shortcut still need a manual Windows check.

## Where things live

```text
reun.py              Layout conversion, shortcut, tray, settings, updates
web/settings.html    WebView2 settings page
generate_icon.py     Generates the icon and installer artwork
resources/logo/      REUN source artwork
reun.iss             Inno Setup installer definition
build.bat            Local build script
.github/workflows/   Release build and repository checks
```

## Rough edges

- REUN runs only on Windows.
- The installer and executable are unsigned.
- Autostart applies only to the current Windows user.
- A failed shortcut can be diagnosed through `%APPDATA%\REUN\reun.log`; the app has no separate diagnostics window.

---

<a href="https://github.com/murpiano"><img src="resources/murpiano-signature.gif" alt="Authored by murpiano" height="95"></a>
