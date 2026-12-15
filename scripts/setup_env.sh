#!/usr/bin/env bash
# Create .venv and install requirements. Prints the python path to use.
set -euo pipefail
cd "$(dirname "$0")/.."
PYBIN="$(command -v python3 || command -v python)"
[ -d .venv ] || "$PYBIN" -m venv .venv
if [ -x .venv/bin/python ]; then PY=.venv/bin/python; else PY=.venv/Scripts/python.exe; fi
"$PY" -m pip install --upgrade pip -q
"$PY" -m pip install -r requirements.txt -q
echo "ENV_READY PY=$PY"
