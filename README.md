# Video2MP3

<p align="center">
  <img src="バックグラウンド.png" alt="Video2MP3 background" width="100%">
</p>

<p align="center">
  <img src="アイコン.png" alt="Video2MP3 icon" width="180">
</p>

<p align="center">
  <strong>ローカル PC 上で動画圧縮と MP3 抽出を行うシンプルな Windows デスクトップアプリ</strong>
</p>

> アイコン画像: [`アイコン.png`](アイコン.png)  
> 背景画像: [`バックグラウンド.png`](バックグラウンド.png)  
> 旧アイコン画像: [`assets/video2mp3.png`](assets/video2mp3.png)  
> Windows アイコン: [`assets/video2mp3.ico`](assets/video2mp3.ico)  

## 概要

Video2MP3 は、ローカル PC 上で動画圧縮と MP3 抽出を行うシンプルな Windows デスクトップアプリです。

主な用途は次の 2 つです。

- 動画を MP4 に圧縮する
- 動画から音声を抽出して MP3 に変換する

動画ファイルをサーバーへアップロードする必要はありません。処理はすべてローカル PC 上で FFmpeg を使って実行されます。

## 機能

- ローカル動画ファイルの選択
- 圧縮済み MP4 として出力
- MP3 音声として出力
- 動画圧縮の品質プリセット
  - 高品質
  - おすすめ
  - 小サイズ
- 動画圧縮時に音声を残すかどうかを選択
- 高速モード
- 推定出力サイズの表示
- FFmpeg の進捗表示
- 処理キャンセル
- UI 言語切り替え
  - 日本語
  - 中文
  - English

## 2 つの配布形式

| 形式 | パス | 特徴 |
| --- | --- | --- |
| ポータブルフォルダー版 | `portable-folder-version/dist/Video2MP3/Video2MP3.exe` | 起動が比較的速い。フォルダー全体を移動する必要があります。 |
| 単一 EXE 版 | `onefile-version/dist/Video2MP3.exe` | 1 つの EXE だけでコピーしやすい。初回起動はやや遅くなりやすいです。 |

## 別 PC で開発環境を作る最短手順

新しい PC や新しい Codex セッションで開発を続ける場合は、まずこの順番で進めます。

```powershell
git clone https://github.com/HitachiSyu/video2mp3.git
cd video2mp3
python -m pip install -r requirements.txt
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-ffmpeg.ps1
python -m py_compile src\video_tool_app.py
python src\video_tool_app.py --smoke-test
```

FFmpeg は Git にコミットしていません。`scripts/setup-ffmpeg.ps1` が FFmpeg をダウンロードし、次の場所へ配置します。

```text
portable-folder-version/bin/ffmpeg.exe
portable-folder-version/bin/ffprobe.exe
onefile-version/bin/ffmpeg.exe
onefile-version/bin/ffprobe.exe
```

このため、別 PC でも GitHub からソースを取得し、セットアップスクリプトを実行すれば開発を再開できます。

## ソースから起動

```powershell
python src\video_tool_app.py
```

FFmpeg / FFprobe が見つかるか確認するには次を実行します。

```powershell
python src\video_tool_app.py --self-test
```

正常なら `ok` と表示されます。

## ビルド

事前に FFmpeg を準備します。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-ffmpeg.ps1
```

ポータブルフォルダー版をビルドします。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File portable-folder-version\build-portable.ps1
```

単一 EXE 版をビルドします。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File onefile-version\build-onefile.ps1
```

## ビルド後の確認

```powershell
.\portable-folder-version\dist\Video2MP3\Video2MP3.exe --self-test
.\portable-folder-version\dist\Video2MP3\Video2MP3.exe --smoke-test
.\onefile-version\dist\Video2MP3.exe --self-test
.\onefile-version\dist\Video2MP3.exe --smoke-test
```

## GitHub Releases での配布

実行ファイルやポータブル版 zip は Git リポジトリに直接コミットしません。GitHub Releases の添付ファイルとして配布します。

推奨する Release 添付ファイル:

- `Video2MP3-onefile.exe`
- `Video2MP3-portable-folder.zip`

## 技術構成

- GUI: PySide6 / Qt
- 動画処理: FFmpeg / FFprobe
- パッケージング: PyInstaller
- 主な対象環境: Windows

動画圧縮は H.264 + CRF を使用します。

品質プリセット:

- 高品質: `crf 20`
- おすすめ: `crf 23`
- 小サイズ: `crf 28`

MP3 抽出は右側の音質プリセットで切り替えます。

- 高品質: `libmp3lame -q:a 2` の VBR
- おすすめ: `128k`
- 小サイズ: `64k`

## リポジトリに入れないもの

次のファイルは `.gitignore` で除外しています。

```text
portable-folder-version/bin/*.exe
onefile-version/bin/*.exe
portable-folder-version/build/
portable-folder-version/dist/
onefile-version/build/
onefile-version/dist/
ffmpeg-release-essentials.zip
ffmpeg-extracted/
tmp/
__pycache__/
```

FFmpeg やビルド済み EXE は大きいため、Git の履歴に入れず、必要に応じてセットアップスクリプトまたは GitHub Releases から取得します。

## 詳細ドキュメント

開発を引き継ぐ場合は、次の順に読むと状況を把握しやすいです。

1. `AGENTS.md`
2. `docs/HANDOVER.md`
3. `docs/DEVELOPMENT.md`
4. `docs/RELEASE.md`
5. `src/video_tool_app.py`

## 注意

FFmpeg を同梱して配布する場合は、使用している FFmpeg ビルドのライセンス条件を確認してください。現在の FFmpeg ビルド元とライセンス状態は未確認です。
