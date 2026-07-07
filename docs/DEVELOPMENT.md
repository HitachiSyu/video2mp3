# Development Guide

## Overview

Video2MP3 is a small PySide6 desktop app. The main source file is:

```text
src/video_tool_app.py
```

There is no separate backend service. FFmpeg is launched as a local process through `QProcess`.

## Local Requirements

Required:

- Windows environment
- Python
- PySide6
- FFmpeg
- FFprobe

For packaging:

- PyInstaller

Confirmed current build environment from PyInstaller logs:

```text
Python: 3.14.5
PyInstaller: 6.21.0
Platform: Windows 11
```

Minimum supported versions are 未确认.

## Quick Start On A New PC

Use this when moving development to another Windows device or when a future Codex session needs to recreate the environment.

```powershell
git clone https://github.com/HitachiSyu/video2mp3.git
cd video2mp3
python -m pip install -r requirements.txt
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-ffmpeg.ps1
python -m py_compile src\video_tool_app.py
python src\video_tool_app.py --smoke-test
python src\video_tool_app.py --self-test
```

Expected `--self-test` result:

```text
ok
```

If `--self-test` reports missing tools, rerun:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-ffmpeg.ps1 -Force
```

## Install Python Dependencies

No `requirements.txt` currently exists.

Install runtime and packaging dependencies:

```powershell
python -m pip install -r requirements.txt
```

`requirements.txt` currently includes PySide6 and PyInstaller.

## FFmpeg Setup

Recommended setup:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-ffmpeg.ps1
```

By default the script downloads:

```text
https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip
```

Then it copies `ffmpeg.exe` and `ffprobe.exe` to:

```text
portable-folder-version/bin/ffmpeg.exe
portable-folder-version/bin/ffprobe.exe
onefile-version/bin/ffmpeg.exe
onefile-version/bin/ffprobe.exe
```

To force a fresh download:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-ffmpeg.ps1 -Force
```

To use another FFmpeg archive URL:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-ffmpeg.ps1 -DownloadUrl "https://example.com/ffmpeg.zip"
```

For source runs, the app searches for `ffmpeg.exe` and `ffprobe.exe` in this order:

1. `%LOCALAPPDATA%\Video2MP3\`
2. Current working directory `bin\`
3. Application root `bin\`
4. PyInstaller bundled root `bin\`
5. System `PATH`

The `.gitkeep` files keep the `bin` directories in Git. The `.exe` binaries are ignored and should not be committed.

## Run From Source

From the repository root:

```powershell
python src\video_tool_app.py
```

Alternative helper for the portable folder area:

```powershell
portable-folder-version\launch.bat
```

`launch.bat` changes to its own directory and runs:

```powershell
python ..\src\video_tool_app.py
```

## Built-In Checks

Syntax check:

```powershell
python -m py_compile src\video_tool_app.py
```

Source smoke test:

```powershell
python src\video_tool_app.py --smoke-test
```

FFmpeg presence check:

```powershell
python src\video_tool_app.py --self-test
```

Expected result for `--self-test` when FFmpeg and FFprobe are available:

```text
ok
```

If tools are missing, it prints missing tool names and exits with code `2`.

## Build Commands

Portable folder build:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File portable-folder-version\build-portable.ps1
```

Single-file build:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File onefile-version\build-onefile.ps1
```

The build scripts:

- Validate that required FFmpeg binaries exist.
- Validate that `assets/video2mp3.ico` exists.
- Run `python -m PyInstaller`.
- Bundle `bin` and `assets` via `--add-data`.
- Use `--windowed`.
- Use the app icon.

## Build Outputs

Portable folder:

```text
portable-folder-version/dist/Video2MP3/Video2MP3.exe
```

Single-file EXE:

```text
onefile-version/dist/Video2MP3.exe
```

## Verify Built Executables

Portable folder:

```powershell
.\portable-folder-version\dist\Video2MP3\Video2MP3.exe --self-test
.\portable-folder-version\dist\Video2MP3\Video2MP3.exe --smoke-test
```

Single-file EXE:

```powershell
.\onefile-version\dist\Video2MP3.exe --self-test
.\onefile-version\dist\Video2MP3.exe --smoke-test
```

## Main Code Map

In `src/video_tool_app.py`:

- `PRESETS`: CRF, x264 preset, audio bitrate, and estimation ratio for quality presets.
- `FAST_PRESETS`: Faster x264 presets used when fast mode is enabled.
- `LANGUAGES`: Language selector labels.
- `I18N`: UI strings for Japanese, Chinese, and English.
- `find_tool()`: Finds FFmpeg/FFprobe.
- `probe_duration()`: Reads duration for progress display.
- `probe_media_info()`: Reads duration, file size, bitrate, and streams for estimation.
- `ChoiceCard`: Custom clickable option card for radio buttons.
- `MainWindow`: Main UI, language switching, estimation, command generation, process control.
- `build_command()`: Builds the FFmpeg command.
- `main()`: Handles `--self-test`, creates `QApplication`, starts UI, supports `--smoke-test`.

## Compression Behavior

MP4 compression uses:

```text
ffmpeg -y -hide_banner -i INPUT -c:v libx264 -crf CRF -preset PRESET -movflags +faststart ...
```

Audio handling:

- If keep-audio is enabled: `-c:a aac -b:a <preset audio bitrate>`
- If disabled: `-an`

MP3 extraction uses:

```text
-vn -codec:a libmp3lame -q:a 2
```

## UI Notes

- Default language is Japanese.
- Language switching should not reset selected file paths, selected quality, mode, or progress state.
- The app uses a minimum window size to prevent layout collapse.
- Checkbox indicator is custom styled and uses `assets/check.svg`.
- Combo box dropdown styling was customized to avoid the default Windows-looking shadow/button.

## Git Workflow Notes

Useful commands:

```powershell
git status --short
git ls-files
git diff -- src\video_tool_app.py
```

Before committing:

```powershell
git status --short
python -m py_compile src\video_tool_app.py
python src\video_tool_app.py --smoke-test
```

If executables were rebuilt, also run the executable checks listed above.

## Ignored Local Artifacts

The following are intentionally ignored:

```text
__pycache__/
*.py[cod]
ffmpeg-release-essentials.zip
ffmpeg-extracted/
tmp/
portable-folder-version/bin/*.exe
onefile-version/bin/*.exe
portable-folder-version/build/
portable-folder-version/dist/
portable-folder-version/*.spec
onefile-version/build/
onefile-version/dist/
onefile-version/*.spec
*.log
```

## Troubleshooting

### Build script says FFmpeg is missing

Run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-ffmpeg.ps1
```

Or manually copy `ffmpeg.exe` and `ffprobe.exe` to the relevant `bin` folder.

### One-file build cannot overwrite EXE

The previous `onefile-version/dist/Video2MP3.exe` may still be running. Close it and rebuild.

### UI text looks garbled in terminal

PowerShell output encoding may be mismatched, or the file encoding may need verification. The actual file encoding issue is 未确认.

### `--self-test` fails in source mode

Check whether FFmpeg and FFprobe are in one of the search paths or on `PATH`, or run `scripts\setup-ffmpeg.ps1`.
