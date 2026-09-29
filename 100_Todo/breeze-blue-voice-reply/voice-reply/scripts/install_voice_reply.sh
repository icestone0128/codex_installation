#!/usr/bin/env bash
set -euo pipefail

CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
PYTHON_TOOLS_HOME="${PYTHON_TOOLS_HOME:-$CODEX_HOME/python-tools}"
RUNTIME_HOME="${VOICE_REPLY_HOME:-$CODEX_HOME/voice-reply}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_DIR="${VOICE_REPLY_SKILL_DIR:-$(dirname "$SCRIPT_DIR")}"
PYTHON_BIN="${PYTHON_BIN:-python3}"

# breeze-blue needs Python 3.10 or newer; macOS system python3 may be older.
python_ok() {
  "$1" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null
}

if ! python_ok "$PYTHON_BIN"; then
  found=""
  if command -v uv >/dev/null 2>&1; then
    found="$(uv python find '>=3.10' 2>/dev/null || true)"
  fi
  if [ -z "$found" ]; then
    for candidate in python3.14 python3.13 python3.12 python3.11 python3.10; do
      if command -v "$candidate" >/dev/null 2>&1 && python_ok "$candidate"; then
        found="$(command -v "$candidate")"
        break
      fi
    done
  fi
  if [ -z "$found" ]; then
    echo "voice-reply needs Python 3.10 or newer (breeze-blue). Install one with 'uv python install' or Homebrew, or set PYTHON_BIN." >&2
    exit 1
  fi
  PYTHON_BIN="$found"
fi

mkdir -p "$RUNTIME_HOME" "$PYTHON_TOOLS_HOME/bin"

if [ -x "$RUNTIME_HOME/.venv/bin/python" ] && ! python_ok "$RUNTIME_HOME/.venv/bin/python"; then
  backup="$RUNTIME_HOME/.venv.pre-py310.$(date +%Y%m%d-%H%M%S)"
  mv "$RUNTIME_HOME/.venv" "$backup"
  echo "moved old Python < 3.10 venv to $backup"
fi

if [ ! -x "$RUNTIME_HOME/.venv/bin/python" ]; then
  "$PYTHON_BIN" -m venv "$RUNTIME_HOME/.venv"
fi

"$RUNTIME_HOME/.venv/bin/python" -m pip install --upgrade pip
"$RUNTIME_HOME/.venv/bin/python" -m pip install --upgrade edge-tts elevenlabs breeze-blue

cat > "$PYTHON_TOOLS_HOME/bin/voice-reply" <<EOF
#!/usr/bin/env bash
set -euo pipefail
CODEX_HOME="\${CODEX_HOME:-$CODEX_HOME}"
VOICE_REPLY_HOME="\${VOICE_REPLY_HOME:-$RUNTIME_HOME}"
VOICE_REPLY_SKILL_DIR="\${VOICE_REPLY_SKILL_DIR:-$SKILL_DIR}"
exec "\$VOICE_REPLY_HOME/.venv/bin/python" "\$VOICE_REPLY_SKILL_DIR/scripts/voice_reply.py" "\$@"
EOF
chmod +x "$PYTHON_TOOLS_HOME/bin/voice-reply"

cat > "$PYTHON_TOOLS_HOME/bin/edge-tts" <<EOF
#!/usr/bin/env bash
set -euo pipefail
VOICE_REPLY_HOME="\${VOICE_REPLY_HOME:-$RUNTIME_HOME}"
exec "\$VOICE_REPLY_HOME/.venv/bin/edge-tts" "\$@"
EOF
chmod +x "$PYTHON_TOOLS_HOME/bin/edge-tts"

"$RUNTIME_HOME/.venv/bin/python" - <<'PY'
import importlib.metadata as md
print("edge-tts", md.version("edge-tts"))
print("elevenlabs", md.version("elevenlabs"))
print("breeze-blue", md.version("breeze-blue"))
PY

echo "voice-reply installed"
echo "wrapper: {{CODEX_HOME}}/python-tools/bin/voice-reply"
echo "edge-tts wrapper: {{CODEX_HOME}}/python-tools/bin/edge-tts"
