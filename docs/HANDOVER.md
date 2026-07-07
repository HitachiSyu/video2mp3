# Video2MP3 Handover

## Project Goal

Video2MP3 is a local desktop app for Windows. Its purpose is to provide a simple GUI for:

- Compressing local video files into MP4.
- Extracting audio from video files into MP3.

The app is designed for non-server local use. Video files are processed on the user's PC with FFmpeg; no upload workflow is part of the app.

## Current State

- Main application: `src/video_tool_app.py`.
- README language: Japanese.
- Default app UI language: Japanese.
- Runtime language switcher: Japanese / Chinese / English.
- Two packaged variants are maintained:
  - Portable folder build.
  - Single-file EXE build.
- Hardware encoding was intentionally removed after testing and discussion. Current compression uses CPU `libx264`.
- Output size estimation exists and updates when changing:
  - Quality preset.
  - MP4 vs MP3 mode.
  - Fast mode.
  - Keep-audio option.
- The UI has a fixed minimum window size to avoid layout collapse.
- The app icon is set from `assets/video2mp3.ico`.
- Checkbox styling uses `assets/check.svg`.
- `scripts/setup-ffmpeg.ps1` prepares FFmpeg automatically for new machines.
- Built executables should be shared through GitHub Releases, not committed into normal Git history.

## Technical Stack

- Python
- PySide6 / Qt for GUI
- FFmpeg / FFprobe for media processing and probing
- PyInstaller for Windows packaging
- PowerShell build scripts

Confirmed from build output:

- PyInstaller: 6.21.0
- Python: 3.14.5
- Platform used for current builds: Windows 11

Not confirmed:

- Minimum supported Python version: 未确认
- Minimum supported Windows version: 未确认
- Exact FFmpeg build vendor/source used by the local binaries: 未确认

## New Machine Setup

For a new Windows device or a fresh Codex workspace:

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

## Repository Structure

```text
.
|-- AGENTS.md
|-- README.md
|-- assets/
|   |-- check.svg
|   |-- video2mp3.ico
|   `-- video2mp3.png
|-- docs/
|   |-- DEVELOPMENT.md
|   |-- HANDOVER.md
|   `-- RELEASE.md
|-- onefile-version/
|   |-- README.md
|   |-- bin/
|   |   `-- .gitkeep
|   `-- build-onefile.ps1
|-- portable-folder-version/
|   |-- README.md
|   |-- bin/
|   |   `-- .gitkeep
|   |-- build-portable.ps1
|   `-- launch.bat
|-- scripts/
|   `-- setup-ffmpeg.ps1
`-- src/
    `-- video_tool_app.py
```

Generated folders such as `build/`, `dist/`, and PyInstaller `.spec` files may exist locally, but are ignored by Git.

## Core Features

- Select a local video file.
- Choose output mode:
  - Compress video to MP4.
  - Extract MP3.
- Choose quality preset for video compression:
  - High quality.
  - Recommended.
  - Small size.
- Keep or remove audio during MP4 compression.
- Fast mode for faster compression with likely larger output.
- Estimate output size after video probing.
- Show progress based on FFmpeg output timecode when duration is known.
- Cancel a running FFmpeg process.
- Multilingual UI:
  - Japanese default.
  - Chinese.
  - English.
- Package as:
  - Portable folder.
  - Single-file EXE.

## Design Decisions

- Single main source file: most logic lives in `src/video_tool_app.py`.
- Two package variants kept: portable folder for faster startup, one-file EXE for easy copying.
- Default Japanese UI: README is Japanese, so the app starts in Japanese by default.
- Language switcher in the top-right: language switching updates existing widgets instead of rebuilding the window.
- No hardware encoding for now: it was removed because detected encoder availability and file-size/quality tradeoffs were confusing for this simple app.
- FFmpeg is prepared by script and bundled per build variant.
- Do not track large FFmpeg binaries: `.gitignore` excludes `portable-folder-version/bin/*.exe` and `onefile-version/bin/*.exe`.
- Output estimation is approximate and is not a real encode preview.

## Dependencies And Environment

Required for source execution:

- Python
- PySide6
- FFmpeg and FFprobe available in one of the app search paths

Required for packaging:

- PyInstaller
- FFmpeg and FFprobe copied into each package variant's `bin` folder

Recommended setup:

```powershell
python -m pip install -r requirements.txt
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-ffmpeg.ps1
```

Search order for FFmpeg tools, based on `find_tool()`:

1. `%LOCALAPPDATA%\Video2MP3\`
2. Current working directory `bin\`
3. App root `bin\`
4. PyInstaller bundled root `bin\`
5. System `PATH`

For one-file builds, bundled FFmpeg binaries are copied to:

```text
%LOCALAPPDATA%\Video2MP3\
```

## Current Build Outputs

Expected output paths after builds:

```text
portable-folder-version/dist/Video2MP3/Video2MP3.exe
onefile-version/dist/Video2MP3.exe
```

The portable folder build must be moved as a whole folder:

```text
portable-folder-version/dist/Video2MP3/
```

Moving only `Video2MP3.exe` from the portable folder build will not work.

## Git State Notes

Observed during handoff work:

- Branch: `master`
- Remote: `origin https://github.com/HitachiSyu/video2mp3.git`

Use `git status --short` before making changes.

## Do Not Commit

Do not commit:

- `portable-folder-version/bin/ffmpeg.exe`
- `portable-folder-version/bin/ffprobe.exe`
- `onefile-version/bin/ffmpeg.exe`
- `onefile-version/bin/ffprobe.exe`
- `portable-folder-version/build/`
- `portable-folder-version/dist/`
- `portable-folder-version/*.spec`
- `onefile-version/build/`
- `onefile-version/dist/`
- `onefile-version/*.spec`
- `ffmpeg-release-essentials.zip`
- `ffmpeg-extracted/`
- `tmp/`
- `tmp/ffmpeg-setup/`
- `__pycache__/`
- `*.pyc`
- `*.log`
- release zips or copied release EXE files

## Known Issues / Risks

- No automated GUI screenshot regression test exists.
- No unit tests exist.
- Output-size estimation is approximate and may differ significantly from actual FFmpeg output.
- FFmpeg license obligations for bundled release distribution must be confirmed before public binary release.
- Cross-platform support outside Windows is 未确认.
- The one-file EXE may start slower because it must unpack runtime files.

## Recent Development Context

Recent user-driven changes before this handoff:

- Built two variants: portable folder and one-file EXE.
- Improved UI layout and minimum window size to prevent controls from being squeezed.
- Moved estimated output size under the output path.
- Added estimated output size updates for quality preset changes.
- Added and then removed hardware encoding.
- Added fast mode.
- Added app icon.
- Added explicit checkbox styling with a checkmark SVG.
- Converted UI default language to Japanese.
- Added runtime language switching for Japanese, Chinese, and English.
- Removed the default-looking shadow/dropdown button style from the language combo box.
- Added `scripts/setup-ffmpeg.ps1` for reproducible FFmpeg setup on new machines.

## Future TODO

- Pin dependency versions in `requirements.txt` if fully reproducible builds become necessary.
- Add automated tests for command generation and language switching.
- Consider a screenshot-based UI smoke test if Playwright/Qt tooling is introduced.
- Document FFmpeg binary source and license obligations clearly in release notes.
- Consider storing selected language in user settings if persistence is desired.
- Consider adding drag-and-drop file input if requested.
- Consider signing Windows executables if public distribution becomes serious.

## Guidance For Future Maintainers

- Start by reading `src/video_tool_app.py`; it is the source of truth for behavior.
- Keep changes small and verify both package variants.
- Do not assume ignored binaries are absent locally; check `git ls-files` to know what is tracked.
- If touching Japanese/Chinese text, verify encoding and display in the built app, not just terminal output.
- If setting up a fresh machine, run `scripts/setup-ffmpeg.ps1` before building.
- If touching packaging, test both `--self-test` and `--smoke-test` on both generated executables.
