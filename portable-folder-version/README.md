# Video2MP3 ポータブルフォルダ版

このディレクトリは、ポータブルフォルダ版のビルドと確認に使います。

## 直接実行

```text
portable-folder-version/dist/Video2MP3/Video2MP3.exe
```

別の PC に移す場合は、次のフォルダ全体をコピーしてください。

```text
portable-folder-version/dist/Video2MP3/
```

`Video2MP3.exe` だけをコピーしても動作しません。ポータブルフォルダ版は、同じフォルダ内の `_internal` にある実行時ファイルを利用します。

## ビルド

ビルド前に FFmpeg 関連ファイルを配置してください。

```text
portable-folder-version/bin/ffmpeg.exe
portable-folder-version/bin/ffprobe.exe
```

ビルドコマンド：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File portable-folder-version\build-portable.ps1
```

ビルド成果物：

```text
portable-folder-version/dist/Video2MP3/Video2MP3.exe
```
