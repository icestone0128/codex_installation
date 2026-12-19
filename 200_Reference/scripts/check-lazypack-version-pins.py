#!/usr/bin/env python3
"""Fail when LazyPack hard-codes software versions.

LazyPack rule (2026-09-22): installers always resolve the newest release at
install time, and the documents never state "the current version is X".

Flagged:
  - package specs pinned in install or fetch commands (npm install/add/pack/
    exec/x/create/init/view/info, npx, pnpm add/i/dlx/up, yarn [global] add/
    dlx/up, yarn set version, bun add/install/x, bunx, corepack prepare/use,
    including --package=<spec>, @1.2 or @v1.2; pip/uv/pipx ==1.2 or ~=1.2;
    requirements-style `pkg==1.2`)
  - version defaults in scripts (FOO_VERSION="${FOO_VERSION:-1.2.3}")
  - source checkouts pinned to a commit (git checkout <sha>, *_COMMIT defaults)
  - release downloads with a literal version in the URL
  - hard-coded SHA-256 digests for downloads (resolve them from the release
    or model API at install time instead)
  - prose that records an installed or tested version number

Deliberate exceptions (decided by the user, see AGENTS.md):
  - Python interpreter compatibility ceilings (`--python 3.12`,
    PYTHON_VERSION defaults) when upstream packages do not yet support the
    newest Python
  - CDN library URLs inside generated HTML/video templates
  - minimum requirements ("Node.js 22.13.0 or newer", ">=20", "以上")
  - a compatibility ceiling kept because a newer upstream release dropped a
    loading format (AGENTS.md): only for a package fetch or release download
    (npm-pin, release-url-version), marked "相容上限" or "compatibility
    ceiling" on the same line, with the release that dropped the format
    ("r161 起拿掉", "dropped in", "removed in" ...) within CEILING_WINDOW lines
  - upstream review provenance (commit hashes recorded as "已讀來源／驗證
    commit", upstream reference versions of embedded snapshots)

Outside the rule's scope (neither an installer fetch nor a statement of the
current version, so not one of AGENTS.md's exceptions):
  - a skill's own semver metadata, license text, example parameters
  - versions inside a test file named as one (`*.test.mjs`, `*.spec.ts`,
    `test_*.py`, `*_test.py`): fixtures a test feeds in, never run to install.
    A helper that merely sits in a `tests/` folder gets no pass.
  - a digest that is also the file name of a media or font file in a URL on a
    nearby line (`.../<sha256>.webp`): it names that exact asset in the
    manifest the skill was written for (agent-wrapped `assets/hosted.json`).
    Archives, scripts and binaries named by digest get no pass, nor does a
    URL that goes on past the asset name (`.../<sha256>.png/../x.sh`).
    (These two added 2026-12-20.)

Usage: python3 check-lazypack-version-pins.py [--root LAZYPACK_DIR] [--show-allowed]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEFAULT_ROOT = REPO / "200_Reference" / "lazy-pack"

VER = r"\d+(?:\.\d+)+"
RULES: list[tuple[str, re.Pattern[str]]] = [
    ("npm-pin", re.compile(r"(?:npm\s+(?:i|install|add|view|info|pack|exec|x|create|init)|npx|pnpm\s+(?:i|install|add|dlx|up|update)|yarn\s+(?:global\s+)?(?:add|dlx|up)|bun\s+(?:add|install|i|x)|bunx|corepack\s+(?:prepare|use))\b[^\n`#]*?[\s=][\"']?(?:@[\w.-]+/)?[\w.-]+@[\^~]?v?\d")),
    ("yarn-set-version", re.compile(r"yarn\s+set\s+version\s+v?\d")),
    ("npm-arg-pin", re.compile(r"[\"'](?:@[\w.-]+/)?[\w.-]+@\d+(?:\.\d+)*[\"']\s*,?\s*[\"']mcp[\"']")),
    ("pip-pin", re.compile(r"(?:pip3?\s+install|uv\s+(?:tool\s+install|pip\s+install|add)|pipx\s+install)\b[^\n#]*?[\w\]\"'-](?:==|~=)\s*\d")),
    ("requirements-pin", re.compile(r"^\s*[A-Za-z][\w.\-\[\],]*==\d", re.M)),
    ("version-default", re.compile(r"\b(?!PYTHON_)[A-Z][A-Z0-9_]*VERSION=\"\$\{[A-Z0-9_]+:-v?" + VER)),
    ("commit-default", re.compile(r"\b[A-Z][A-Z0-9_]*COMMIT=\"\$\{[A-Z0-9_]+:-[0-9a-f]{7,40}\}\"")),
    ("git-checkout-sha", re.compile(r"git\b[^\n]*\bcheckout\b[^\n]*\b[0-9a-f]{12,40}\b")),
    ("release-url-version", re.compile(r"releases/download/v?" + VER + r"/")),
    ("hardcoded-digest", re.compile(r"(?:digest|sha256|SHA256|expected)[\w]*[=:\s\"']+[0-9a-f]{64}\b")),
    ("prose-installed-version", re.compile(r"(?:已安裝|本機(?:已驗證|實測|版本)?|實測(?:基準|環境|基線)?|目前本機|當前實測|installed|Installed)[^\n|]{0,24}?(?<![\d.])v?\d+\.\d+\.\d+(?![\d.])")),
]

# Lines matching these are the documented exceptions above.
ALLOW = re.compile(
    r"--python\s+3\.\d+|PYTHON_VERSION|cdn\.jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com"
    r"|or newer|以上|>=|Version 2\.0|--version 1\.0\.0|^\s*version:|skill-version"
    r"|已讀來源|驗證 commit|Source checked|檢視 commit|參考版本|內嵌版本|upstream reference"
    r"|measured_against|sha256:\.\.\.|project_fingerprint|source_fingerprint|agent-harness"
)

# The compatibility-ceiling exception: which rules it may cover, the marker on the line, and the stated
# release that dropped the format, looked for within CEILING_WINDOW lines either side.
CEILING_RULES = {"npm-pin", "release-url-version"}
CEILING = re.compile(r"相容上限|compatibility ceiling", re.I)
# a release name (r161, v2.0, 1.4.2) right before 起 + dropped/removed, or "dropped/removed in <release>";
# a date such as 2026-12-16 起不再詢問 does not count
CEILING_REASON = re.compile(
    r"(?<![\w.-])(?:r\d+|v?\d+\.\d+(?:\.\d+)*)\s*(?:版)?\s*起(?:拿掉|移除|只剩|不再提供|不再附)"
    r"|(?:dropped|removed)\s+(?:in|from|since)\s+(?:r|v)?\d", re.I)
CEILING_WINDOW = 8

# An embedded file starts with `cat > "<path>" <<'DELIM'` and ends at the line `DELIM`.
EMBED_START = re.compile(r"""^cat\s+>\s+"([^"]+)"\s+<<\s*'([A-Za-z0-9_]+)'\s*$""")
TEST_FILE = re.compile(r"(?:^|/)(?:test_[^/]*\.py|[^/]*_test\.py|[^/]*\.(?:test|spec)\.[cm]?[jt]sx?)$")
ASSET_SUFFIXES = r"(?:webp|png|jpe?g|gif|avif|svg|mp3|m4a|aac|wav|ogg|opus|flac|mp4|webm|mov|woff2?|ttf|otf)"
DIGEST = re.compile(r"\b[0-9a-f]{64}\b")
ADDRESSED_WINDOW = 3


def content_addressed(lines: list[str], idx: int) -> bool:
    """True when every digest on the line is also a file name in a URL within ADDRESSED_WINDOW lines."""
    digests = DIGEST.findall(lines[idx])
    if not digests:
        return False
    lo, hi = max(0, idx - ADDRESSED_WINDOW), min(len(lines), idx + ADDRESSED_WINDOW + 1)
    near = "\n".join(lines[k] for k in range(lo, hi) if k != idx)
    return all(re.search(r"https?://[^\s\"']*/" + d + r"\." + ASSET_SUFFIXES + r"(?![\w./])", near) for d in digests)


def test_fixture(rel: str, embedded: str | None) -> bool:
    """True for a line inside a test file, scanned directly (path relative to the scan root) or embedded."""
    return bool(TEST_FILE.search(embedded if embedded else rel))


def ceiling_allowed(name: str, lines: list[str], idx: int) -> bool:
    if name not in CEILING_RULES or not CEILING.search(lines[idx]):
        return False
    lo, hi = max(0, idx - CEILING_WINDOW), min(len(lines), idx + CEILING_WINDOW + 1)
    return any(CEILING_REASON.search(lines[k]) for k in range(lo, hi))


def scan(root: Path, show_allowed: bool) -> int:
    findings = 0
    files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in {".md", ".sh", ".py", ".txt", ".toml", ".template", ".json", ".ps1", ".bat"})
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        rel = path.relative_to(root).as_posix()
        embedded, delim, opened = None, None, 0
        for lineno, line in enumerate(lines, 1):
            if delim is not None and line == delim:
                embedded, delim = None, None
                continue
            # Embedded files may hold their own `cat > ... <<'X'` lines, so a start only counts outside one;
            # an end line that was lost or altered leaves the file open and is reported at the end.
            start = EMBED_START.match(line) if delim is None else None
            if start:
                embedded, delim, opened = start.group(1), start.group(2), lineno
                continue
            for name, pattern in RULES:
                if not pattern.search(line):
                    continue
                allowed = (bool(ALLOW.search(line)) or ceiling_allowed(name, lines, lineno - 1)
                           or test_fixture(rel, embedded)
                           or (name == "hardcoded-digest" and content_addressed(lines, lineno - 1)))
                if allowed and not show_allowed:
                    continue
                tag = "ALLOWED" if allowed else "PIN"
                if not allowed:
                    findings += 1
                print(f"{tag:7} {name:24} {rel}:{lineno}: {line.strip()[:160]}")
        if delim is not None:
            findings += 1
            print(f"PIN     unclosed-embed           {rel}:{opened}: {embedded} has no end line `{delim}`")
    print(f"summary: {findings} version pin(s) in {root}")
    return 1 if findings else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--show-allowed", action="store_true", help="also list lines kept as documented exceptions")
    args = parser.parse_args()
    return scan(args.root, args.show_allowed)


if __name__ == "__main__":
    sys.exit(main())
