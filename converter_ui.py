import os
import shutil
import subprocess
import sys

from PySide6.QtCore import QProcess, Qt, Slot
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QVBoxLayout,
    QWidget,
)


def get_downloads_dir() -> str:
    return os.path.join(os.path.expanduser("~"), "Downloads")


def make_unique_output_path(input_path: str, downloads_dir: str) -> str:
    base = os.path.splitext(os.path.basename(input_path))[0]
    ext = ".mp4"

    candidate = os.path.join(downloads_dir, base + ext)
    if not os.path.exists(candidate):
        return candidate

    i = 1
    while True:
        candidate = os.path.join(downloads_dir, f"{base}_{i}{ext}")
        if not os.path.exists(candidate):
            return candidate
        i += 1


def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None


def get_video_duration_seconds(input_path: str) -> float | None:
    ffprobe = shutil.which("ffprobe")
    if ffprobe is None:
        return None
    cmd = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        input_path,
    ]
    try:
        out = subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT).strip()
        value = float(out)
        if value > 0:
            return value
    except Exception:
        return None
class ConverterWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("AVI -> MP4 Converter")
        self.setMinimumSize(760, 360)

        self.ffmpeg_process: QProcess | None = None
        self.current_duration = 0.0
        self.current_output_path = ""
        self.stderr_buffer = ""

        self._build_ui()
        self._apply_styles()

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)

        title = QLabel("AVI -> MP4 Converter")
        title.setObjectName("title")
        root.addWidget(title)

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(10)
        root.addLayout(grid)

        in_label = QLabel("Input AVI")
        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText("Select .avi file...")
        self.input_edit.setReadOnly(True)
        self.input_btn = QPushButton("Browse")
        self.input_btn.clicked.connect(self.select_input_file)

        grid.addWidget(in_label, 0, 0)
        grid.addWidget(self.input_edit, 1, 0)
        grid.addWidget(self.input_btn, 1, 1)

        out_label = QLabel("Output MP4")
        self.output_edit = QLineEdit()
        self.output_edit.setPlaceholderText("Select destination .mp4...")
        self.output_edit.setReadOnly(True)
        self.output_btn = QPushButton("Save As")
        self.output_btn.clicked.connect(self.select_output_file)

        grid.addWidget(out_label, 2, 0)
        grid.addWidget(self.output_edit, 3, 0)
        grid.addWidget(self.output_btn, 3, 1)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        root.addWidget(self.progress_bar)

        row = QHBoxLayout()
        row.setSpacing(10)
        root.addLayout(row)

        self.progress_label = QLabel("0%")
        self.progress_label.setObjectName("progressText")
        self.status_label = QLabel("Готово к конвертации")
        self.status_label.setObjectName("statusText")
        self.status_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        row.addWidget(self.progress_label)
        row.addStretch(1)
        row.addWidget(self.status_label)

        buttons = QHBoxLayout()
        buttons.setSpacing(10)
        root.addLayout(buttons)

        buttons.addStretch(1)
        self.convert_btn = QPushButton("Convert")
        self.convert_btn.clicked.connect(self.start_convert)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.cancel_convert)
        self.cancel_btn.setEnabled(False)

        buttons.addWidget(self.convert_btn)
        buttons.addWidget(self.cancel_btn)

    def _apply_styles(self) -> None:
        self.setStyleSheet(
            """
            QWidget {
                background: #0f1115;
                color: #e8eaf0;
                font-size: 14px;
            }
            QLabel#title {
                font-size: 24px;
                font-weight: 700;
                padding-bottom: 4px;
            }
            QLineEdit {
                background: #151924;
                border: 1px solid #2b3242;
                border-radius: 10px;
                padding: 10px 12px;
            }
            QLineEdit:focus {
                border: 1px solid #4b8dff;
            }
            QPushButton {
                background: #1b2230;
                border: 1px solid #313b52;
                border-radius: 10px;
                padding: 9px 14px;
                min-width: 90px;
            }
            QPushButton:hover {
                background: #243049;
            }
            QPushButton:disabled {
                background: #121722;
                color: #7f879b;
                border-color: #232a39;
            }
            QProgressBar {
                background: #151924;
                border: 1px solid #2b3242;
                border-radius: 10px;
                height: 16px;
            }
            QProgressBar::chunk {
                border-radius: 8px;
                background: #4b8dff;
            }
            QLabel#progressText {
                color: #8fb5ff;
                font-weight: 600;
            }
            QLabel#statusText {
                color: #a4acbf;
            }
            """
        )

    @Slot()
    def select_input_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите AVI файл",
            os.path.expanduser("~"),
            "AVI files (*.avi);;All files (*)",
        )
        if not path:
            return
        self.input_edit.setText(path)
        if not self.output_edit.text().strip():
            self.output_edit.setText(make_unique_output_path(path, get_downloads_dir()))
        self.status_label.setText("Файл выбран")

    @Slot()
    def select_output_file(self) -> None:
        suggested = self.output_edit.text().strip()
        if not suggested and self.input_edit.text().strip():
            suggested = make_unique_output_path(self.input_edit.text().strip(), get_downloads_dir())
        if not suggested:
            suggested = os.path.join(get_downloads_dir(), "converted.mp4")

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить MP4 как",
            suggested,
            "MP4 files (*.mp4)",
        )
        if not path:
            return
        if not path.lower().endswith(".mp4"):
            path += ".mp4"
        self.output_edit.setText(path)
        self.status_label.setText("Путь сохранения выбран")

    @Slot()
    def start_convert(self) -> None:
        input_path = self.input_edit.text().strip()
        output_path = self.output_edit.text().strip()

        if not ffmpeg_available():
            self._show_error("ffmpeg не найден в PATH. Установите: brew install ffmpeg")
            return
        if not input_path:
            self._show_error("Сначала выберите входной AVI файл.")
            return
        if not input_path.lower().endswith(".avi"):
            self._show_error("Входной файл должен быть формата .avi")
            return
        if not os.path.exists(input_path):
            self._show_error("Входной файл не существует.")
            return
        if not output_path:
            self._show_error("Выберите путь сохранения выходного MP4.")
            return
        if not output_path.lower().endswith(".mp4"):
            output_path += ".mp4"
            self.output_edit.setText(output_path)

        out_dir = os.path.dirname(output_path) or "."
        if not os.path.isdir(out_dir):
            self._show_error("Папка назначения не существует.")
            return

        self.current_duration = get_video_duration_seconds(input_path) or 0.0
        self.current_output_path = output_path
        self.stderr_buffer = ""
        self.progress_bar.setValue(0)
        self.progress_label.setText("0%")
        self.status_label.setText("Конвертация...")
        self._set_busy(True)

        ffmpeg = shutil.which("ffmpeg")
        assert ffmpeg is not None

        args = [
            "-y",
            "-i",
            input_path,
            "-c:v",
            "libx264",
            "-crf",
            "23",
            "-preset",
            "medium",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-progress",
            "pipe:1",
            "-nostats",
            output_path,
        ]

        self.ffmpeg_process = QProcess(self)
        self.ffmpeg_process.setProgram(ffmpeg)
        self.ffmpeg_process.setArguments(args)
        self.ffmpeg_process.readyReadStandardOutput.connect(self._handle_progress_output)
        self.ffmpeg_process.readyReadStandardError.connect(self._handle_stderr)
        self.ffmpeg_process.finished.connect(self._on_process_finished)
        self.ffmpeg_process.start()

    @Slot()
    def cancel_convert(self) -> None:
        if self.ffmpeg_process and self.ffmpeg_process.state() != QProcess.NotRunning:
            self.status_label.setText("Отмена...")
            self.ffmpeg_process.kill()

    @Slot()
    def _handle_progress_output(self) -> None:
        if not self.ffmpeg_process:
            return
        data = bytes(self.ffmpeg_process.readAllStandardOutput()).decode(errors="ignore")
        for line in data.splitlines():
            if "=" not in line:
                continue
            key, value = line.strip().split("=", 1)
            if key == "out_time_ms" and self.current_duration > 0:
                try:
                    out_us = int(value)
                    percent = min(99, int((out_us / 1_000_000.0) / self.current_duration * 100))
                    self.progress_bar.setValue(percent)
                    self.progress_label.setText(f"{percent}%")
                    self.status_label.setText("Конвертация...")
                except ValueError:
                    pass
            elif key == "progress" and value == "end":
                self.progress_bar.setValue(100)
                self.progress_label.setText("100%")

    @Slot()
    def _handle_stderr(self) -> None:
        if not self.ffmpeg_process:
            return
        chunk = bytes(self.ffmpeg_process.readAllStandardError()).decode(errors="ignore")
        if chunk:
            self.stderr_buffer += chunk
            self.stderr_buffer = self.stderr_buffer[-5000:]

    @Slot(int, QProcess.ExitStatus)
    def _on_process_finished(self, exit_code: int, _status: QProcess.ExitStatus) -> None:
        self._set_busy(False)
        if exit_code == 0:
            self.progress_bar.setValue(100)
            self.progress_label.setText("100%")
            self.status_label.setText("Готово")
            QMessageBox.information(self, "Успех", f"Файл сохранен:\n{self.current_output_path}")
        else:
            text = self.stderr_buffer.strip() or "Неизвестная ошибка ffmpeg."
            self.status_label.setText("Ошибка")
            QMessageBox.critical(self, "Ошибка конвертации", text)
        self.ffmpeg_process = None

    def _set_busy(self, busy: bool) -> None:
        self.input_btn.setEnabled(not busy)
        self.output_btn.setEnabled(not busy)
        self.convert_btn.setEnabled(not busy)
        self.cancel_btn.setEnabled(busy)

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, "Проверьте ввод", message)


def main() -> None:
    app = QApplication(sys.argv)
    window = ConverterWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

