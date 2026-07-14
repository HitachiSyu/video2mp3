import os
import re
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from PySide6.QtCore import QObject, QProcess, QProcessEnvironment, QTimer, Qt, QThread, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)


APP_NAME = "Video2MP3"
CACHE_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / APP_NAME

PRESETS = {
    "high": {"crf": "20", "preset": "slow", "audio": "128k", "ratio": 0.75},
    "balanced": {"crf": "23", "preset": "medium", "audio": "96k", "ratio": 0.5},
    "small": {"crf": "28", "preset": "fast", "audio": "64k", "ratio": 0.3},
}

FAST_PRESETS = {
    "high": "medium",
    "balanced": "fast",
    "small": "veryfast",
}

AUDIO_PRESETS = {
    "high": {"args": ["-codec:a", "libmp3lame", "-q:a", "2"], "estimate_bps": 192_000},
    "balanced": {"args": ["-codec:a", "libmp3lame", "-b:a", "128k"], "estimate_bps": 128_000},
    "small": {"args": ["-codec:a", "libmp3lame", "-b:a", "64k"], "estimate_bps": 64_000},
}

LANGUAGES = {
    "ja": "日本語",
    "zh": "中文",
    "en": "English",
}

I18N = {
    "ja": {
        "subtitle": "ローカル動画圧縮と MP3 変換。ポータブル版と単一ファイル版で同じ画面を使います。",
        "language": "言語",
        "input_file": "入力ファイル",
        "input_placeholder": "mp4、mov、mkv、avi などの動画ファイルを選択",
        "choose": "選択",
        "output_mode": "出力モード",
        "mode_compress_title": "動画を MP4 に圧縮",
        "mode_compress_hint": "H.264 エンコード、互換性優先",
        "mode_mp3_title": "MP3 を抽出",
        "mode_mp3_hint": "音声のみ保存。講義、インタビュー、素材向け",
        "output_location": "出力先",
        "output_placeholder": "初期値は元動画と同じフォルダー",
        "save_as": "保存先",
        "status_section": "処理状況",
        "quality": "品質プリセット",
        "audio_quality": "音質プリセット",
        "preset_high_label": "高品質",
        "preset_high_hint": "元画質に近い、ファイル大きめ",
        "preset_balanced_label": "おすすめ",
        "preset_balanced_hint": "日常圧縮の標準設定",
        "preset_small_label": "小サイズ",
        "preset_small_hint": "ファイルサイズを優先して縮小",
        "audio_preset_high_hint": "高品質 VBR、音楽や素材向け",
        "audio_preset_balanced_hint": "128 kbps、普段使いの標準設定",
        "audio_preset_small_hint": "64 kbps、音声中心で小さく保存",
        "options": "オプション",
        "keep_audio": "動画圧縮時に音声を残す",
        "fast_mode": "高速モード",
        "fast_tooltip": "圧縮速度は上がりますが、出力ファイルは通常モードより約 5% - 20% 大きくなることがあります。",
        "estimate_choose": "推定出力サイズ：動画を選択すると表示",
        "estimate_unknown": "推定出力サイズ：不明",
        "estimate_value": "推定出力サイズ：約 {size}",
        "note_fast": "高速モードは圧縮速度を上げますが、ファイルは通常モードより約 5% - 20% 大きくなることがあります。",
        "note_audio": "MP3 抽出は選択した音質設定を使用します。音声中心なら小サイズでも十分な場合があります。",
        "note_with_original": "動画圧縮は H.264 + CRF、MP3 は選択した音質設定を使用します。元ファイル：{size}。推定値は参考です。",
        "ready": "動画ファイルを選択して開始",
        "ffmpeg_missing": "FFmpeg: 見つかりません。bin フォルダーに入れてください",
        "dialog_open_title": "動画ファイルを選択",
        "dialog_video_filter": "動画ファイル (*.mp4 *.mov *.mkv *.avi *.wmv *.flv *.webm *.m4v);;すべてのファイル (*.*)",
        "dialog_save_title": "出力ファイルを選択",
        "dialog_mp3_filter": "MP3 音声 (*.mp3)",
        "dialog_mp4_filter": "MP4 動画 (*.mp4)",
        "estimating": "推定中...",
        "missing_ffmpeg_error": "ffmpeg.exe が見つかりません",
        "missing_output": "出力ファイルを選択してください",
        "missing_input": "有効な入力ファイルを選択してください",
        "same_file": "出力ファイルは入力ファイルを上書きできません",
        "cannot_start": "開始できません",
        "starting_ffmpeg": "FFmpeg を起動しています...",
        "processing": "処理中...",
        "processing_pct": "処理中... {pct}%",
        "failed_ffmpeg_start": "失敗：FFmpeg の起動に失敗しました",
        "canceled": "キャンセルしました",
        "done": "完了、所要時間 {elapsed:.1f} 秒",
        "failed": "失敗：{reason}",
        "ffmpeg_exit": "FFmpeg 終了コード {code}",
        "canceling": "キャンセルしています...",
        "start": "開始",
        "cancel": "キャンセル",
        "unknown": "不明",
    },
    "zh": {
        "subtitle": "本地视频压缩与 MP3 转换，绿色版和单文件版共用同一套界面。",
        "language": "语言",
        "input_file": "输入文件",
        "input_placeholder": "选择 mp4、mov、mkv、avi 等视频文件",
        "choose": "选择",
        "output_mode": "输出模式",
        "mode_compress_title": "压缩视频 MP4",
        "mode_compress_hint": "H.264 编码，兼容性优先",
        "mode_mp3_title": "提取为 MP3",
        "mode_mp3_hint": "只保留音频，适合课程、访谈、素材",
        "output_location": "输出位置",
        "output_placeholder": "默认输出到原视频同目录",
        "save_as": "保存为",
        "status_section": "处理状态",
        "quality": "质量档位",
        "audio_quality": "音质档位",
        "preset_high_label": "高质量",
        "preset_high_hint": "更接近原画，文件较大",
        "preset_balanced_label": "推荐",
        "preset_balanced_hint": "日常压缩的默认选择",
        "preset_small_label": "小体积",
        "preset_small_hint": "优先缩小体积",
        "audio_preset_high_hint": "高质量 VBR，适合音乐和素材",
        "audio_preset_balanced_hint": "128 kbps，日常听感的默认选择",
        "audio_preset_small_hint": "64 kbps，适合人声并优先缩小体积",
        "options": "选项",
        "keep_audio": "压缩视频时保留音频",
        "fast_mode": "快速模式",
        "fast_tooltip": "压缩速度更快，但输出文件通常会比普通模式大约 5% - 20%。",
        "estimate_choose": "预计输出大小：选择视频后显示",
        "estimate_unknown": "预计输出大小：未知",
        "estimate_value": "预计输出大小：约 {size}",
        "note_fast": "快速模式会提升压缩速度，但文件通常会比普通模式大约 5% - 20%。",
        "note_audio": "MP3 提取会使用所选音质设置。以人声为主时，小体积通常也够用。",
        "note_with_original": "视频压缩使用 H.264 + CRF；MP3 使用所选音质设置。原文件：{size}。预计值仅供参考。",
        "ready": "选择视频文件后开始处理",
        "ffmpeg_missing": "FFmpeg: 未找到，请放入 bin 目录",
        "dialog_open_title": "选择视频文件",
        "dialog_video_filter": "视频文件 (*.mp4 *.mov *.mkv *.avi *.wmv *.flv *.webm *.m4v);;所有文件 (*.*)",
        "dialog_save_title": "选择输出文件",
        "dialog_mp3_filter": "MP3 音频 (*.mp3)",
        "dialog_mp4_filter": "MP4 视频 (*.mp4)",
        "estimating": "正在估算...",
        "missing_ffmpeg_error": "没有找到 ffmpeg.exe",
        "missing_output": "请选择输出文件",
        "missing_input": "请选择有效的输入文件",
        "same_file": "输出文件不能覆盖输入文件",
        "cannot_start": "无法开始",
        "starting_ffmpeg": "正在启动 FFmpeg...",
        "processing": "处理中...",
        "processing_pct": "处理中... {pct}%",
        "failed_ffmpeg_start": "失败：FFmpeg 启动失败",
        "canceled": "已取消",
        "done": "完成，用时 {elapsed:.1f} 秒",
        "failed": "失败：{reason}",
        "ffmpeg_exit": "FFmpeg 退出码 {code}",
        "canceling": "正在取消...",
        "start": "开始处理",
        "cancel": "取消",
        "unknown": "未知",
    },
    "en": {
        "subtitle": "Local video compression and MP3 conversion. The portable and one-file builds share the same interface.",
        "language": "Language",
        "input_file": "Input File",
        "input_placeholder": "Choose an mp4, mov, mkv, avi, or other video file",
        "choose": "Choose",
        "output_mode": "Output Mode",
        "mode_compress_title": "Compress to MP4",
        "mode_compress_hint": "H.264 encoding, compatibility first",
        "mode_mp3_title": "Extract MP3",
        "mode_mp3_hint": "Audio only, suitable for classes, interviews, and source clips",
        "output_location": "Output Location",
        "output_placeholder": "Defaults to the source video folder",
        "save_as": "Save As",
        "status_section": "Status",
        "quality": "Quality Preset",
        "audio_quality": "Audio Quality",
        "preset_high_label": "High Quality",
        "preset_high_hint": "Closer to original quality, larger file",
        "preset_balanced_label": "Recommended",
        "preset_balanced_hint": "Default choice for everyday compression",
        "preset_small_label": "Small Size",
        "preset_small_hint": "Prioritize smaller file size",
        "audio_preset_high_hint": "High-quality VBR for music and source clips",
        "audio_preset_balanced_hint": "128 kbps, default everyday listening quality",
        "audio_preset_small_hint": "64 kbps, smaller files for voice-first audio",
        "options": "Options",
        "keep_audio": "Keep audio when compressing video",
        "fast_mode": "Fast Mode",
        "fast_tooltip": "Compression is faster, but output files are usually about 5% - 20% larger than normal mode.",
        "estimate_choose": "Estimated output size: shown after choosing a video",
        "estimate_unknown": "Estimated output size: unknown",
        "estimate_value": "Estimated output size: about {size}",
        "note_fast": "Fast mode improves compression speed, but files are usually about 5% - 20% larger than normal mode.",
        "note_audio": "MP3 extraction uses the selected audio quality. Small size can be enough for voice-first audio.",
        "note_with_original": "Video compression uses H.264 + CRF; MP3 uses the selected audio quality. Source file: {size}. Estimates are for reference only.",
        "ready": "Choose a video file to start",
        "ffmpeg_missing": "FFmpeg: not found. Put it in the bin folder",
        "dialog_open_title": "Choose Video File",
        "dialog_video_filter": "Video files (*.mp4 *.mov *.mkv *.avi *.wmv *.flv *.webm *.m4v);;All files (*.*)",
        "dialog_save_title": "Choose Output File",
        "dialog_mp3_filter": "MP3 audio (*.mp3)",
        "dialog_mp4_filter": "MP4 video (*.mp4)",
        "estimating": "Estimating...",
        "missing_ffmpeg_error": "ffmpeg.exe was not found",
        "missing_output": "Choose an output file",
        "missing_input": "Choose a valid input file",
        "same_file": "The output file cannot overwrite the input file",
        "cannot_start": "Cannot Start",
        "starting_ffmpeg": "Starting FFmpeg...",
        "processing": "Processing...",
        "processing_pct": "Processing... {pct}%",
        "failed_ffmpeg_start": "Failed: FFmpeg could not start",
        "canceled": "Canceled",
        "done": "Done in {elapsed:.1f} seconds",
        "failed": "Failed: {reason}",
        "ffmpeg_exit": "FFmpeg exit code {code}",
        "canceling": "Canceling...",
        "start": "Start",
        "cancel": "Cancel",
        "unknown": "Unknown",
    },
}

def app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def bundled_root() -> Path:
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return app_root()


def resource_path(relative_path: str) -> Path:
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / relative_path  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent.parent / relative_path


def executable_name(name: str) -> str:
    return f"{name}.exe" if os.name == "nt" else name


def find_tool(name: str) -> Path | None:
    exe_name = executable_name(name)
    candidates = [
        CACHE_DIR / exe_name,
        Path.cwd() / "bin" / exe_name,
        app_root() / "bin" / exe_name,
        bundled_root() / "bin" / exe_name,
    ]

    bundled_candidate = bundled_root() / "bin" / exe_name
    if hasattr(sys, "_MEIPASS") and bundled_candidate.exists():
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cached = CACHE_DIR / exe_name
        if not cached.exists() or cached.stat().st_size != bundled_candidate.stat().st_size:
            shutil.copy2(bundled_candidate, cached)
        return cached

    for candidate in candidates:
        if candidate.exists():
            return candidate

    path_value = shutil.which(exe_name) or shutil.which(name)
    return Path(path_value) if path_value else None


def default_output_path(input_file: Path, mode: str) -> Path:
    suffix = ".mp3" if mode == "mp3" else ".mp4"
    tag = "audio" if mode == "mp3" else "compressed"
    return input_file.with_name(f"{input_file.stem}_{tag}{suffix}")


def ensure_output_suffix(output_file: Path, mode: str) -> Path:
    suffix = ".mp3" if mode == "mp3" else ".mp4"
    if output_file.suffix.lower() != suffix:
        return output_file.with_suffix(suffix)
    return output_file


def format_size(num_bytes: float) -> str:
    if num_bytes <= 0:
        return "0 B"
    units = ["B", "KB", "MB", "GB"]
    size = float(num_bytes)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.1f} {unit}" if unit != "B" else f"{size:.0f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


def seconds_from_timecode(value: str) -> float:
    hours, minutes, seconds = value.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def probe_duration(input_file: Path) -> float | None:
    ffprobe = find_tool("ffprobe")
    if not ffprobe:
        return None
    cmd = [
        str(ffprobe),
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(input_file),
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15, check=False)
        return float(result.stdout.strip()) if result.stdout.strip() else None
    except Exception:
        return None


def probe_media_info(input_file: Path) -> dict | None:
    ffprobe = find_tool("ffprobe")
    if not ffprobe:
        return None
    cmd = [
        str(ffprobe),
        "-v",
        "error",
        "-show_entries",
        "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,bit_rate",
        "-of",
        "json",
        str(input_file),
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=20, check=False)
        if result.returncode != 0 or not result.stdout.strip():
            return None
        data = json.loads(result.stdout)
        format_info = data.get("format", {})
        duration = float(format_info.get("duration") or 0)
        size = float(format_info.get("size") or input_file.stat().st_size)
        bitrate = float(format_info.get("bit_rate") or 0)
        return {"duration": duration, "size": size, "bitrate": bitrate, "streams": data.get("streams", [])}
    except Exception:
        return None


class DurationWorker(QObject):
    finished = Signal(object)

    def __init__(self, input_file: Path) -> None:
        super().__init__()
        self.input_file = input_file

    def run(self) -> None:
        self.finished.emit(probe_duration(self.input_file))


class EstimateWorker(QObject):
    finished = Signal(object, int)

    def __init__(self, input_file: Path, generation: int) -> None:
        super().__init__()
        self.input_file = input_file
        self.generation = generation

    def run(self) -> None:
        self.finished.emit(probe_media_info(self.input_file), self.generation)


class ChoiceCard(QFrame):
    def __init__(self, title: str, subtitle: str, radio: QRadioButton) -> None:
        super().__init__()
        self.setObjectName("choiceCard")
        self.radio = radio
        self.setProperty("selected", radio.isChecked())
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(64)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(12)
        layout.addWidget(radio)

        text = QVBoxLayout()
        text.setSpacing(2)
        self.title_label = QLabel(title)
        self.title_label.setObjectName("choiceTitle")
        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setObjectName("muted")
        self.subtitle_label.setWordWrap(True)
        text.addWidget(self.title_label)
        text.addWidget(self.subtitle_label)
        layout.addLayout(text, 1)

    def mousePressEvent(self, event) -> None:  # type: ignore[override]
        if self.isEnabled() and self.radio.isEnabled():
            self.radio.click()
        super().mousePressEvent(event)

    def set_selected(self, selected: bool) -> None:
        self.setProperty("selected", selected)
        self.style().unpolish(self)
        self.style().polish(self)

    def setEnabled(self, enabled: bool) -> None:  # noqa: N802
        super().setEnabled(enabled)
        self.radio.setEnabled(enabled)
        self.style().unpolish(self)
        self.style().polish(self)

    def set_subtitle(self, text: str) -> None:
        self.subtitle_label.setText(text)

    def set_texts(self, title: str, subtitle: str) -> None:
        self.title_label.setText(title)
        self.subtitle_label.setText(subtitle)


class BackgroundWidget(QWidget):
    def __init__(self, image_path: Path) -> None:
        super().__init__()
        self.background = QPixmap(str(image_path))

    def paintEvent(self, event) -> None:  # type: ignore[override]
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#f5f1ea"))
        if not self.background.isNull():
            scaled = self.background.scaled(
                self.size(),
                Qt.KeepAspectRatioByExpanding,
                Qt.SmoothTransformation,
            )
            x = (self.width() - scaled.width()) // 2
            y = (self.height() - scaled.height()) // 2
            painter.drawPixmap(x, y, scaled)
        painter.end()


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Video2MP3")
        icon = QIcon(str(resource_path("assets/app-icon.ico")))
        self.setWindowIcon(icon)
        self.resize(980, 760)
        self.setMinimumSize(960, 740)

        self.process: QProcess | None = None
        self.duration: float | None = None
        self.started_at = 0.0
        self.duration_thread: QThread | None = None
        self.duration_worker: DurationWorker | None = None
        self.estimate_thread: QThread | None = None
        self.estimate_worker: EstimateWorker | None = None
        self.estimate_threads: list[QThread] = []
        self.estimate_generation = 0
        self.media_info: dict | None = None
        self.last_output_line = ""
        self.cancel_requested = False

        self.mode = "compress"
        self.quality = "balanced"
        self.lang = "ja"
        self.mode_cards: dict[str, ChoiceCard] = {}
        self.quality_cards: dict[str, ChoiceCard] = {}
        self.section_labels: dict[str, QLabel] = {}

        self.input_edit = QLineEdit()
        self.input_edit.setFixedHeight(40)
        self.output_edit = QLineEdit()
        self.output_edit.setFixedHeight(40)
        self.estimate_label = QLabel()
        self.keep_audio = QCheckBox()
        self.keep_audio.setChecked(True)
        self.fast_mode = QCheckBox()
        self.progress = QProgressBar()
        self.status = QLabel()
        self.detail = QLabel(self.ffmpeg_status_text())
        self.start_button = QPushButton()
        self.start_button.setMinimumHeight(42)
        self.cancel_button = QPushButton()
        self.cancel_button.setMinimumHeight(42)
        self.note = QLabel()
        self.language_combo = QComboBox()

        self.build_ui()
        self.apply_styles()
        self.apply_language()

    def build_ui(self) -> None:
        root = BackgroundWidget(resource_path("assets/app-background.png"))
        root.setObjectName("root")
        outer = QVBoxLayout(root)
        outer.setContentsMargins(28, 24, 28, 24)
        outer.setSpacing(18)
        self.setCentralWidget(root)

        header = QHBoxLayout()
        header.setSpacing(12)
        self.title_label = QLabel("Video2MP3")
        self.title_label.setObjectName("title")
        header.addWidget(self.title_label, 1)
        self.language_label = QLabel()
        self.language_label.setObjectName("muted")
        header.addWidget(self.language_label)
        for code, label in LANGUAGES.items():
            self.language_combo.addItem(label, code)
        self.language_combo.setFixedWidth(128)
        self.language_combo.setCurrentIndex(0)
        self.language_combo.currentIndexChanged.connect(self.language_changed)
        header.addWidget(self.language_combo)
        outer.addLayout(header)

        self.subtitle_label = QLabel()
        self.subtitle_label.setObjectName("subtitle")
        outer.addWidget(self.subtitle_label)

        grid = QGridLayout()
        grid.setColumnStretch(0, 3)
        grid.setColumnStretch(1, 2)
        grid.setHorizontalSpacing(16)
        outer.addLayout(grid, 1)

        left = self.panel()
        right = self.panel()
        grid.addWidget(left, 0, 0)
        grid.addWidget(right, 0, 1)

        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(20, 20, 20, 20)
        left_layout.setSpacing(18)
        self.build_file_section(left_layout)
        self.build_mode_section(left_layout)
        self.build_output_section(left_layout)
        self.build_progress_section(left_layout)
        left_layout.addStretch(1)

        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(20, 20, 20, 20)
        right_layout.setSpacing(18)
        self.build_quality_section(right_layout)
        self.build_option_section(right_layout)
        right_layout.addStretch(1)

        footer = QHBoxLayout()
        footer.setSpacing(10)
        outer.addLayout(footer)
        self.detail.setObjectName("muted")
        footer.addWidget(self.detail, 1)
        self.cancel_button.setEnabled(False)
        self.cancel_button.clicked.connect(self.cancel)
        self.start_button.setObjectName("primaryButton")
        self.start_button.clicked.connect(self.start)
        footer.addWidget(self.cancel_button)
        footer.addWidget(self.start_button)

    def panel(self) -> QFrame:
        frame = QFrame()
        frame.setObjectName("panel")
        return frame

    def section_label(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("section")
        return label

    def add_section_label(self, layout: QVBoxLayout, key: str) -> QLabel:
        label = self.section_label("")
        self.section_labels[key] = label
        layout.addWidget(label)
        return label

    def build_file_section(self, layout: QVBoxLayout) -> None:
        self.add_section_label(layout, "input_file")
        row = QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(self.input_edit, 1)
        self.choose_button = QPushButton()
        self.choose_button.setFixedHeight(40)
        self.choose_button.clicked.connect(self.pick_input)
        row.addWidget(self.choose_button)
        layout.addLayout(row)

    def build_mode_section(self, layout: QVBoxLayout) -> None:
        self.add_section_label(layout, "output_mode")
        group = QButtonGroup(self)
        compress = QRadioButton()
        compress.setProperty("mode", "compress")
        compress.setChecked(True)
        mp3 = QRadioButton()
        mp3.setProperty("mode", "mp3")
        group.addButton(compress)
        group.addButton(mp3)
        group.buttonClicked.connect(self.mode_changed)
        self.mode_cards = {
            "compress": ChoiceCard("", "", compress),
            "mp3": ChoiceCard("", "", mp3),
        }
        layout.addWidget(self.mode_cards["compress"])
        layout.addWidget(self.mode_cards["mp3"])

    def build_output_section(self, layout: QVBoxLayout) -> None:
        self.add_section_label(layout, "output_location")
        row = QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(self.output_edit, 1)
        self.save_button = QPushButton()
        self.save_button.setFixedHeight(40)
        self.save_button.clicked.connect(self.pick_output)
        row.addWidget(self.save_button)
        layout.addLayout(row)
        self.estimate_label.setObjectName("note")
        self.estimate_label.setWordWrap(True)
        layout.addWidget(self.estimate_label)

    def build_progress_section(self, layout: QVBoxLayout) -> None:
        self.add_section_label(layout, "status_section")
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setFixedHeight(20)
        layout.addWidget(self.progress)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)

    def build_quality_section(self, layout: QVBoxLayout) -> None:
        self.add_section_label(layout, "quality")
        group = QButtonGroup(self)
        for key, preset in PRESETS.items():
            radio = QRadioButton()
            radio.setProperty("quality", key)
            radio.setChecked(key == "balanced")
            group.addButton(radio)
            card = ChoiceCard("", "", radio)
            self.quality_cards[key] = card
            layout.addWidget(card)
        group.buttonClicked.connect(self.quality_changed)

    def build_option_section(self, layout: QVBoxLayout) -> None:
        self.add_section_label(layout, "options")
        layout.addWidget(self.keep_audio)
        layout.addWidget(self.fast_mode)
        self.keep_audio.toggled.connect(lambda _checked: self.update_estimate_text())
        self.fast_mode.toggled.connect(lambda _checked: self.update_estimate_text())
        self.note.setObjectName("note")
        self.note.setWordWrap(True)
        layout.addWidget(self.note)
        self.update_estimate_text()

    def apply_styles(self) -> None:
        check_icon = str(resource_path("assets/check.svg")).replace("\\", "/")
        self.setStyleSheet(
            """
            QMainWindow, QWidget {
                background: #f5f1ea;
                color: #202124;
                font-family: "Microsoft YaHei UI", "Segoe UI";
                font-size: 14px;
            }
            QLabel {
                background: transparent;
            }
            QLabel#title {
                font-size: 32px;
                font-weight: 800;
                color: #1f2328;
            }
            QLabel#subtitle, QLabel#muted {
                color: #6f6a61;
            }
            QLabel#section {
                font-size: 16px;
                font-weight: 700;
                color: #1f2328;
            }
            QLabel#choiceTitle {
                font-size: 14px;
                font-weight: 700;
            }
            QLabel#note {
                color: #59544c;
                line-height: 1.4;
            }
            QFrame#panel {
                background: rgba(255, 255, 255, 128);
                border: 1px solid rgba(226, 221, 211, 128);
                border-radius: 8px;
            }
            QFrame#choiceCard {
                background: rgba(251, 250, 247, 128);
                border: 1px solid rgba(232, 226, 217, 128);
                border-radius: 8px;
            }
            QFrame#choiceCard[selected="true"] {
                background: rgba(238, 247, 245, 140);
                border: 1px solid #2f6f73;
            }
            QFrame#choiceCard:disabled {
                background: rgba(241, 238, 232, 110);
                border: 1px solid rgba(224, 219, 210, 110);
                color: #9b9489;
            }
            QLineEdit {
                background: rgba(255, 255, 255, 140);
                border: 1px solid rgba(215, 209, 198, 140);
                border-radius: 6px;
                padding: 10px 12px;
                selection-background-color: #2f6f73;
            }
            QLineEdit:focus {
                border: 1px solid #2f6f73;
            }
            QPushButton {
                background: rgba(255, 255, 255, 140);
                border: 1px solid rgba(207, 199, 186, 140);
                border-radius: 6px;
                padding: 10px 16px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: rgba(244, 240, 232, 160);
            }
            QPushButton:disabled {
                color: #9b9489;
                background: rgba(238, 233, 223, 120);
            }
            QPushButton#primaryButton {
                background: #2f6f73;
                border-color: #2f6f73;
                color: #ffffff;
                padding-left: 24px;
                padding-right: 24px;
            }
            QPushButton#primaryButton:hover {
                background: #285f62;
            }
            QComboBox {
                background: rgba(255, 255, 255, 140);
                border: 1px solid rgba(207, 199, 186, 140);
                border-radius: 6px;
                padding: 8px 10px;
            }
            QComboBox::drop-down {
                border: none;
                width: 28px;
                subcontrol-origin: padding;
                subcontrol-position: top right;
            }
            QComboBox::down-arrow {
                image: none;
                width: 0;
                height: 0;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 5px solid #59544c;
                margin-right: 10px;
            }
            QProgressBar {
                background: rgba(236, 229, 217, 128);
                border: none;
                border-radius: 6px;
                height: 12px;
                text-align: center;
            }
            QProgressBar::chunk {
                background: #2f6f73;
                border-radius: 6px;
            }
            QRadioButton, QCheckBox {
                background: transparent;
                spacing: 8px;
            }
            QRadioButton::indicator {
                width: 17px;
                height: 17px;
                border: 1px solid #9d9588;
                background: rgba(255, 255, 255, 150);
            }
            QRadioButton::indicator {
                border-radius: 9px;
            }
            QRadioButton::indicator:checked {
                border: 1px solid #2f6f73;
                background: qradialgradient(cx:0.5, cy:0.5, radius:0.45, fx:0.5, fy:0.5, stop:0 #2f6f73, stop:0.52 #2f6f73, stop:0.58 #ffffff, stop:1 #ffffff);
            }
            QRadioButton::indicator:checked:hover {
                border-color: #285f62;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border: 1px solid #9d9588;
                border-radius: 3px;
                background: rgba(255, 255, 255, 150);
            }
            QCheckBox::indicator:checked {
                border: 1px solid #2f6f73;
                background: rgba(255, 255, 255, 150);
                image: url("__CHECK_ICON__");
            }
            QCheckBox::indicator:disabled {
                border: 1px solid #d4cec3;
                background: rgba(244, 240, 232, 115);
            }
            """.replace("__CHECK_ICON__", check_icon)
        )

    def t(self, key: str, **kwargs) -> str:
        text = I18N[self.lang].get(key, I18N["ja"].get(key, key))
        return text.format(**kwargs) if kwargs else text

    def preset_text(self, key: str) -> tuple[str, str]:
        prefix = "preset_balanced" if key == "balanced" else f"preset_{key}"
        if self.mode == "mp3":
            audio_prefix = "audio_preset_balanced" if key == "balanced" else f"audio_preset_{key}"
            return self.t(f"{prefix}_label"), self.t(f"{audio_prefix}_hint")
        return self.t(f"{prefix}_label"), self.t(f"{prefix}_hint")

    def language_changed(self, *_args) -> None:
        code = self.language_combo.currentData()
        if code in I18N:
            self.lang = code
            self.apply_language()

    def apply_language(self) -> None:
        self.language_label.setText(self.t("language"))
        self.subtitle_label.setText(self.t("subtitle"))
        self.input_edit.setPlaceholderText(self.t("input_placeholder"))
        self.output_edit.setPlaceholderText(self.t("output_placeholder"))
        self.choose_button.setText(self.t("choose"))
        self.save_button.setText(self.t("save_as"))
        self.keep_audio.setText(self.t("keep_audio"))
        self.fast_mode.setText(self.t("fast_mode"))
        self.fast_mode.setToolTip(self.t("fast_tooltip"))
        self.start_button.setText(self.t("start"))
        self.cancel_button.setText(self.t("cancel"))
        for key, label in self.section_labels.items():
            label.setText(self.t(key))
        if "quality" in self.section_labels and self.mode == "mp3":
            self.section_labels["quality"].setText(self.t("audio_quality"))
        self.mode_cards["compress"].set_texts(self.t("mode_compress_title"), self.t("mode_compress_hint"))
        self.mode_cards["mp3"].set_texts(self.t("mode_mp3_title"), self.t("mode_mp3_hint"))
        for key, card in self.quality_cards.items():
            title, hint = self.preset_text(key)
            card.set_texts(title, hint)
        if not self.process:
            self.status.setText(self.t("ready"))
        self.detail.setText(self.ffmpeg_status_text())
        self.update_estimate_text()

    def ffmpeg_status_text(self) -> str:
        ffmpeg = find_tool("ffmpeg")
        return f"FFmpeg: {ffmpeg}" if ffmpeg else self.t("ffmpeg_missing")

    def mode_changed(self, button: QRadioButton) -> None:
        self.mode = button.property("mode") or "compress"
        for key, card in self.mode_cards.items():
            card.set_selected(key == self.mode)
        if "quality" in self.section_labels:
            self.section_labels["quality"].setText(self.t("audio_quality") if self.mode == "mp3" else self.t("quality"))
        self.sync_quality_enabled()
        self.sync_acceleration_enabled()
        self.refresh_output()
        self.update_estimate_text()

    def quality_changed(self, button: QRadioButton) -> None:
        self.quality = button.property("quality") or "balanced"
        for key, card in self.quality_cards.items():
            card.set_selected(key == self.quality)
        self.update_estimate_text()

    def sync_quality_enabled(self) -> None:
        for key, card in self.quality_cards.items():
            card.setEnabled(True)
            card.set_selected(key == self.quality)
        self.update_estimate_text()

    def sync_acceleration_enabled(self) -> None:
        compress_mode = self.mode == "compress"
        self.keep_audio.setEnabled(compress_mode)
        self.fast_mode.setEnabled(compress_mode)

    def update_estimate_text(self) -> None:
        if not self.media_info:
            for key, card in self.quality_cards.items():
                _, hint = self.preset_text(key)
                card.set_subtitle(hint)
            self.estimate_label.setText(self.t("estimate_choose"))
            self.note.setText(self.t("note_audio") if self.mode == "mp3" else self.t("note_fast"))
            return

        original_size = self.media_info.get("size") or 0
        duration = self.media_info.get("duration") or 0
        for key, card in self.quality_cards.items():
            _, hint = self.preset_text(key)
            card.set_subtitle(hint)

        if self.mode == "mp3":
            audio_preset = AUDIO_PRESETS[self.quality]
            mp3_size = duration * audio_preset["estimate_bps"] / 8 if duration else 0
            estimate_text = self.t("estimate_value", size=format_size(mp3_size)) if mp3_size else self.t("estimate_unknown")
        else:
            preset = PRESETS[self.quality]
            ratio = preset["ratio"]
            if self.fast_mode.isChecked():
                ratio *= 1.12
            estimated_size = original_size * min(ratio, 0.98)
            if not self.keep_audio.isChecked() and duration:
                audio_kbps = int(str(preset["audio"]).replace("k", ""))
                estimated_size = max(estimated_size - (audio_kbps * 1000 * duration / 8), 0)
            estimate_text = self.t("estimate_value", size=format_size(estimated_size))
        self.estimate_label.setText(estimate_text)

        self.note.setText(self.t("note_with_original", size=format_size(original_size)))

    def pick_input(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(
            self,
            self.t("dialog_open_title"),
            "",
            self.t("dialog_video_filter"),
        )
        if filename:
            self.input_edit.setText(filename)
            self.refresh_output()
            self.start_estimate_probe(Path(filename))

    def pick_output(self) -> None:
        input_file = Path(self.input_edit.text()) if self.input_edit.text() else Path("output")
        ext = ".mp3" if self.mode == "mp3" else ".mp4"
        filename, _ = QFileDialog.getSaveFileName(
            self,
            self.t("dialog_save_title"),
            str(default_output_path(input_file, self.mode)),
            self.t("dialog_mp3_filter") if ext == ".mp3" else self.t("dialog_mp4_filter"),
        )
        if filename:
            self.output_edit.setText(str(ensure_output_suffix(Path(filename), self.mode)))

    def refresh_output(self) -> None:
        if self.input_edit.text():
            self.output_edit.setText(str(default_output_path(Path(self.input_edit.text()), self.mode)))

    def start_estimate_probe(self, input_file: Path) -> None:
        self.estimate_generation += 1
        generation = self.estimate_generation
        self.media_info = None
        self.update_estimate_text()
        for card in self.quality_cards.values():
            card.set_subtitle(self.t("estimating"))

        self.estimate_thread = QThread()
        self.estimate_threads.append(self.estimate_thread)
        self.estimate_worker = EstimateWorker(input_file, generation)
        self.estimate_worker.moveToThread(self.estimate_thread)
        self.estimate_thread.started.connect(self.estimate_worker.run)
        self.estimate_worker.finished.connect(self.estimate_ready)
        self.estimate_worker.finished.connect(self.estimate_thread.quit)
        self.estimate_worker.finished.connect(self.estimate_worker.deleteLater)
        self.estimate_thread.finished.connect(self.estimate_thread.deleteLater)
        self.estimate_thread.finished.connect(lambda: setattr(self, "estimate_thread", None))
        self.estimate_thread.finished.connect(lambda: setattr(self, "estimate_worker", None))
        self.estimate_thread.finished.connect(
            lambda thread=self.estimate_thread: self.estimate_threads.remove(thread)
            if thread in self.estimate_threads
            else None
        )
        self.estimate_thread.start()

    def estimate_ready(self, media_info: dict | None, generation: int) -> None:
        if generation != self.estimate_generation:
            return
        self.media_info = media_info
        self.update_estimate_text()

    def build_command(self, input_file: Path, output_file: Path) -> list[str]:
        ffmpeg = find_tool("ffmpeg")
        if not ffmpeg:
            raise RuntimeError(self.t("missing_ffmpeg_error"))
        base = [str(ffmpeg), "-y", "-hide_banner", "-i", str(input_file)]
        if self.mode == "mp3":
            return base + ["-vn"] + AUDIO_PRESETS[self.quality]["args"] + [str(output_file)]

        preset = PRESETS[self.quality]
        cmd = base + [
            "-c:v",
            "libx264",
            "-crf",
            preset["crf"],
            "-preset",
            FAST_PRESETS[self.quality] if self.fast_mode.isChecked() else preset["preset"],
        ]
        cmd += ["-movflags", "+faststart"]
        if self.keep_audio.isChecked():
            cmd += ["-c:a", "aac", "-b:a", preset["audio"]]
        else:
            cmd += ["-an"]
        return cmd + [str(output_file)]

    def start(self) -> None:
        if self.process:
            return
        try:
            input_file = Path(self.input_edit.text()).resolve()
            output_file_text = self.output_edit.text().strip()
            if not output_file_text:
                raise RuntimeError(self.t("missing_output"))
            output_file = ensure_output_suffix(Path(output_file_text), self.mode).resolve()
            if not input_file.exists():
                raise RuntimeError(self.t("missing_input"))
            if input_file == output_file:
                raise RuntimeError(self.t("same_file"))
            output_file.parent.mkdir(parents=True, exist_ok=True)
            command = self.build_command(input_file, output_file)
        except Exception as exc:
            QMessageBox.critical(self, self.t("cannot_start"), str(exc))
            return

        self.progress.setRange(0, 0)
        self.progress.setValue(0)
        self.status.setText(self.t("starting_ffmpeg"))
        self.output_edit.setText(str(output_file))
        self.cancel_requested = False
        self.set_running(True)
        self.start_process(command, None)
        self.start_duration_probe(input_file)

    def start_duration_probe(self, input_file: Path) -> None:
        self.duration_thread = QThread()
        self.duration_worker = DurationWorker(input_file)
        self.duration_worker.moveToThread(self.duration_thread)
        self.duration_thread.started.connect(self.duration_worker.run)
        self.duration_worker.finished.connect(self.duration_ready)
        self.duration_worker.finished.connect(self.duration_thread.quit)
        self.duration_worker.finished.connect(self.duration_worker.deleteLater)
        self.duration_thread.finished.connect(self.duration_thread.deleteLater)
        self.duration_thread.finished.connect(lambda: setattr(self, "duration_thread", None))
        self.duration_thread.finished.connect(lambda: setattr(self, "duration_worker", None))
        self.duration_thread.start()

    def start_process(self, command: list[str], duration: float | None) -> None:
        self.duration = duration
        self.started_at = time.time()
        self.last_output_line = ""
        self.process = QProcess(self)
        self.process.setProgram(command[0])
        self.process.setArguments(command[1:])
        env = QProcessEnvironment.systemEnvironment()
        env.insert("AV_LOG_FORCE_NOCOLOR", "1")
        self.process.setProcessEnvironment(env)
        self.process.setProcessChannelMode(QProcess.MergedChannels)
        self.process.readyReadStandardOutput.connect(self.read_output)
        self.process.finished.connect(self.process_finished)
        self.process.errorOccurred.connect(self.process_error)
        self.process.start()
        self.status.setText(self.t("processing"))

    def duration_ready(self, duration: float | None) -> None:
        if self.cancel_requested:
            return
        self.duration = duration
        if self.process and duration:
            self.progress.setRange(0, 100)
            self.progress.setValue(0)

    def read_output(self) -> None:
        if not self.process:
            return
        data = bytes(self.process.readAllStandardOutput()).decode("utf-8", errors="replace")
        time_pattern = re.compile(r"time=(\d+:\d+:\d+\.\d+)")
        for line in data.splitlines():
            self.last_output_line = line.strip()
            match = time_pattern.search(line)
            if match and self.duration and not self.cancel_requested:
                current = seconds_from_timecode(match.group(1))
                pct = max(0, min(99, int(current / self.duration * 100)))
                self.progress.setValue(pct)
                self.status.setText(self.t("processing_pct", pct=pct))

    def process_error(self, error: QProcess.ProcessError) -> None:
        if error == QProcess.FailedToStart:
            self.progress.setRange(0, 100)
            self.progress.setValue(0)
            self.status.setText(self.t("failed_ffmpeg_start"))
            self.process = None
            self.set_running(False)

    def process_finished(self, code: int, _status: QProcess.ExitStatus) -> None:
        elapsed = time.time() - self.started_at
        self.progress.setRange(0, 100)
        if self.cancel_requested:
            self.progress.setValue(0)
            self.status.setText(self.t("canceled"))
        elif code == 0:
            self.progress.setValue(100)
            self.status.setText(self.t("done", elapsed=elapsed))
        else:
            self.progress.setValue(0)
            reason = self.last_output_line or self.t("ffmpeg_exit", code=code)
            self.status.setText(self.t("failed", reason=reason))
        self.process = None
        self.cancel_requested = False
        self.detail.setText(self.ffmpeg_status_text())
        self.set_running(False)

    def set_running(self, running: bool) -> None:
        self.start_button.setEnabled(not running)
        self.cancel_button.setEnabled(running)

    def cancel(self) -> None:
        if self.process:
            self.cancel_requested = True
            self.status.setText(self.t("canceling"))
            self.cancel_button.setEnabled(False)
            self.process.terminate()
            QTimer.singleShot(1500, self.force_kill_if_running)

    def force_kill_if_running(self) -> None:
        if self.process and self.process.state() != QProcess.NotRunning:
            self.process.kill()

    def closeEvent(self, event) -> None:  # type: ignore[override]
        if self.process and self.process.state() != QProcess.NotRunning:
            self.process.terminate()
            self.process.waitForFinished(1000)
            if self.process.state() != QProcess.NotRunning:
                self.process.kill()
                self.process.waitForFinished(1000)
        for thread in [self.duration_thread, self.estimate_thread]:
            if thread and thread.isRunning():
                thread.quit()
                thread.wait(3000)
        for thread in list(self.estimate_threads):
            if thread.isRunning():
                thread.quit()
                thread.wait(3000)
        super().closeEvent(event)


def main() -> None:
    if "--self-test" in sys.argv:
        missing = [name for name in ("ffmpeg", "ffprobe") if not find_tool(name)]
        if missing:
            print(f"missing: {', '.join(missing)}")
            sys.exit(2)
        print("ok")
        sys.exit(0)

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setWindowIcon(QIcon(str(resource_path("assets/app-icon.ico"))))
    window = MainWindow()
    window.show()
    if "--smoke-test" in sys.argv:
        QTimer.singleShot(300, app.quit)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
