#!/usr/bin/env bash
# taptype — one-liner runner (venv auto-setup)
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$DIR/venv"
PY="$VENV/bin/python"

if [ ! -x "$PY" ] || ! "$PY" -c "import taptype" >/dev/null 2>&1; then
  echo "→ venv yok veya eksik, kuruluyor..."
  rm -rf "$VENV"
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install --upgrade pip >/dev/null
  "$VENV/bin/pip" install -r "$DIR/requirements.txt" >/dev/null
  "$VENV/bin/pip" install -e "$DIR" >/dev/null
  echo "✓ venv hazır"
fi

exec "$VENV/bin/taptype" "$@"
