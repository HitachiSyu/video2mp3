# Video2MP3

Video2MP3 は、ローカル環境で動作するシンプルなデスクトップツールです。

主な用途は次の 2 つです。

- 動画を MP4 に圧縮する
- 動画から音声を抽出して MP3 に変換する

ファイルをサーバーへアップロードする必要はありません。すべての処理はローカル PC 上で FFmpeg を使って実行されます。

## 機能

- ローカル動画ファイルの選択
- 圧縮済み MP4 として出力
- MP3 音声として出力
- 動画圧縮の品質プリセット
  - 高品質
  - 推奨
  - 小サイズ
- 動画圧縮時に音声を残すかどうかを選択可能
- 大きな動画では、最初に処理中インジケーターを表示し、動画の長さを取得できた後にパーセント表示へ切り替え

## 2 つの配布形式

このプロジェクトには、試しやすいように 2 種類のビルドを残しています。

| 形式 | パス | 特徴 | 向いている用途 |
| --- | --- | --- | --- |
| ポータブルフォルダ版 | `portable-folder-version/dist/Video2MP3/Video2MP3.exe` | 起動が速い。フォルダ全体を保持する必要がある | 自分用に継続利用する、USB メモリやクラウド同期フォルダに置く |
| 単一 EXE 版 | `onefile-version/dist/Video2MP3.exe` | EXE 1 つだけでコピーしやすい。起動はポータブルフォルダ版より遅くなりやすい | 他の PC にすぐ持っていく、人に渡す |

簡単に言うと：

- 起動速度を優先するなら、ポータブルフォルダ版
- コピーしやすさを優先するなら、単一 EXE 版

## 使い方

### ポータブルフォルダ版

実行ファイル：

```text
portable-folder-version/dist/Video2MP3/Video2MP3.exe
```

別の PC に移す場合は、次のフォルダ全体をコピーしてください。

```text
portable-folder-version/dist/Video2MP3/
```

`Video2MP3.exe` だけをコピーしても動作しません。ポータブルフォルダ版は、同じフォルダ内の `_internal` にある実行時ファイルを利用します。

### 単一 EXE 版

実行ファイル：

```text
onefile-version/dist/Video2MP3.exe
```

単一 EXE 版は起動時に内部の実行環境を展開します。また、FFmpeg 関連の実行ファイルは次の場所にキャッシュされます。

```text
%LOCALAPPDATA%\Video2MP3\
```

## 技術構成

- GUI：PySide6 / Qt
- 動画処理：FFmpeg
- パッケージング：PyInstaller
- 主な対象環境：Windows

動画圧縮は H.264 + CRF を利用しています。

品質プリセットの目安：

- 高品質：`crf 20`
- 推奨：`crf 23`
- 小サイズ：`crf 28`

MP3 抽出には `libmp3lame` の高品質 VBR 設定を利用しています。

## ソースから実行する

Python と PySide6 が必要です。

```powershell
python -m pip install PySide6
```

実行：

```powershell
python src\video_tool_app.py
```

ソースから実行する場合は、`ffmpeg.exe` と `ffprobe.exe` が見つかる必要があります。

アプリは次の順に探します。

- `%LOCALAPPDATA%\Video2MP3\`
- カレントディレクトリの `bin\`
- アプリ本体ディレクトリの `bin\`
- システムの `PATH`

## ビルド

PyInstaller をインストールします。

```powershell
python -m pip install pyinstaller
```

ビルド前に、次の場所へ FFmpeg 関連ファイルを配置してください。

```text
portable-folder-version/bin/ffmpeg.exe
portable-folder-version/bin/ffprobe.exe
onefile-version/bin/ffmpeg.exe
onefile-version/bin/ffprobe.exe
```

ポータブルフォルダ版をビルド：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File portable-folder-version\build-portable.ps1
```

単一 EXE 版をビルド：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File onefile-version\build-onefile.ps1
```

## 注意

元の動画がすでに十分圧縮されている場合、再圧縮してもファイルサイズがあまり小さくならないことがあります。場合によっては、サイズが大きくなることもあります。

圧縮結果は、元動画のコーデック、ビットレート、解像度、映像の複雑さ、選択した品質プリセットによって変わります。

このプロジェクトは FFmpeg を利用します。FFmpeg を同梱して配布する場合は、利用している FFmpeg ビルドのライセンス条件を確認してください。
