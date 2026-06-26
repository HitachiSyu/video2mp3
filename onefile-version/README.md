# Video2MP3 単一 EXE 版

このディレクトリは、単一 EXE 版のビルドと確認に使います。

## 直接実行

```text
onefile-version/dist/Video2MP3.exe
```

単一 EXE 版はコピーしやすい一方で、起動時に実行環境を展開するため、ポータブルフォルダ版より起動が遅くなりやすいです。

## ビルド

ビルド前に FFmpeg 関連ファイルを配置してください。

```text
onefile-version/bin/ffmpeg.exe
onefile-version/bin/ffprobe.exe
```

ビルドコマンド：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File onefile-version\build-onefile.ps1
```

ビルド成果物：

```text
onefile-version/dist/Video2MP3.exe
```

初回起動時、アプリは FFmpeg 関連ファイルを次の場所にキャッシュします。

```text
%LOCALAPPDATA%\Video2MP3\
```
