#!/usr/bin/env bash
set -euo pipefail

CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
PYTHON_TOOLS_HOME="${PYTHON_TOOLS_HOME:-$CODEX_HOME/python-tools}"
PYTHON_TOOLS_VENV="$PYTHON_TOOLS_HOME/teaching-file-tools/.venv"
UV_BIN="${UV_BIN:-}"
INSTALL_SYSTEM_TOOLS="${INSTALL_SYSTEM_TOOLS:-1}"
INSTALL_OFFICE_TOOLS="${INSTALL_OFFICE_TOOLS:-0}"
INSTALL_AUTO_EDITOR="${INSTALL_AUTO_EDITOR:-1}"
# Playwright's headless Chromium (~200 MB browser download into the Playwright cache) is opt-in,
# like LibreOffice: INSTALL_PLAYWRIGHT_BROWSER=1 downloads it after the pip step.
INSTALL_PLAYWRIGHT_BROWSER="${INSTALL_PLAYWRIGHT_BROWSER:-0}"
# Expanded with the ${arr[@]+"${arr[@]}"} guard below: under `set -u`, bash 3.2
# (the macOS system bash) treats an empty array expansion as an unbound variable.
EXTRA_PIP_PACKAGES=()

log() {
  printf '[python-tools] %s\n' "$*"
}

is_macos() {
  [ "$(uname -s)" = "Darwin" ]
}

install_macos_system_tools() {
  if ! is_macos; then
    log "INSTALL_SYSTEM_TOOLS=1 is currently implemented for macOS/Homebrew only; skipping OS packages."
    return
  fi
  if ! command -v brew >/dev/null 2>&1; then
    printf 'Homebrew is required for macOS system tools. Install Homebrew, then rerun this script.\n' >&2
    exit 1
  fi

  log "installing macOS system tools: tesseract, language data, ghostscript, poppler, ffmpeg-full, ImageMagick, cairo"
  brew install tesseract tesseract-lang ghostscript poppler ffmpeg-full imagemagick cairo

  if [ "$INSTALL_OFFICE_TOOLS" = "1" ]; then
    log "installing LibreOffice for soffice/docx conversion support"
    brew install --cask libreoffice
  fi
}

if [ "$INSTALL_SYSTEM_TOOLS" = "1" ]; then
  install_macos_system_tools
fi

if [ -z "$UV_BIN" ]; then
  if command -v uv >/dev/null 2>&1; then
    UV_BIN="$(command -v uv)"
  elif [ -x /opt/homebrew/bin/uv ]; then
    UV_BIN=/opt/homebrew/bin/uv
  elif is_macos && command -v brew >/dev/null 2>&1; then
    log "uv not found; installing uv with Homebrew"
    brew install uv
    UV_BIN="$(command -v uv)"
  else
    echo "uv is required. Install uv first, then rerun this script." >&2
    exit 1
  fi
fi

mkdir -p "$PYTHON_TOOLS_HOME/bin" "$PYTHON_TOOLS_HOME/matplotlib-cache"

# Python 3.12 is a compatibility ceiling, not a version pin: several teaching/media packages
# do not yet ship wheels for the newest system Python. All packages below install latest.
# --allow-existing reuses the venv instead of failing; uv refuses to recreate one.
"$UV_BIN" venv --allow-existing --python 3.12 "$PYTHON_TOOLS_VENV"

# Resolve the newest stable GitHub release asset and its SHA-256 digest at install time.
# Prints "<download-url> <sha256>"; refuses to continue when GitHub publishes no digest.
github_latest_asset() {
  repo="$1"
  asset="$2"
  curl --http1.1 -fsSL --retry 5 --retry-delay 2 \
    -H "Accept: application/vnd.github+json" \
    "https://api.github.com/repos/$repo/releases/latest" \
    | "$PYTHON_TOOLS_VENV/bin/python" -c '
import json, sys
asset = sys.argv[1]
release = json.load(sys.stdin)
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
  os="$(uname -s)"
  arch="$(uname -m)"
  case "$os/$arch" in
    Darwin/arm64) asset="auto-editor-macos-arm64" ;;
    Darwin/x86_64) asset="auto-editor-macos-x86_64" ;;
    Linux/aarch64|Linux/arm64) asset="auto-editor-linux-aarch64" ;;
    Linux/x86_64) asset="auto-editor-linux-x86_64" ;;
    *)
      log "No official Auto-Editor binary for $os/$arch; install the official release manually."
      return
      ;;
  esac

  read -r url digest tag < <(github_latest_asset "WyattBlue/auto-editor" "$asset")
  log "Auto-Editor latest release: $tag"
  target="$PYTHON_TOOLS_HOME/bin/auto-editor"
  # The installed binary is the release asset itself, so a matching digest means it is current.
  if [ -f "$target" ] && [ "$(sha256_of "$target")" = "$digest" ]; then
    log "Auto-Editor $tag already installed; skipping download"
    return
  fi
  temp_dir="$(mktemp -d)"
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
  install -m 755 "$archive" "$target"
  rm -rf "$temp_dir"
}

sha256_of() {
  if command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | awk '{print $1}'
  else
    sha256sum "$1" | awk '{print $1}'
  fi
}

if [ "$INSTALL_AUTO_EDITOR" = "1" ]; then
  install_auto_editor
fi

case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*)
    EXTRA_PIP_PACKAGES+=(pywin32)
    ;;
esac

"$UV_BIN" pip install --upgrade \
  --python "$PYTHON_TOOLS_VENV/bin/python" \
  python-docx docxcompose openpyxl xlsxwriter pandas python-pptx \
  pypdf PyMuPDF pdfplumber pdf2image reportlab fpdf2 pillow matplotlib \
  qrcode 'markitdown[pdf,docx,pptx,xlsx]' ocrmypdf docx2pdf edge-tts 'yt-dlp[default]' youtube-transcript-api \
  groq elevenlabs opencc-python-reimplemented opencv-python-headless playwright cairosvg sympy \
  ${EXTRA_PIP_PACKAGES[@]+"${EXTRA_PIP_PACKAGES[@]}"}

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
  command_name="$1"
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

for command_name in edge-tts markitdown ocrmypdf yt-dlp; do
  write_venv_command_wrapper "$command_name"
done

if [ -x /opt/homebrew/opt/ffmpeg-full/bin/ffmpeg ]; then
  for command_name in ffmpeg ffprobe; do
    cat > "$PYTHON_TOOLS_HOME/bin/$command_name" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "/opt/homebrew/opt/ffmpeg-full/bin/$command_name" "\$@"
SH
    chmod +x "$PYTHON_TOOLS_HOME/bin/$command_name"
  done
fi

if [ -d "$HOME/.audio-to-md" ] && [ ! -L "$HOME/.audio-to-md" ]; then
  if [ ! -e "$CODEX_HOME/audio-to-md" ]; then
    mv "$HOME/.audio-to-md" "$CODEX_HOME/audio-to-md"
  fi
fi
if [ -L "$HOME/.audio-to-md" ]; then
  rm "$HOME/.audio-to-md"
fi
if [ -d "$PYTHON_TOOLS_HOME/audio-to-md" ] && [ ! -e "$CODEX_HOME/audio-to-md" ]; then
  mv "$PYTHON_TOOLS_HOME/audio-to-md" "$CODEX_HOME/audio-to-md"
fi

if [ -d "$PYTHON_TOOLS_HOME/voxcpm2-voice-cloner" ] && [ ! -e "$CODEX_HOME/voxcpm2-voice-cloner" ]; then
  mv "$PYTHON_TOOLS_HOME/voxcpm2-voice-cloner" "$CODEX_HOME/voxcpm2-voice-cloner"
fi

if [ -d "$HOME/.doc-to-md" ] && [ ! -L "$HOME/.doc-to-md" ]; then
  if [ ! -e "$CODEX_HOME/doc-to-md" ]; then
    mv "$HOME/.doc-to-md" "$CODEX_HOME/doc-to-md"
  fi
fi
if [ -L "$HOME/.doc-to-md" ]; then
  rm "$HOME/.doc-to-md"
fi

if [ -d "$HOME/.vlm-to-md" ] && [ ! -L "$HOME/.vlm-to-md" ]; then
  if [ ! -e "$CODEX_HOME/vlm-to-md" ]; then
    mv "$HOME/.vlm-to-md" "$CODEX_HOME/vlm-to-md"
  fi
fi
if [ -L "$HOME/.vlm-to-md" ]; then
  rm "$HOME/.vlm-to-md"
fi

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

"$PYTHON_TOOLS_HOME/bin/python-tools-python" -c "import docx, docxcompose, openpyxl, xlsxwriter, pandas, pptx, pypdf, pymupdf, pdfplumber, pdf2image, reportlab, fpdf, PIL, matplotlib, qrcode, markitdown, mammoth, ocrmypdf; import edge_tts, yt_dlp, youtube_transcript_api, groq, elevenlabs, opencc, cv2, playwright; print('python teaching and video adapter tools ok')"

echo "Python tools installed at: $PYTHON_TOOLS_HOME"
echo "Shared command directory: $PYTHON_TOOLS_HOME/bin"
if [ -L "$HOME/.local/share/agent-tools/python-tools" ]; then
  echo "Three-Agent bridge detected. Start a new Agent conversation or run:"
  echo "  . \"$HOME/.config/agent-tools/python-tools.env\""
else
  echo "Next: run LazyPack Item 16 to create the Codex/Claude/AntiGravity bridge and shell loader."
fi
