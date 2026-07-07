# Video2MP3 ポータブルフォルダー版

このディレクトリは、ポータブルフォルダー版のビルドと確認に使います。

## 実行ファイル

ビルド後の実行ファイル:

```text
portable-folder-version/dist/Video2MP3/Video2MP3.exe
```

別の PC に移す場合は、次のフォルダー全体をコピーしてください。

```text
portable-folder-version/dist/Video2MP3/
```

`Video2MP3.exe` だけをコピーしても動作しません。ポータブルフォルダー版は同じフォルダー内の `_internal` にある実行時ファイルを利用します。

## FFmpeg の準備

リポジトリルートから次を実行します。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-ffmpeg.ps1
```

このスクリプトが次のファイルを配置します。

```text
portable-folder-version/bin/ffmpeg.exe
portable-folder-version/bin/ffprobe.exe
```

これらの `.exe` は Git にコミットしません。

## ビルド

リポジトリルートから実行します。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File portable-folder-version\build-portable.ps1
```

## 確認

```powershell
.\portable-folder-version\dist\Video2MP3\Video2MP3.exe --self-test
.\portable-folder-version\dist\Video2MP3\Video2MP3.exe --smoke-test
```
