#!/usr/bin/env sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
PYTHON=${PYTHON:-python3}
"$PYTHON" -m venv "$ROOT/.venv"
if [ "${WHEELHOUSE:-}" ]; then
  "$ROOT/.venv/bin/python" -m pip install --no-index --find-links "$WHEELHOUSE" aetherbio
else
  "$ROOT/.venv/bin/python" -m pip install "$ROOT"
fi
"$ROOT/.venv/bin/aetherbio" doctor --json
