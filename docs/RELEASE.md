# Release Guide

## Release Goal

Release Video2MP3 as a local Windows desktop app in two formats:

- Portable folder build.
- Single-file EXE build.

The portable folder build is better for startup speed. The single-file EXE is easier to copy.

## Pre-Release Checklist

1. Confirm the working tree.

```powershell
git status --short
```

2. Prepare FFmpeg if needed.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-ffmpeg.ps1
```

3. Confirm FFmpeg binaries exist locally.

```powershell
Test-Path portable-folder-version\bin\ffmpeg.exe
Test-Path portable-folder-version\bin\ffprobe.exe
Test-Path onefile-version\bin\ffmpeg.exe
Test-Path onefile-version\bin\ffprobe.exe
```

4. Run source checks.

```powershell
python -m py_compile src\video_tool_app.py
python src\video_tool_app.py --smoke-test
```

5. Build both variants.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File portable-folder-version\build-portable.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File onefile-version\build-onefile.ps1
```

6. Verify built executables.

```powershell
.\portable-folder-version\dist\Video2MP3\Video2MP3.exe --self-test
.\portable-folder-version\dist\Video2MP3\Video2MP3.exe --smoke-test
.\onefile-version\dist\Video2MP3.exe --self-test
.\onefile-version\dist\Video2MP3.exe --smoke-test
```

7. Manually open the UI and check:

- Default language is Japanese.
- Language switcher changes to Chinese and English.
- The language dropdown does not show the old shadowed Windows-style right button.
- File picker opens.
- MP4/MP3 mode switching works.
- Quality options disable when MP3 mode is selected.
- Estimated output size updates after selecting a video.
- Cancel button is available while processing.

## Output Artifacts

Portable folder artifact:

```text
portable-folder-version/dist/Video2MP3/
```

The whole folder must be distributed.

Single-file artifact:

```text
onefile-version/dist/Video2MP3.exe
```

## Package Release Assets

Create a portable zip and copied one-file EXE from the repository root:

```powershell
Compress-Archive -LiteralPath portable-folder-version\dist\Video2MP3 -DestinationPath Video2MP3-portable-folder.zip -Force
Copy-Item -LiteralPath onefile-version\dist\Video2MP3.exe -Destination Video2MP3-onefile.exe -Force
```

Recommended GitHub Release assets:

```text
Video2MP3-onefile.exe
Video2MP3-portable-folder.zip
```

Do not commit these generated release assets to Git.

## Create GitHub Release

If GitHub CLI is installed and authenticated:

```powershell
gh release create v0.1.0 Video2MP3-onefile.exe Video2MP3-portable-folder.zip --title "Video2MP3 v0.1.0" --notes "Initial packaged release."
```

The exact release tag/version is 未确认 and should be chosen by the maintainer.

If GitHub CLI is not available, create the release from the GitHub web UI and upload the same two files.

## License / Legal Notes

The app uses FFmpeg for media processing.

Before distributing binaries that bundle FFmpeg:

- Confirm the exact FFmpeg build source.
- Confirm whether the build is LGPL/GPL.
- Confirm redistribution requirements.
- Include required license notices if distributing FFmpeg together with the app.

Current FFmpeg binary source and license status: 未确认.

## GitHub Notes

Observed remote:

```text
origin https://github.com/HitachiSyu/video2mp3.git
```

Observed branch:

```text
master
```

Push current branch with upstream if needed:

```powershell
git push --set-upstream origin master
```

## Files That Should Not Be Committed

These can be attached to GitHub Releases, but should not be committed:

```text
portable-folder-version/dist/
onefile-version/dist/
portable-folder-version/build/
onefile-version/build/
portable-folder-version/bin/ffmpeg.exe
portable-folder-version/bin/ffprobe.exe
onefile-version/bin/ffmpeg.exe
onefile-version/bin/ffprobe.exe
Video2MP3-onefile.exe
Video2MP3-portable-folder.zip
tmp/
```

## Files That Should Be In Git

Important tracked source/config/documentation files:

```text
.gitignore
AGENTS.md
README.md
assets/check.svg
assets/video2mp3.ico
assets/video2mp3.png
docs/DEVELOPMENT.md
docs/HANDOVER.md
docs/RELEASE.md
onefile-version/README.md
onefile-version/bin/.gitkeep
onefile-version/build-onefile.ps1
portable-folder-version/README.md
portable-folder-version/bin/.gitkeep
portable-folder-version/build-portable.ps1
portable-folder-version/launch.bat
scripts/setup-ffmpeg.ps1
src/video_tool_app.py
```

## Rollback Notes

If a release build has a problem:

1. Remove or replace the GitHub Release assets.
2. Rebuild from the last known good commit.
3. Run executable checks again.
4. Upload corrected artifacts with a clear note.

There is no automatic updater in the app. User update flow is manual download/replacement.
