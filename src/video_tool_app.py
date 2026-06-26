import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from PySide6.QtCore import QObject, QProcess, QTimer, Qt, QThread, Signal
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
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
    "high": {"label": "高质量", "crf": "20", "preset": "slow", "audio": "160k", "hint": "更接近原画，文件较大"},
    "balanced": {"label": "推荐", "crf": "23", "preset": "medium", "audio": "128k", "hint": "日常压缩的默认选择"},
    "small": {"label": "小体积", "crf": "28", "preset": "fast", "audio": "96k", "hint": "优先缩小体积"},
}


def app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def bundled_root() -> Path:
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return app_root()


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


class DurationWorker(QObject):
    finished = Signal(object)

    def __init__(self, input_file: Path) -> None:
        super().__init__()
        self.input_file = input_file

    def run(self) -> None:
        self.finished.emit(probe_duration(self.input_file))


class ChoiceCard(QFrame):
    def __init__(self, title: str, subtitle: str, radio: QRadioButton) -> None:
        super().__init__()
        self.setObjectName("choiceCard")
        self.radio = radio
        self.setProperty("selected", radio.isChecked())
        self.setCursor(Qt.PointingHandCursor)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(12)
        layout.addWidget(radio)

        text = QVBoxLayout()
        text.setSpacing(2)
        title_label = QLabel(title)
        title_label.setObjectName("choiceTitle")
        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("muted")
        text.addWidget(title_label)
        text.addWidget(subtitle_label)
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


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Video2MP3")
        self.resize(920, 620)
        self.setMinimumSize(820, 560)

        self.process: QProcess | None = None
        self.duration: float | None = None
        self.started_at = 0.0
        self.duration_thread: QThread | None = None
        self.duration_worker: DurationWorker | None = None
        self.last_output_line = ""

        self.mode = "compress"
        self.quality = "balanced"
        self.mode_cards: dict[str, ChoiceCard] = {}
        self.quality_cards: dict[str, ChoiceCard] = {}

        self.input_edit = QLineEdit()
        self.output_edit = QLineEdit()
        self.keep_audio = QCheckBox("压缩视频时保留音频")
        self.keep_audio.setChecked(True)
        self.progress = QProgressBar()
        self.status = QLabel("选择视频文件后开始处理")
        self.detail = QLabel(self.ffmpeg_status_text())
        self.start_button = QPushButton("开始处理")
        self.cancel_button = QPushButton("取消")

        self.build_ui()
        self.apply_styles()

    def build_ui(self) -> None:
        root = QWidget()
        outer = QVBoxLayout(root)
        outer.setContentsMargins(28, 24, 28, 24)
        outer.setSpacing(18)
        self.setCentralWidget(root)

        title = QLabel("Video2MP3")
        title.setObjectName("title")
        subtitle = QLabel("本地视频压缩与 MP3 转换，绿色版和单文件版共用同一套界面。")
        subtitle.setObjectName("subtitle")
        outer.addWidget(title)
        outer.addWidget(subtitle)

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

    def build_file_section(self, layout: QVBoxLayout) -> None:
        layout.addWidget(self.section_label("输入文件"))
        row = QHBoxLayout()
        row.setSpacing(8)
        self.input_edit.setPlaceholderText("选择 mp4、mov、mkv、avi 等视频文件")
        row.addWidget(self.input_edit, 1)
        button = QPushButton("选择")
        button.clicked.connect(self.pick_input)
        row.addWidget(button)
        layout.addLayout(row)

    def build_mode_section(self, layout: QVBoxLayout) -> None:
        layout.addWidget(self.section_label("输出模式"))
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
            "compress": ChoiceCard("压缩视频 MP4", "H.264 编码，兼容性优先", compress),
            "mp3": ChoiceCard("提取为 MP3", "只保留音频，适合课程、访谈、素材", mp3),
        }
        layout.addWidget(self.mode_cards["compress"])
        layout.addWidget(self.mode_cards["mp3"])

    def build_output_section(self, layout: QVBoxLayout) -> None:
        layout.addWidget(self.section_label("输出位置"))
        row = QHBoxLayout()
        row.setSpacing(8)
        self.output_edit.setPlaceholderText("默认输出到原视频同目录")
        row.addWidget(self.output_edit, 1)
        button = QPushButton("保存为")
        button.clicked.connect(self.pick_output)
        row.addWidget(button)
        layout.addLayout(row)

    def build_progress_section(self, layout: QVBoxLayout) -> None:
        layout.addWidget(self.section_label("处理状态"))
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        layout.addWidget(self.progress)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)

    def build_quality_section(self, layout: QVBoxLayout) -> None:
        layout.addWidget(self.section_label("质量档位"))
        group = QButtonGroup(self)
        for key, preset in PRESETS.items():
            radio = QRadioButton()
            radio.setProperty("quality", key)
            radio.setChecked(key == "balanced")
            group.addButton(radio)
            card = ChoiceCard(preset["label"], preset["hint"], radio)
            self.quality_cards[key] = card
            layout.addWidget(card)
        group.buttonClicked.connect(self.quality_changed)

    def build_option_section(self, layout: QVBoxLayout) -> None:
        layout.addWidget(self.section_label("选项"))
        layout.addWidget(self.keep_audio)
        note = QLabel("视频压缩使用 H.264 + CRF；MP3 使用高质量 VBR。原视频已经很小时，继续压缩可能不会明显变小。")
        note.setObjectName("note")
        note.setWordWrap(True)
        layout.addWidget(note)

    def apply_styles(self) -> None:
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
                background: #ffffff;
                border: 1px solid #e2ddd3;
                border-radius: 8px;
            }
            QFrame#choiceCard {
                background: #fbfaf7;
                border: 1px solid #e8e2d9;
                border-radius: 8px;
            }
            QFrame#choiceCard[selected="true"] {
                background: #eef7f5;
                border: 1px solid #2f6f73;
            }
            QFrame#choiceCard:disabled {
                background: #f1eee8;
                border: 1px solid #e0dbd2;
                color: #9b9489;
            }
            QLineEdit {
                background: #ffffff;
                border: 1px solid #d7d1c6;
                border-radius: 6px;
                padding: 10px 12px;
                selection-background-color: #2f6f73;
            }
            QLineEdit:focus {
                border: 1px solid #2f6f73;
            }
            QPushButton {
                background: #ffffff;
                border: 1px solid #cfc7ba;
                border-radius: 6px;
                padding: 10px 16px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #f4f0e8;
            }
            QPushButton:disabled {
                color: #9b9489;
                background: #eee9df;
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
            QProgressBar {
                background: #ece5d9;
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
                background: #ffffff;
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
            """
        )

    def ffmpeg_status_text(self) -> str:
        ffmpeg = find_tool("ffmpeg")
        return f"FFmpeg: {ffmpeg}" if ffmpeg else "FFmpeg: 未找到，请放入 bin 目录"

    def mode_changed(self, button: QRadioButton) -> None:
        self.mode = button.property("mode") or "compress"
        for key, card in self.mode_cards.items():
            card.set_selected(key == self.mode)
        self.sync_quality_enabled()
        self.refresh_output()

    def quality_changed(self, button: QRadioButton) -> None:
        if self.mode == "mp3":
            return
        self.quality = button.property("quality") or "balanced"
        for key, card in self.quality_cards.items():
            card.set_selected(key == self.quality)

    def sync_quality_enabled(self) -> None:
        enabled = self.mode == "compress"
        for key, card in self.quality_cards.items():
            card.setEnabled(enabled)
            card.set_selected(enabled and key == self.quality)

    def pick_input(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "选择视频文件",
            "",
            "视频文件 (*.mp4 *.mov *.mkv *.avi *.wmv *.flv *.webm *.m4v);;所有文件 (*.*)",
        )
        if filename:
            self.input_edit.setText(filename)
            self.refresh_output()

    def pick_output(self) -> None:
        input_file = Path(self.input_edit.text()) if self.input_edit.text() else Path("output")
        ext = ".mp3" if self.mode == "mp3" else ".mp4"
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "选择输出文件",
            str(default_output_path(input_file, self.mode)),
            "MP3 音频 (*.mp3)" if ext == ".mp3" else "MP4 视频 (*.mp4)",
        )
        if filename:
            self.output_edit.setText(filename)

    def refresh_output(self) -> None:
        if self.input_edit.text():
            self.output_edit.setText(str(default_output_path(Path(self.input_edit.text()), self.mode)))

    def build_command(self, input_file: Path, output_file: Path) -> list[str]:
        ffmpeg = find_tool("ffmpeg")
        if not ffmpeg:
            raise RuntimeError("没有找到 ffmpeg.exe")
        base = [str(ffmpeg), "-y", "-hide_banner", "-i", str(input_file)]
        if self.mode == "mp3":
            return base + ["-vn", "-codec:a", "libmp3lame", "-q:a", "2", str(output_file)]

        preset = PRESETS[self.quality]
        cmd = base + [
            "-c:v",
            "libx264",
            "-crf",
            preset["crf"],
            "-preset",
            preset["preset"],
            "-movflags",
            "+faststart",
        ]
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
            output_file = Path(self.output_edit.text()).resolve()
            if not input_file.exists():
                raise RuntimeError("请选择有效的输入文件")
            if input_file == output_file:
                raise RuntimeError("输出文件不能覆盖输入文件")
            output_file.parent.mkdir(parents=True, exist_ok=True)
            command = self.build_command(input_file, output_file)
        except Exception as exc:
            QMessageBox.critical(self, "无法开始", str(exc))
            return

        self.progress.setRange(0, 0)
        self.progress.setValue(0)
        self.status.setText("正在启动 FFmpeg...")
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
        self.process.setProcessChannelMode(QProcess.MergedChannels)
        self.process.readyReadStandardOutput.connect(self.read_output)
        self.process.finished.connect(self.process_finished)
        self.process.start()
        self.status.setText("处理中...")

    def duration_ready(self, duration: float | None) -> None:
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
            if match and self.duration:
                current = seconds_from_timecode(match.group(1))
                pct = max(0, min(99, int(current / self.duration * 100)))
                self.progress.setValue(pct)
                self.status.setText(f"处理中... {pct}%")

    def process_finished(self, code: int, _status: QProcess.ExitStatus) -> None:
        elapsed = time.time() - self.started_at
        if code == 0:
            self.progress.setRange(0, 100)
            self.progress.setValue(100)
            self.status.setText(f"完成，用时 {elapsed:.1f} 秒")
        else:
            self.status.setText(f"失败：{self.last_output_line or f'FFmpeg 退出码 {code}'}")
        self.process = None
        self.detail.setText(self.ffmpeg_status_text())
        self.set_running(False)

    def set_running(self, running: bool) -> None:
        self.start_button.setEnabled(not running)
        self.cancel_button.setEnabled(running)

    def cancel(self) -> None:
        if self.process:
            self.status.setText("正在取消...")
            self.process.terminate()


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
    window = MainWindow()
    window.show()
    if "--smoke-test" in sys.argv:
        QTimer.singleShot(300, app.quit)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
