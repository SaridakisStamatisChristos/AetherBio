#!/usr/bin/env sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
PYTHON=${PYTHON:-python3}
"$PYTHON" -c 'import sys; assert sys.version_info[:2] in ((3,11),(3,12)), "Python 3.11/3.12 required"'
if [ ! -e "$ROOT/.venv" ]; then "$PYTHON" -m venv "$ROOT/.venv"; fi
V="$ROOT/.venv/bin/python"
"$V" -c 'import sys; assert sys.version_info[:2] in ((3,11),(3,12)), "Incompatible existing venv; recover explicitly"'
if [ "${WHEELHOUSE:-}" ]; then
  LOCK=${LOCKFILE:?Set LOCKFILE to the reviewed native requirements lock}
  "$V" -m pip install --no-index --find-links "$WHEELHOUSE" --require-hashes -r "$LOCK"
  "$V" -m pip install --no-index --find-links "$WHEELHOUSE" --no-deps aetherbio
else
  "$V" -m pip install -c "$ROOT/requirements/runtime.in" "$ROOT"
fi
"$V" -m pip check
"$ROOT/.venv/bin/aetherbio" doctor --json
