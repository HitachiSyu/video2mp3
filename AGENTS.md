# AGENTS.md

This repository contains **Video2MP3**, a small local Windows desktop tool for compressing video to MP4 or extracting MP3 audio.

## First Files To Read

1. `docs/HANDOVER.md` - project goal, current state, decisions, and recent context.
2. `docs/DEVELOPMENT.md` - new-machine setup, run, test, and build commands.
3. `docs/RELEASE.md` - packaging and GitHub Releases checklist.
4. `src/video_tool_app.py` - the single main PySide6 application.
5. `.gitignore` - important because generated binaries and FFmpeg executables are intentionally excluded.

## New Machine Bootstrap

For a fresh Windows machine or a new Codex workspace, use this sequence from the repository root:

```powershell
python -m pip install -r requirements.txt
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-ffmpeg.ps1
python -m py_compile src\video_tool_app.py
python src\video_tool_app.py --smoke-test
python src\video_tool_app.py --self-test
```

`scripts/setup-ffmpeg.ps1` downloads FFmpeg essentials and copies `ffmpeg.exe` / `ffprobe.exe` into both build variant `bin` folders.

## Working Rules For Future AI Agents

- Preserve the two build variants:
  - `portable-folder-version`
  - `onefile-version`
- Keep the UI default language as Japanese unless the user asks otherwise.
- Keep language switching support for Japanese, Chinese, and English.
- Do not reintroduce hardware encoding without discussing quality/size tradeoffs with the user first.
- Do not commit generated PyInstaller output, FFmpeg binaries, local caches, downloaded FFmpeg archives, or release zips.
- Use `scripts/setup-ffmpeg.ps1` instead of adding FFmpeg binaries to Git.
- Use GitHub Releases for built EXE/ZIP distribution, not normal Git commits.
- Prefer small, direct changes in `src/video_tool_app.py`; the app is intentionally simple and single-file.

## Required Checks

After source/UI changes:

```powershell
python -m py_compile src\video_tool_app.py
python src\video_tool_app.py --smoke-test
```

After rebuilding executables:

```powershell
.\portable-folder-version\dist\Video2MP3\Video2MP3.exe --self-test
.\portable-folder-version\dist\Video2MP3\Video2MP3.exe --smoke-test
.\onefile-version\dist\Video2MP3.exe --self-test
.\onefile-version\dist\Video2MP3.exe --smoke-test
```

## Current Project Assumptions

- Primary target OS: Windows.
- GUI framework: PySide6 / Qt.
- Packaging: PyInstaller.
- Media engine: FFmpeg / FFprobe.
- Python version used in the current environment: Python 3.14.5, based on PyInstaller build logs.
- Exact minimum supported Python version: 未确认.
- Exact minimum supported Windows version: 未确认.
- Exact FFmpeg license/build source intended for release distribution: 未确认.

## Git Notes

- Branch observed during handoff work: `master`.
- Remote observed during handoff work: `origin https://github.com/HitachiSyu/video2mp3.git`.
- Git tracks `.gitkeep` placeholders under both `bin` directories, but ignores actual `ffmpeg.exe` and `ffprobe.exe`.
- A clean working tree should not include `build/`, `dist/`, `*.spec`, `__pycache__/`, release zips, or FFmpeg `.exe` files.
