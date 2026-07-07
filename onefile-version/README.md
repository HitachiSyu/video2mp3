# Video2MP3 単一 EXE 版

このディレクトリは、単一 EXE 版のビルドと確認に使います。

## 実行ファイル

ビルド後の実行ファイル:

```text
onefile-version/dist/Video2MP3.exe
```

単一 EXE 版はコピーしやすい一方で、起動時に内部の実行環境を展開するため、ポータブルフォルダー版より起動が遅くなることがあります。

初回起動時、アプリは FFmpeg 関連ファイルを次の場所にキャッシュします。

```text
%LOCALAPPDATA%\Video2MP3\
```

## FFmpeg の準備

リポジトリルートから次を実行します。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-ffmpeg.ps1
```

このスクリプトが次のファイルを配置します。

```text
onefile-version/bin/ffmpeg.exe
onefile-version/bin/ffprobe.exe
```

これらの `.exe` は Git にコミットしません。

## ビルド

リポジトリルートから実行します。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File onefile-version\build-onefile.ps1
```

## 確認

```powershell
.\onefile-version\dist\Video2MP3.exe --self-test
.\onefile-version\dist\Video2MP3.exe --smoke-test
```
