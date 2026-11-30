#!/usr/bin/env bash
# Sets up CLI-Hub for the shared cli-anything skill.
# It never installs, replaces or moves the skill itself: the skill comes from the
# embedded content at the end of LazyPack Item 12 and is kept current by
# upstream-refresh, because the shared copy carries local edits that an upstream
# re-vendor would erase. Nothing from the upstream checkout is executed.

set -euo pipefail

CLI_ANYTHING_REPO="${CLI_ANYTHING_REPO:-https://github.com/HKUDS/CLI-Anything.git}"
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
PYTHON_TOOLS_ROOT="${PYTHON_TOOLS_ROOT:-$CODEX_HOME/python-tools}"
SOURCE_DIR="${SOURCE_DIR:-$PYTHON_TOOLS_ROOT/CLI-Anything}"
HUB_ROOT="${HUB_ROOT:-$PYTHON_TOOLS_ROOT/cli-anything-hub}"
BIN_DIR="${BIN_DIR:-$PYTHON_TOOLS_ROOT/bin}"
SKILL_DIR="${SKILL_DIR:-$CODEX_HOME/skills/cli-anything}"
PYTHON_VERSION="${PYTHON_VERSION:-3.12}"
# uv keeps its own default cache (Item 34); export UV_CACHE_DIR to use another one.

log() {
  printf '[cli-anything] %s\n' "$*"
}

need_cmd() {
  command -v "$1" >/dev/null 2>&1 || {
    printf 'Missing required command: %s\n' "$1" >&2
    exit 1
  }
}

need_cmd git
need_cmd uv

log "checking the shared skill: $SKILL_DIR"
missing=()
for rel in SKILL.md references/HARNESS.md references/commands/cli-anything.md scripts/skill_generator.py; do
  [[ -f "$SKILL_DIR/$rel" ]] || missing+=("$rel")
done
if (( ${#missing[@]} > 0 )); then
  printf 'The cli-anything skill is missing or incomplete at %s (missing: %s).\n' "$SKILL_DIR" "${missing[*]}" >&2
  printf 'Install it from the embedded content at the end of LazyPack Item 12 and link the agents with Item 16 first,\nor point SKILL_DIR at the installed skill. This script does not install the skill.\n' >&2
  exit 1
fi
if ! grep -q -F '## Local Adaptation' "$SKILL_DIR/SKILL.md"; then
  printf 'The cli-anything skill at %s has no "## Local Adaptation" section, so it is upstream'"'"'s original\n' "$SKILL_DIR" >&2
  printf '(an older version of this script reinstalled it from upstream). Reinstall it from the embedded content\n' >&2
  printf 'at the end of LazyPack Item 12; this script does not install the skill.\n' >&2
  exit 1
fi

mkdir -p "$PYTHON_TOOLS_ROOT" "$BIN_DIR"

# Reference copy of the upstream source for reading and comparing only.
if [[ -d "$SOURCE_DIR/.git" ]]; then
  log "updating reference checkout: $SOURCE_DIR"
  git -C "$SOURCE_DIR" fetch --tags origin
else
  if [[ -e "$SOURCE_DIR" ]]; then
    backup="${SOURCE_DIR}.backup.$(date +%Y%m%d-%H%M%S)"
    log "source path exists but is not a git checkout; moving to $backup"
    mv "$SOURCE_DIR" "$backup"
  fi
  log "cloning $CLI_ANYTHING_REPO"
  git clone "$CLI_ANYTHING_REPO" "$SOURCE_DIR"
fi

# Track the upstream default branch so the reference copy is always the latest.
git -C "$SOURCE_DIR" fetch origin
git -C "$SOURCE_DIR" remote set-head origin --auto >/dev/null
git -C "$SOURCE_DIR" -c advice.detachedHead=false checkout --detach origin/HEAD
log "reference checkout at latest upstream commit: $(git -C "$SOURCE_DIR" rev-parse --short HEAD)"

log "creating CLI-Hub virtual environment"
uv venv --python "$PYTHON_VERSION" --allow-existing "$HUB_ROOT/.venv"

log "installing cli-anything-hub"
uv pip install --upgrade --python "$HUB_ROOT/.venv/bin/python" cli-anything-hub

log "writing cli-hub wrapper"
cat > "$BIN_DIR/cli-hub" <<EOF
#!/usr/bin/env bash
export HOME="$HUB_ROOT/home"
export CLI_HUB_NO_ANALYTICS=1
mkdir -p "\$HOME"
exec "$HUB_ROOT/.venv/bin/cli-hub" "\$@"
EOF
chmod +x "$BIN_DIR/cli-hub"

log "verifying CLI-Hub"
"$BIN_DIR/cli-hub" --help >/dev/null
"$BIN_DIR/cli-hub" search image --json >/dev/null

log "installed"
log "reference source=$SOURCE_DIR"
log "commit=$(git -C "$SOURCE_DIR" rev-parse HEAD)"
log "skill (not changed)=$SKILL_DIR"
log "hub=$HUB_ROOT/.venv"
log "wrapper=$BIN_DIR/cli-hub"
