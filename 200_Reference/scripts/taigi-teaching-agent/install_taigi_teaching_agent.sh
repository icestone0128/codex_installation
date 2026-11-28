#!/usr/bin/env bash
set -euo pipefail

CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
PYTHON_TOOLS_HOME="${PYTHON_TOOLS_HOME:-$CODEX_HOME/python-tools}"
TAIGI_HOME="${TAIGI_HOME:-$PYTHON_TOOLS_HOME/taigi-teaching-agent}"
BIN_DIR="${BIN_DIR:-$PYTHON_TOOLS_HOME/bin}"
SOURCE_REPO="${SOURCE_REPO:-https://github.com/mathruffian-dot/taigi-teaching-agent.git}"
PYTHON_VERSION="${PYTHON_VERSION:-3.12}"

if ! command -v git >/dev/null 2>&1; then
  echo "git is required." >&2
  exit 1
fi

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required. Install uv first, then rerun this script." >&2
  exit 1
fi

mkdir -p "$PYTHON_TOOLS_HOME" "$BIN_DIR"

if [ -d "$TAIGI_HOME/.git" ]; then
  echo "Using existing repo: $TAIGI_HOME"
elif [ -e "$TAIGI_HOME" ]; then
  echo "Target exists but is not a git repo: $TAIGI_HOME" >&2
  echo "Move it aside or set TAIGI_HOME to another path." >&2
  exit 1
else
  git clone "$SOURCE_REPO" "$TAIGI_HOME"
fi

# Always move to the latest upstream default branch; keep local edits untouched.
if [ -n "$(git -C "$TAIGI_HOME" status --porcelain --untracked-files=no)" ]; then
  echo "Tracked files have local changes; skipping upstream update: $TAIGI_HOME" >&2
else
  git -C "$TAIGI_HOME" fetch origin
  git -C "$TAIGI_HOME" remote set-head origin --auto >/dev/null
  git -C "$TAIGI_HOME" -c advice.detachedHead=false checkout --detach origin/HEAD
  echo "Source at latest upstream commit: $(git -C "$TAIGI_HOME" rev-parse --short HEAD)"
fi

cd "$TAIGI_HOME"

uv venv --python "$PYTHON_VERSION" --allow-existing .venv
uv pip install --upgrade -r requirements.txt --python "$TAIGI_HOME/.venv/bin/python"

if [ ! -f "$TAIGI_HOME/config.json" ]; then
  cp "$TAIGI_HOME/config.example.json" "$TAIGI_HOME/config.json"
fi

cat > "$TAIGI_HOME/setup_macos.sh" <<'TAIGI_SETUP_MACOS'
#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_VERSION="${PYTHON_VERSION:-3.12}"

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required. Install it first, then rerun this script." >&2
  exit 1
fi

cd "$ROOT"
uv venv --python "$PYTHON_VERSION" --allow-existing .venv
uv pip install --upgrade -r requirements.txt --python "$ROOT/.venv/bin/python"

if [ ! -f "$ROOT/config.json" ]; then
  cp "$ROOT/config.example.json" "$ROOT/config.json"
fi

echo "Taigi Teaching Agent is ready."
echo "Run: $ROOT/.venv/bin/python -m taigi doctor"
TAIGI_SETUP_MACOS
chmod +x "$TAIGI_HOME/setup_macos.sh"

# The wrapper runs from the caller's folder (no cd into the tool), turns path
# arguments into absolute paths, and refuses generate/abtest without --output,
# so results land in the project instead of the tool folder.
cat > "$BIN_DIR/taigi-teaching-agent.tmp" <<'TAIGI_WRAPPER'
#!/usr/bin/env bash
set -euo pipefail

ROOT="${TAIGI_TEACHING_AGENT_ROOT:-__TAIGI_HOME__}"
PYTHON="$ROOT/.venv/bin/python"

if [ ! -x "$PYTHON" ]; then
  echo "Taigi Teaching Agent venv is missing. Run: $ROOT/setup_macos.sh" >&2
  exit 1
fi

abs() { case "$1" in /*) printf '%s' "$1" ;; *) printf '%s/%s' "$PWD" "$1" ;; esac; }
args=(); want_path=0; has_output=0
for a in "$@"; do
  if [ "$want_path" = 1 ]; then args+=("$(abs "$a")"); want_path=0; continue; fi
  case "$a" in
    -o|--output) has_output=1; args+=("$a"); want_path=1 ;;
    --case|--lesson|--config) args+=("$a"); want_path=1 ;;
    --output=*) has_output=1; args+=("--output=$(abs "${a#*=}")") ;;
    --case=*|--lesson=*|--config=*) args+=("${a%%=*}=$(abs "${a#*=}")") ;;
    *) args+=("$a") ;;
  esac
done
case "${1:-}" in
  generate|abtest)
    [ "$has_output" = 1 ] || { echo "$1 needs --output <project>/100_Todo/drafts/<name> (the default writes into the tool folder)." >&2; exit 2; } ;;
esac
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
exec "$PYTHON" -m taigi ${args[@]+"${args[@]}"}
TAIGI_WRAPPER
sed "s|__TAIGI_HOME__|$TAIGI_HOME|" "$BIN_DIR/taigi-teaching-agent.tmp" > "$BIN_DIR/taigi-teaching-agent"
rm -f "$BIN_DIR/taigi-teaching-agent.tmp"
chmod +x "$BIN_DIR/taigi-teaching-agent"

"$BIN_DIR/taigi-teaching-agent" doctor
"$BIN_DIR/taigi-teaching-agent" piau "今仔日天氣真好" >/dev/null
"$BIN_DIR/taigi-teaching-agent" tts "食飯" -o /tmp/taigi_dummy.wav --provider dummy >/dev/null

echo "Taigi Teaching Agent installed."
echo "Command: $BIN_DIR/taigi-teaching-agent --help"
