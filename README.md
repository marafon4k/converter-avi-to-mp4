# AVI -> MP4 Converter (macOS)

Desktop app with a single modern window (PySide6/Qt) that converts selected `.avi` files to `.mp4` with live progress, percent indicator, and cancel support.

---

## English

## Prerequisites

1. Install `ffmpeg`
   - If you have Homebrew:
     - `brew install ffmpeg`
   - Verify:
     - `ffmpeg -version`

2. Python 3 (usually available as `python3` on macOS)

## Run

From the project folder run:

1. `bash run_converter.sh`

`run_converter.sh` creates `.venv` automatically (first run), installs `PySide6`, and starts the app.

## Usage

1. Click `Browse` and choose an input `.avi` file
2. Click `Save As` and select output path/name for `.mp4`
3. Click `Convert`
4. Watch live progress bar and `%` in the same window
5. Use `Cancel` anytime to stop conversion

---

## Русский

### Требования

1. Установите `ffmpeg`
   - Если у вас Homebrew:
     - `brew install ffmpeg`
   - Проверка:
     - `ffmpeg -version`

2. Python 3 (обычно доступен как `python3` на macOS)

### Запуск

В папке проекта выполните:

1. `bash run_converter.sh`

`run_converter.sh` автоматически создаст `.venv` (при первом запуске), установит `PySide6` и запустит приложение.

### Использование

1. Нажмите `Browse` и выберите входной `.avi`
2. Нажмите `Save As` и выберите путь/имя выходного `.mp4`
3. Нажмите `Convert`
4. Следите за прогрессом и `%` в том же окне
5. Нажмите `Cancel`, чтобы отменить конвертацию

