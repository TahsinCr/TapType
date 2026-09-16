#!/usr/bin/env bash
# typing monkey — one-liner runner (venv auto-setup)
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$DIR/venv"
PY="$VENV/bin/python"

if [ ! -x "$PY" ]; then
  echo "→ venv yok, kuruluyor..."
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install --upgrade pip >/dev/null
  "$VENV/bin/pip" install -r "$DIR/requirements.txt" >/dev/null
  "$VENV/bin/pip" install -e "$DIR" >/dev/null
  echo "✓ venv hazır"
fi

exec "$VENV/bin/typing-monkey" "$@"
