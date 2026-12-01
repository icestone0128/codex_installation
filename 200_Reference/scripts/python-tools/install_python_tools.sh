#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: install_python_tools.sh [--dry-run] [--help]

Builds the shared Python runtime used by Codex, Claude Code and AntiGravity:
  $PYTHON_TOOLS_HOME/teaching-file-tools/.venv  (Python 3.12, every package at its newest release)
  $PYTHON_TOOLS_HOME/bin                       (python-tools-python and the other wrappers)
then runs verify_python_tools.py --packages-only --smoke from the same folder.

Options:
  --dry-run   Print what would be installed, downloaded, written and moved; change nothing.
  -h, --help  Show this help and exit without changing anything.

Environment (defaults in brackets):
  CODEX_HOME                  [~/.codex]
  PYTHON_TOOLS_HOME           [$CODEX_HOME/python-tools]
  UV_BIN                      [first uv found on PATH, ~/.local/bin, /opt/homebrew/bin, /usr/local/bin]
  INSTALL_SYSTEM_TOOLS=1      macOS: brew install the OCR, PDF, FFmpeg Full, ImageMagick and cairo formulae
  INSTALL_OFFICE_TOOLS=0      macOS: also brew install --cask libreoffice (soffice)
  INSTALL_AUTO_EDITOR=1       download the newest official Auto-Editor binary and check its SHA-256
  INSTALL_PLAYWRIGHT_BROWSER=0  download Playwright's headless Chromium (about 200 MB on disk)

An existing venv built for another Python minor version stops the run before anything changes.
A failed Homebrew or Auto-Editor step is skipped: the Python packages are still installed and
verified, then the run lists the skipped steps and exits with code 1.
USAGE
}

DRY_RUN=0
for arg in "$@"; do
  case "$arg" in
    -h|--help) usage; exit 0 ;;
    --dry-run) DRY_RUN=1 ;;
    *) printf 'install_python_tools.sh: unknown option: %s\n\n' "$arg" >&2; usage >&2; exit 2 ;;
  esac
done

CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
PYTHON_TOOLS_HOME="${PYTHON_TOOLS_HOME:-$CODEX_HOME/python-tools}"
PYTHON_TOOLS_VENV="$PYTHON_TOOLS_HOME/teaching-file-tools/.venv"
UV_BIN="${UV_BIN:-}"
INSTALL_SYSTEM_TOOLS="${INSTALL_SYSTEM_TOOLS:-1}"
INSTALL_OFFICE_TOOLS="${INSTALL_OFFICE_TOOLS:-0}"
INSTALL_AUTO_EDITOR="${INSTALL_AUTO_EDITOR:-1}"
# Playwright's headless Chromium (about 200 MB once unpacked into the Playwright cache) is opt-in,
# like LibreOffice: INSTALL_PLAYWRIGHT_BROWSER=1 downloads it after the pip step.
INSTALL_PLAYWRIGHT_BROWSER="${INSTALL_PLAYWRIGHT_BROWSER:-0}"
# Python 3.12 is a compatibility ceiling, not a version pin: several teaching/media packages
# do not yet ship wheels for the newest system Python. All packages below install latest.
PYTHON_SERIES="3.12"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
VERIFY_SCRIPT="$SCRIPT_DIR/verify_python_tools.py"

BREW_FORMULAE=(tesseract tesseract-lang ghostscript poppler ffmpeg-full imagemagick cairo)
PIP_PACKAGES=(
  python-docx docxcompose openpyxl xlsxwriter pandas python-pptx
  pypdf PyMuPDF pdfplumber pdf2image reportlab fpdf2 pillow matplotlib
  qrcode 'markitdown[pdf,docx,pptx,xlsx]' ocrmypdf docx2pdf edge-tts 'yt-dlp[default]' youtube-transcript-api
  groq elevenlabs opencc-python-reimplemented opencv-python-headless playwright cairosvg sympy
)
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) PIP_PACKAGES+=(pywin32) ;;
esac
VENV_COMMAND_WRAPPERS=(edge-tts markitdown ocrmypdf yt-dlp)

log() {
  printf '[python-tools] %s\n' "$*"
}

is_macos() {
  [ "$(uname -s)" = "Darwin" ]
}

# Minor series ("3.12") recorded in the venv's pyvenv.cfg; empty when there is no pyvenv.cfg.
venv_python_series() {
  local cfg="$PYTHON_TOOLS_VENV/pyvenv.cfg"
  [ -f "$cfg" ] || return 0
  awk -F'=' '/^[[:space:]]*(version_info|version)[[:space:]]*=/ {
    gsub(/[[:space:]]/, "", $2); split($2, part, "."); print part[1] "." part[2]; exit
  }' "$cfg"
}

# uv venv --allow-existing rewrites pyvenv.cfg and bin/python for the new interpreter but keeps
# the old lib/pythonX.Y tree, so a venv from another minor version would end up mixed.
# Reads pyvenv.cfg only, so a venv whose base Python was removed can still be repaired in place.
check_existing_venv() {
  VENV_STATE="create"
  [ -e "$PYTHON_TOOLS_VENV" ] || return 0
  local series
  series="$(venv_python_series)"
  if [ -z "$series" ]; then
    if [ -d "$PYTHON_TOOLS_VENV" ] && [ -z "$(ls -A "$PYTHON_TOOLS_VENV")" ]; then
      return 0
    fi
    printf 'Stop: %s exists but has no pyvenv.cfg naming a Python version, so it is not a usable virtual environment.\nNothing was changed. Move it to the Trash or elsewhere, then rerun.\n' "$PYTHON_TOOLS_VENV" >&2
    return 1
  fi
  if [ "$series" != "$PYTHON_SERIES" ]; then
    printf 'Stop: the existing venv %s was built for Python %s, not %s.\nNothing was changed. Move that .venv to the Trash, then rerun to rebuild it.\n' "$PYTHON_TOOLS_VENV" "$series" "$PYTHON_SERIES" >&2
    return 1
  fi
  VENV_STATE="reuse"
}

find_uv() {
  local candidate
  if [ -n "$UV_BIN" ]; then
    printf '%s\n' "$UV_BIN"
    return 0
  fi
  if command -v uv >/dev/null 2>&1; then
    command -v uv
    return 0
  fi
  # ~/.local/bin is where the official standalone uv installer puts it; a terminal opened
  # before that install may not have it on PATH yet.
  for candidate in "$HOME/.local/bin/uv" /opt/homebrew/bin/uv /usr/local/bin/uv; do
    if [ -x "$candidate" ]; then
      printf '%s\n' "$candidate"
      return 0
    fi
  done
  return 0
}

# Physical path of a directory (symlinks resolved); empty when it does not exist.
physical_dir() {
  (cd "$1" 2>/dev/null && pwd -P) || true
}

LEGACY_CLAIMED=" "

# Move an old skill runtime folder to $CODEX_HOME/<name> unless that destination exists.
# In plan mode a destination claimed by an earlier move counts as taken, so the plan
# matches what the real run does when two old copies of the same runtime exist.
legacy_dir() {
  local mode="$1" src="$2" name="$3" dest="$CODEX_HOME/$3" taken
  if [ ! -d "$src" ] || [ -L "$src" ]; then
    return 0
  fi
  case "$LEGACY_CLAIMED" in
    *" $name "*) taken=1 ;;
    *) if [ -e "$dest" ]; then taken=1; else taken=0; fi ;;
  esac
  if [ "$taken" = "1" ]; then
    printf 'keep %s (%s already exists; compare the two and remove the older one yourself)\n' "$src" "$dest"
    return 0
  fi
  LEGACY_CLAIMED="$LEGACY_CLAIMED$name "
  if [ "$mode" = "plan" ]; then
    printf 'move %s -> %s\n' "$src" "$dest"
  else
    mkdir -p "$CODEX_HOME"
    mv "$src" "$dest"
  fi
}

# Drop an old compatibility symlink only when it points at $CODEX_HOME/<name> or at nothing.
# A link to some other real install is left alone: removing it would cut the tool off.
legacy_link() {
  local mode="$1" link="$2" name="$3" dest="$CODEX_HOME/$3" target
  if [ ! -L "$link" ]; then
    return 0
  fi
  target="$(physical_dir "$link")"
  if [ ! -e "$link" ] || { [ -n "$target" ] && [ "$target" = "$(physical_dir "$dest")" ]; }; then
    if [ "$mode" = "plan" ]; then
      printf 'remove symlink %s (it points to %s or nowhere)\n' "$link" "$dest"
    else
      # rm on a symlink deletes only the link, never the folder it points to; the check above
      # guarantees that folder is $CODEX_HOME/<name> itself, or that the link is dangling.
      rm "$link"
    fi
    return 0
  fi
  printf 'leave symlink %s: it points to %s, not %s. Move that folder to %s yourself, then rerun.\n' \
    "$link" "$(readlink "$link")" "$dest" "$dest"
}

# Same order as the original moves: each runtime's old home folder first, then its symlink.
migrate_legacy_runtimes() {
  local mode="$1"
  LEGACY_CLAIMED=" "
  legacy_dir "$mode" "$HOME/.audio-to-md" audio-to-md
  legacy_link "$mode" "$HOME/.audio-to-md" audio-to-md
  legacy_dir "$mode" "$PYTHON_TOOLS_HOME/audio-to-md" audio-to-md
  legacy_dir "$mode" "$PYTHON_TOOLS_HOME/voxcpm2-voice-cloner" voxcpm2-voice-cloner
  legacy_dir "$mode" "$HOME/.doc-to-md" doc-to-md
  legacy_link "$mode" "$HOME/.doc-to-md" doc-to-md
  legacy_dir "$mode" "$HOME/.vlm-to-md" vlm-to-md
  legacy_link "$mode" "$HOME/.vlm-to-md" vlm-to-md
}

# Homebrew's ffmpeg-full is keg-only, so its bin folder is never on PATH; the prefix differs
# between Apple Silicon (/opt/homebrew) and Intel (/usr/local) Homebrew. Empty when not installed.
ffmpeg_full_bin() {
  local brew_prefix="" dir
  if command -v brew >/dev/null 2>&1; then
    brew_prefix="$(brew --prefix ffmpeg-full 2>/dev/null || true)"
  fi
  for dir in ${brew_prefix:+"$brew_prefix/bin"} /opt/homebrew/opt/ffmpeg-full/bin /usr/local/opt/ffmpeg-full/bin; do
    if [ -x "$dir/ffmpeg" ] && [ -x "$dir/ffprobe" ]; then
      printf '%s\n' "$dir"
      return 0
    fi
  done
  return 0
}

print_plan() {
  echo "Dry run: nothing is installed, downloaded, written or moved."
  echo "Runtime home:  $PYTHON_TOOLS_HOME"
  echo "Venv:          $PYTHON_TOOLS_VENV (Python $PYTHON_SERIES; $VENV_STATE)"
  local found_uv wrappers ffmpeg_dir moves
  found_uv="$(find_uv)"
  if [ -n "$found_uv" ]; then
    echo "uv:            $found_uv"
  elif is_macos && command -v brew >/dev/null 2>&1; then
    echo "uv:            not found; would run: brew install uv"
  else
    echo "uv:            not found; the real run stops and asks you to install uv first"
  fi
  if [ "$INSTALL_SYSTEM_TOOLS" = "1" ] && is_macos; then
    echo "Homebrew:      brew install ${BREW_FORMULAE[*]}"
    if [ "$INSTALL_OFFICE_TOOLS" = "1" ]; then
      echo "Homebrew cask: brew install --cask libreoffice"
    fi
  elif [ "$INSTALL_SYSTEM_TOOLS" = "1" ]; then
    echo "Homebrew:      skipped (system tools are installed on macOS only)"
  else
    echo "Homebrew:      skipped (INSTALL_SYSTEM_TOOLS=$INSTALL_SYSTEM_TOOLS)"
  fi
  if [ "$INSTALL_AUTO_EDITOR" = "1" ]; then
    echo "Auto-Editor:   newest GitHub release binary, checked against its published SHA-256"
  else
    echo "Auto-Editor:   skipped (INSTALL_AUTO_EDITOR=$INSTALL_AUTO_EDITOR)"
  fi
  echo "uv pip install --upgrade: ${PIP_PACKAGES[*]}"
  if [ "$INSTALL_PLAYWRIGHT_BROWSER" = "1" ]; then
    echo "Playwright:    python -m playwright install chromium-headless-shell"
  else
    echo "Playwright:    browser not downloaded (INSTALL_PLAYWRIGHT_BROWSER=$INSTALL_PLAYWRIGHT_BROWSER)"
  fi
  wrappers="python-tools-python ${VENV_COMMAND_WRAPPERS[*]}"
  if [ "$INSTALL_AUTO_EDITOR" = "1" ] || [ -x "$PYTHON_TOOLS_HOME/bin/auto-editor" ]; then
    wrappers="$wrappers auto-editor"
  fi
  echo "Wrappers:      $PYTHON_TOOLS_HOME/bin: $wrappers, plus wrappers for skill runtimes that exist"
  ffmpeg_dir="$(ffmpeg_full_bin)"
  if [ -n "$ffmpeg_dir" ]; then
    echo "FFmpeg Full:   ffmpeg and ffprobe wrappers -> $ffmpeg_dir"
  elif [ "$INSTALL_SYSTEM_TOOLS" = "1" ] && is_macos; then
    echo "FFmpeg Full:   ffmpeg and ffprobe wrappers after brew installs ffmpeg-full"
  else
    echo "FFmpeg Full:   not found; no ffmpeg/ffprobe wrappers will be written"
  fi
  moves="$(migrate_legacy_runtimes plan)"
  if [ -n "$moves" ]; then
    echo "Legacy runtimes:"
    printf '%s\n' "$moves" | sed 's/^/  /'
  fi
  if [ -f "$VERIFY_SCRIPT" ]; then
    echo "Verify:        python-tools-python $VERIFY_SCRIPT --packages-only --smoke"
  else
    echo "Verify:        import check only ($VERIFY_SCRIPT not found next to this installer)"
  fi
}

# Read-only and first: a mismatched venv stops the run before Homebrew or uv change anything.
check_existing_venv

if [ "$DRY_RUN" = "1" ]; then
  print_plan
  exit 0
fi

# Steps that failed but did not stop the run, one "  - ..." line each; printed before exit 1.
# A plain string, not an array: macOS /bin/bash 3.2 with set -u rejects "${empty[@]}".
FAILED_STEPS=""

record_failed_step() {
  FAILED_STEPS="$FAILED_STEPS  - $1
"
}

report_failed_steps() {
  if [ -n "$FAILED_STEPS" ]; then
    printf 'These steps failed and were skipped (see the log above); fix them and rerun this installer:\n%s' "$FAILED_STEPS" >&2
  fi
}

# set -e ends the run at the first unhandled failure (uv venv, uv pip install, brew install uv,
# Playwright, the import check). The EXIT trap still prints the steps skipped before that point,
# and says the run was cut short, while keeping the original exit code (works in bash 3.2).
# Deliberate exits set RUN_EXIT_HANDLED=1 first, after printing their own message.
RUN_EXIT_HANDLED=0
on_installer_exit() {
  # Expanded before `local` runs, so this is still the exit status the trap was called with.
  local code=$?
  if [ "$code" -ne 0 ] && [ "$RUN_EXIT_HANDLED" != "1" ]; then
    printf 'Stopped: a step failed with exit code %s (see the output above); the steps after it did not run.\n' "$code" >&2
  fi
  if [ "$code" -ne 0 ]; then
    report_failed_steps
  fi
}
trap on_installer_exit EXIT

# A missing brew or a failed brew install must not stop the Python packages from installing:
# each failure is recorded and the run ends with exit code 1, like Auto-Editor below.
install_macos_system_tools() {
  if ! is_macos; then
    log "INSTALL_SYSTEM_TOOLS=1 is currently implemented for macOS/Homebrew only; skipping OS packages."
    return 0
  fi
  if ! command -v brew >/dev/null 2>&1; then
    log "Homebrew skipped: brew was not found; continuing with the Python packages"
    record_failed_step "Homebrew: brew not found, so ${BREW_FORMULAE[*]} were not installed. Install Homebrew first."
    return 0
  fi

  log "installing macOS system tools: ${BREW_FORMULAE[*]}"
  if ! brew install "${BREW_FORMULAE[@]}"; then
    log "Homebrew skipped: brew install failed; continuing with the Python packages"
    record_failed_step "Homebrew: brew install ${BREW_FORMULAE[*]} failed."
  fi

  if [ "$INSTALL_OFFICE_TOOLS" = "1" ]; then
    log "installing LibreOffice for soffice/docx conversion support"
    if ! brew install --cask libreoffice; then
      log "LibreOffice skipped: brew install --cask libreoffice failed; continuing with the Python packages"
      record_failed_step "LibreOffice: brew install --cask libreoffice failed."
    fi
  fi
}

if [ "$INSTALL_SYSTEM_TOOLS" = "1" ]; then
  install_macos_system_tools
fi

UV_BIN="$(find_uv)"
if [ -z "$UV_BIN" ]; then
  if is_macos && command -v brew >/dev/null 2>&1; then
    log "uv not found; installing uv with Homebrew"
    brew install uv
    UV_BIN="$(command -v uv || true)"
    if [ -z "$UV_BIN" ] && [ -x "$(brew --prefix)/bin/uv" ]; then
      UV_BIN="$(brew --prefix)/bin/uv"
    fi
    if [ -z "$UV_BIN" ]; then
      echo "uv was installed, but this shell cannot find it. Open a new terminal or Agent conversation, then rerun." >&2
      RUN_EXIT_HANDLED=1
      exit 1
    fi
  else
    echo "uv is required. Install uv first, then rerun this script." >&2
    RUN_EXIT_HANDLED=1
    exit 1
  fi
fi
log "uv: $UV_BIN"

mkdir -p "$PYTHON_TOOLS_HOME/bin" "$PYTHON_TOOLS_HOME/matplotlib-cache"

# --allow-existing reuses the venv instead of failing; uv refuses to recreate one without --clear.
# check_existing_venv above already stopped the run if that venv belongs to another Python.
"$UV_BIN" venv --allow-existing --python "$PYTHON_SERIES" "$PYTHON_TOOLS_VENV"

# Resolve the newest stable GitHub release asset and its SHA-256 digest at install time.
# Prints "<download-url> <sha256> <tag>"; fails (non-zero) when the API cannot be read, the
# asset is missing, or GitHub publishes no digest.
github_latest_asset() {
  local repo="$1" asset="$2"
  curl --http1.1 -fsSL --retry 5 --retry-delay 2 \
    -H "Accept: application/vnd.github+json" \
    "https://api.github.com/repos/$repo/releases/latest" \
    | "$PYTHON_TOOLS_VENV/bin/python" -c '
import json, sys
asset = sys.argv[1]
try:
    release = json.load(sys.stdin)
except ValueError:
    sys.exit("could not read the GitHub release API (rate limit or network?)")
for item in release.get("assets", []):
    if item.get("name") == asset:
        digest = (item.get("digest") or "").removeprefix("sha256:")
        if not digest:
            sys.exit("release asset has no published SHA-256 digest: " + asset)
        print(item["browser_download_url"], digest, release.get("tag_name", ""))
        break
else:
    sys.exit("asset not found in latest release: " + asset)
' "$asset"
}

install_auto_editor() {
  # Declared apart from the assignments below so `|| return 1` still sees each command's status.
  local os arch asset release_info url digest tag target temp_dir archive attempt
  os="$(uname -s)"
  arch="$(uname -m)"
  case "$os/$arch" in
    Darwin/arm64) asset="auto-editor-macos-arm64" ;;
    Darwin/x86_64) asset="auto-editor-macos-x86_64" ;;
    Linux/aarch64|Linux/arm64) asset="auto-editor-linux-aarch64" ;;
    Linux/x86_64) asset="auto-editor-linux-x86_64" ;;
    *)
      log "No official Auto-Editor binary for $os/$arch; install the official release manually."
      return 0
      ;;
  esac

  # Called from an `if`, where set -e is off, so every step checks its own result.
  release_info="$(github_latest_asset "WyattBlue/auto-editor" "$asset")" || return 1
  read -r url digest tag <<< "$release_info"
  if [ -z "$url" ] || [ -z "$digest" ]; then
    return 1
  fi
  log "Auto-Editor latest release: $tag"
  target="$PYTHON_TOOLS_HOME/bin/auto-editor"
  # The installed binary is the release asset itself, so a matching digest means it is current.
  if [ -f "$target" ] && [ "$(sha256_of "$target")" = "$digest" ]; then
    log "Auto-Editor $tag already installed; skipping download"
    return 0
  fi
  temp_dir="$(mktemp -d)" || return 1
  archive="$temp_dir/$asset"
  # Slow or flaky mirrors reset the connection mid-transfer; resume instead of starting over.
  attempt=1
  until curl --http1.1 -fL --retry 5 --retry-delay 2 --retry-all-errors -C - "$url" -o "$archive"; do
    if [ "$attempt" -ge 5 ]; then
      rm -rf "$temp_dir"
      log "Auto-Editor download failed after $attempt attempts"
      return 1
    fi
    attempt=$((attempt + 1))
    log "Auto-Editor download interrupted; resuming (attempt $attempt)"
    sleep 5
  done
  if [ "$(sha256_of "$archive")" != "$digest" ]; then
    rm -rf "$temp_dir"
    log "Auto-Editor SHA-256 mismatch; refusing to install"
    return 1
  fi
  if ! install -m 755 "$archive" "$target"; then
    rm -rf "$temp_dir"
    return 1
  fi
  rm -rf "$temp_dir"
}

sha256_of() {
  if command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | awk '{print $1}'
  else
    sha256sum "$1" | awk '{print $1}'
  fi
}

# A GitHub API limit or network hiccup must not stop the Python packages from installing;
# the run carries on and ends with exit code 1 so the skipped Auto-Editor is not missed.
if [ "$INSTALL_AUTO_EDITOR" = "1" ]; then
  if ! install_auto_editor; then
    record_failed_step "Auto-Editor: not installed or updated; an older auto-editor, if present, was kept."
    log "Auto-Editor skipped: the GitHub release lookup, download or SHA-256 check failed; continuing with the Python packages"
  fi
fi

"$UV_BIN" pip install --upgrade --python "$PYTHON_TOOLS_VENV/bin/python" "${PIP_PACKAGES[@]}"

if [ "$INSTALL_PLAYWRIGHT_BROWSER" = "1" ]; then
  log "installing Playwright headless Chromium for HTML frame capture"
  "$PYTHON_TOOLS_VENV/bin/python" -m playwright install chromium-headless-shell
fi

cat > "$PYTHON_TOOLS_HOME/bin/python-tools-python" <<SH
#!/usr/bin/env bash
set -euo pipefail
CACHE_ROOT="\${MPLCONFIGDIR:-$PYTHON_TOOLS_HOME/matplotlib-cache}"
if [ ! -d "\$CACHE_ROOT" ] || [ ! -w "\$CACHE_ROOT" ]; then
  CACHE_ROOT="\${TMPDIR:-/tmp}/codex-python-tools-matplotlib-cache"
  mkdir -p "\$CACHE_ROOT"
fi
export MPLCONFIGDIR="\$CACHE_ROOT"
exec "$PYTHON_TOOLS_VENV/bin/python" "\$@"
SH
chmod +x "$PYTHON_TOOLS_HOME/bin/python-tools-python"

write_venv_command_wrapper() {
  local command_name="$1"
  if [ ! -x "$PYTHON_TOOLS_VENV/bin/$command_name" ]; then
    return
  fi
  cat > "$PYTHON_TOOLS_HOME/bin/$command_name" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$PYTHON_TOOLS_VENV/bin/$command_name" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/$command_name"
}

for command_name in "${VENV_COMMAND_WRAPPERS[@]}"; do
  write_venv_command_wrapper "$command_name"
done

FFMPEG_FULL_BIN="$(ffmpeg_full_bin)"
if [ -n "$FFMPEG_FULL_BIN" ]; then
  for command_name in ffmpeg ffprobe; do
    cat > "$PYTHON_TOOLS_HOME/bin/$command_name" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$FFMPEG_FULL_BIN/$command_name" "\$@"
SH
    chmod +x "$PYTHON_TOOLS_HOME/bin/$command_name"
  done
elif [ "$INSTALL_SYSTEM_TOOLS" = "1" ] && is_macos; then
  log "ffmpeg-full not found after the Homebrew step; ffmpeg/ffprobe wrappers were not written"
fi

migrate_legacy_runtimes apply

if [ -d "$CODEX_HOME/audio-to-md" ]; then
  cat > "$PYTHON_TOOLS_HOME/bin/audio-to-md" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$CODEX_HOME/audio-to-md/audio-to-md" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/audio-to-md"
fi

if [ -x "$CODEX_HOME/audio-to-md/venv/bin/python" ]; then
  cat > "$PYTHON_TOOLS_HOME/bin/audio-to-md-python" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$CODEX_HOME/audio-to-md/venv/bin/python" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/audio-to-md-python"
elif [ -x "$CODEX_HOME/audio-to-md/.venv/bin/python" ]; then
  cat > "$PYTHON_TOOLS_HOME/bin/audio-to-md-python" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$CODEX_HOME/audio-to-md/.venv/bin/python" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/audio-to-md-python"
fi

if [ -d "$CODEX_HOME/voxcpm2-voice-cloner/.venv" ]; then
  cat > "$PYTHON_TOOLS_HOME/bin/voxcpm2-python" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$CODEX_HOME/voxcpm2-voice-cloner/.venv/bin/python" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/voxcpm2-python"
fi

if [ -d "$CODEX_HOME/doc-to-md" ]; then
  cat > "$PYTHON_TOOLS_HOME/bin/doc-to-md" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$CODEX_HOME/doc-to-md/doc-to-md" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/doc-to-md"
fi

# vlm-to-md ships inside doc-to-md (Item 18); the standalone ~/.codex/vlm-to-md is a legacy
# install whose script and Python may lag behind, so it is only used when doc-to-md is absent.
VLM_TO_MD_LAUNCHER=""
if [ -x "$CODEX_HOME/doc-to-md/vlm-to-md" ]; then
  VLM_TO_MD_LAUNCHER="$CODEX_HOME/doc-to-md/vlm-to-md"
elif [ -x "$CODEX_HOME/vlm-to-md/vlm-to-md" ]; then
  VLM_TO_MD_LAUNCHER="$CODEX_HOME/vlm-to-md/vlm-to-md"
fi
if [ -n "$VLM_TO_MD_LAUNCHER" ]; then
  cat > "$PYTHON_TOOLS_HOME/bin/vlm-to-md" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$VLM_TO_MD_LAUNCHER" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/vlm-to-md"
fi

# Import checks alone miss converters that load but cannot read a file, so when the verifier
# sits next to this installer it also builds DOCX/XLSX/PPTX/PDF offline and reads them back.
if [ -f "$VERIFY_SCRIPT" ]; then
  log "verifying packages and running the offline document smoke test"
  if ! PYTHON_TOOLS_HOME="$PYTHON_TOOLS_HOME" "$PYTHON_TOOLS_HOME/bin/python-tools-python" \
      "$VERIFY_SCRIPT" --packages-only --smoke; then
    printf 'Verification failed (see the FAIL lines above). The runtime and wrappers are in place.\nRerun this installer once to pick up fixed dependency releases; if it still fails, report the original error instead of trying other installs.\n' >&2
    RUN_EXIT_HANDLED=1
    exit 1
  fi
else
  log "verify_python_tools.py is not next to this installer; checking imports only (keep both scripts in one folder to also run the document smoke test)"
  "$PYTHON_TOOLS_HOME/bin/python-tools-python" -c "import docx, docxcompose, openpyxl, xlsxwriter, pandas, pptx, pypdf, pymupdf, pdfplumber, pdf2image, reportlab, fpdf, PIL, matplotlib, qrcode, markitdown, mammoth, ocrmypdf; import docx2pdf, edge_tts, yt_dlp, yt_dlp_ejs, youtube_transcript_api, groq, elevenlabs, opencc, cv2, playwright, sympy; print('python teaching and video adapter tools ok')"
fi

echo "Python tools installed at: $PYTHON_TOOLS_HOME"
echo "Shared command directory: $PYTHON_TOOLS_HOME/bin"
if [ -L "$HOME/.local/share/agent-tools/python-tools" ]; then
  echo "Three-Agent bridge detected. Start a new Agent conversation or run:"
  echo "  . \"$HOME/.config/agent-tools/python-tools.env\""
else
  echo "Next: run LazyPack Item 16 to create the Codex/Claude/AntiGravity bridge and shell loader."
fi
if [ -n "$FAILED_STEPS" ]; then
  printf 'Done, except for the skipped steps below.\n' >&2
  RUN_EXIT_HANDLED=1
  exit 1
fi
