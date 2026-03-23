#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi

source ".venv/bin/activate"

python - <<'PY'
import importlib.util
import subprocess
import sys

if importlib.util.find_spec("PySide6") is None:
    print("Устанавливаю PySide6 в .venv...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "PySide6"])
PY

python "./converter_ui.py"

