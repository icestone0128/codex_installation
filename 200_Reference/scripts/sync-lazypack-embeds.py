#!/usr/bin/env python3
"""Regenerate LazyPack's self-contained skill install blocks from source packages."""

from __future__ import annotations

import argparse
import base64
import difflib
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import textwrap


REPO = Path(__file__).resolve().parents[2]


GIT_LOCATION_VARS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE",
                     "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE")


def main_checkout(repo: Path) -> Path:
    """The primary checkout of this repo. Inside a git worktree, REPO is the worktree
    folder (for example <repo>/.claude/worktrees/<name>), so siblings such as
    codex_symlink/ must be located from the main checkout instead. Falls back to REPO
    when git is missing, this is not a git checkout (for example a downloaded copy), or
    REPO is only a folder inside some other repo."""
    # A GIT_DIR set by a caller (another repo's hook, a manual export) would point git at that repo instead.
    env = {k: v for k, v in os.environ.items() if k not in GIT_LOCATION_VARS}
    try:
        out = subprocess.run(["git", "-C", str(repo), "rev-parse", "--show-toplevel", "--git-common-dir"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace",
                             timeout=10, env=env)
    except (OSError, subprocess.SubprocessError, ValueError):
        return repo
    lines = out.stdout.strip().splitlines()
    if out.returncode != 0 or len(lines) != 2 or Path(lines[0]).resolve() != repo.resolve():
        return repo
    common = Path(lines[1])
    common = (common if common.is_absolute() else repo / common).resolve()
    return common.parent if common.name == ".git" else repo


MAIN_REPO = main_checkout(REPO)
# MAIN_REPO is <drive>/agentic_projects/codex_installation. The shared sync root that
# holds the skill master copies is codex_symlink/ at the drive level, i.e. two
# levels up from the repo, not one. LAZYPACK stays under REPO, so a worktree writes
# its own copy.
DEFAULT_SYNC_ROOT = MAIN_REPO.parents[1] / "codex_symlink"
LAZYPACK = REPO / "200_Reference" / "lazy-pack"
# `local-examples/` holds the author's own reference media (source songs, rendered
# videos, real deliverables). It stays in the private skills master only: it is too
# large for git and is personal material, so it is never embedded in LazyPack.
EXCLUDED_SOURCE_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", "local-examples"}
EXCLUDED_SOURCE_FILES = {".DS_Store", ".gitkeep"}
# Large third-party binaries the installer downloads from their official source instead of
# embedding (keeps each Item small). Paths are relative to the skill folder; keep the same
# table in verify-lazypack-embeds.py.
EXCLUDED_SKILL_FILES = {
    # Noto Sans TC (OFL), four weights, about 23 MB; Item 14 downloads them from notofonts/noto-cjk.
    "social-cards": {f"assets/fonts/NotoSansTC-{w}.otf" for w in ("Regular", "Medium", "Bold", "Black")},
}

# Resolved by resolve_skills_root() before any rendering happens.
SYNC_SKILLS: Path = DEFAULT_SYNC_ROOT / "skills"


class MissingSkill(Exception):
    """Raised when a skill listed in SECTIONS has no package under SYNC_SKILLS."""

    def __init__(self, skill: str, source: Path) -> None:
        super().__init__(f"Missing skill package: {source}")
        self.skill = skill
        self.source = source


def resolve_skills_root(sync_root: str | None, skills_root: str | None) -> Path:
    """Pick the skills master directory from CLI flags, environment, or default."""
    if skills_root:
        return Path(skills_root).expanduser().resolve()
    if sync_root:
        return (Path(sync_root).expanduser() / "skills").resolve()
    env_skills = os.environ.get("SYNC_SKILLS_ROOT")
    if env_skills:
        return Path(env_skills).expanduser().resolve()
    env_sync = os.environ.get("SYNC_ROOT")
    if env_sync:
        return (Path(env_sync).expanduser() / "skills").resolve()
    return (DEFAULT_SYNC_ROOT / "skills").resolve()


def delimiter(skill: str, relative_path: Path) -> str:
    stem = re.sub(r"[^A-Z0-9]+", "_", f"{skill}_{relative_path}".upper()).strip("_")
    digest = hashlib.sha256(str(relative_path).encode()).hexdigest()[:10].upper()
    return f"AGENT_LAZYPACK_{stem}_{digest}"


def source_files(source: Path):
    """Yield package files without traversing rebuildable dependency trees."""
    skipped = EXCLUDED_SKILL_FILES.get(source.name, set())
    for current, directories, filenames in os.walk(source):
        directories[:] = sorted(
            directory for directory in directories if directory not in EXCLUDED_SOURCE_DIRS
        )
        current_path = Path(current)
        for filename in sorted(filenames):
            if filename in EXCLUDED_SOURCE_FILES:
                continue
            if (current_path / filename).relative_to(source).as_posix() in skipped:
                continue
            yield current_path / filename


# Folders the backup leaves out: caches, rebuilt dependencies and a nested git history. They
# can be recreated and can be many times the size of the skill itself.
BACKUP_SKIPPED_DIRS = (".venv", "node_modules", ".git", "__pycache__", ".pytest_cache")
# Left out of the two lists printed after a reinstall. `local-examples/` is the person's own
# reference media: it is backed up, but it was never shipped, so listing it under "the old
# copy had these, the new one does not" would bury the files a person actually edited.
REPORT_IGNORED_DIRS = BACKUP_SKIPPED_DIRS + ("local-examples",)

# The install block is pasted into a terminal. An interactive zsh (the macOS default) treats
# a line starting with `#` as a command, so the first comment plus `set -e` would end the
# session before anything is installed. The whole script is therefore handed to bash as one
# quoted here-document: the pasting shell only reads text, bash runs it, and a failure ends
# that bash, not the person's terminal.
# One consequence: that bash reads its script from standard input. A command inside the block
# that reads standard input itself (`read`, `ssh`, `ffmpeg` without `-nostdin`, an installer
# asking a question) would swallow the following script lines as its answer instead of
# waiting for the keyboard. The generated lines contain no such command; hand-written lines
# inside a wrapped fence must give those commands `</dev/null` or read from `/dev/tty`.
# verify-lazypack-embeds.py prints a WARN for the common ones.
INSTALL_WRAPPER = "LAZYPACK_INSTALL_EOF"
WRAPPER_OPEN = re.compile(rf"^bash <<'({INSTALL_WRAPPER}(?:_\d+)?)'$")


def wrapper_delimiter(script: str) -> str:
    """A here-document word that is not a line of `script` (the embedded files are arbitrary
    text, so the plain word gets a number added until it is free)."""
    taken = {line.strip() for line in script.split("\n")}
    marker, number = INSTALL_WRAPPER, 1
    while marker in taken:
        number += 1
        marker = f"{INSTALL_WRAPPER}_{number}"
    return marker


def unwrap_install_script(script: str) -> str:
    """Undo wrap_install_script(); text that is not wrapped comes back unchanged."""
    lines = script.strip("\n").split("\n")
    opened = WRAPPER_OPEN.match(lines[0]) if len(lines) >= 2 else None
    if opened and lines[-1] == opened.group(1):
        return "\n".join(lines[1:-1])
    return script.strip("\n")


def wrap_install_script(script: str) -> str:
    """Hand `script` to bash as one quoted here-document (see INSTALL_WRAPPER)."""
    script = unwrap_install_script(script)
    marker = wrapper_delimiter(script)
    return f"bash <<'{marker}'\n{script}\n{marker}"


def shipped_names(skill: str, shipped: list[str] | None = None) -> list[str]:
    """Relative path of every file this version installs, read from the source package when
    not given. Files the Item downloads separately (EXCLUDED_SKILL_FILES) count as shipped."""
    if shipped is None:
        shipped = [path.relative_to(SYNC_SKILLS / skill).as_posix() for path in source_files(SYNC_SKILLS / skill)]
    return sorted(set(shipped) | EXCLUDED_SKILL_FILES.get(skill, set()))


def shipped_list_line(skill: str, shipped: list[str] | None = None) -> str:
    """One shell assignment (it spans several lines) holding shipped_names(), one per line."""
    quoted = "\n".join(name.replace("'", "'\\''") for name in shipped_names(skill, shipped))
    return f"lazypack_shipped='{quoted}'"


def root_guard(skill: str) -> list[str]:
    """Shell lines that refuse an install root the shell would rewrite.

    Every path in the block is the text {{SYNC_ROOT}} inside double quotes, so after a person
    fills the placeholder in, a `$`, backquote, double quote or backslash in their path is
    read by the shell: `pa$x th` installs into `pa th`. The value is read here once through a
    quoted here-document, which the shell leaves exactly as typed, and the block stops before
    the first path is used when it holds one of those characters. A leading `$HOME/` or
    `${HOME}/` is the one expansion people mean, and stays allowed. A leading `~` is refused
    too: inside double quotes it is not the home folder but a folder literally named `~`.

    A value that is not a full path is refused as well: the placeholder left as it is, a
    relative path, or one with a blank in front of the first `/`. Each of those would be
    created under whatever folder the terminal happens to be in and reported as installed.
    Only a first character of `/`, or a leading `$HOME/` or `${HOME}/`, passes; a pair of
    braces anywhere in the value means a placeholder is still unfilled. The brace pattern is
    written as two quoted single braces so that this line itself holds no placeholder mark.

    The message does not repeat the placeholder: a `"` in the filled-in value would then break
    this very line."""
    return [
        "IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true",
        "{{SYNC_ROOT}}",
        "LAZYPACK_ROOT_EOF",
        'case "$lazypack_root" in',
        "  '$HOME'/*|'${HOME}'/*) lazypack_root_rest=\"${lazypack_root#*/}\" ;;",
        '  *) lazypack_root_rest="$lazypack_root" ;;',
        'esac',
        'case "$lazypack_root_rest" in',
        "  *'$'*|*'`'*|*'\"'*|*'\\'*|'~'*)",
        f"    printf '%s\\n' \"{skill}：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root\" >&2",
        '    exit 1 ;;',
        'esac',
        'case "$lazypack_root" in',
        "  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;",
        "  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;",
        '  *) lazypack_root_full=0 ;;',
        'esac',
        'if [ "$lazypack_root_full" != 1 ]; then',
        f"  printf '%s\n' \"{skill}：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \\$HOME/）後重跑。目前填的是：$lazypack_root\" >&2",
        '  exit 1',
        'fi',
    ]


def link_guard(skill: str) -> list[str]:
    """Shell lines (run only when the skill folder exists) that stop the install when a file
    this version writes, or a folder above it inside the skill, is a symbolic link leading
    out of the skill folder.

    `cat > target` writes through a link into whatever it points at, while the backup holds
    the link itself, so that outside content would be replaced with no copy kept. A link that
    stays inside the skill folder is allowed: its real target is one of the files the backup
    walks. One that lands in a folder the backup leaves out (BACKUP_SKIPPED_DIRS), dangles,
    or loops is treated like one leading outside. Links on paths this version does not write
    are not looked at: the install never touches them.

    The loop sits inside `$( )`. macOS's own bash (3.2) cannot parse a `case` pattern there
    unless it opens with a parenthesis: it takes the pattern's `)` for the end of the
    substitution. Every pattern in these lines is therefore written `(pattern)`; the tests
    run each block with /bin/bash to keep it that way."""
    skipped = "|".join(f"*/{name}/*" for name in BACKUP_SKIPPED_DIRS)
    return [
        '  lazypack_real="$(cd -P "$lazypack_skill_dir" && pwd -P)"',
        '  lazypack_links="$(printf \'%s\\n\' "$lazypack_shipped" | while IFS= read -r lazypack_rel; do',
        '    lazypack_walk="$lazypack_skill_dir"',
        '    lazypack_left="$lazypack_rel"',
        '    while [ -n "$lazypack_left" ]; do',
        '      lazypack_walk="$lazypack_walk/${lazypack_left%%/*}"',
        '      case "$lazypack_left" in (*/*) lazypack_left="${lazypack_left#*/}" ;; (*) lazypack_left="" ;; esac',
        '      [ -L "$lazypack_walk" ] || continue',
        '      lazypack_at="$lazypack_walk"',
        '      lazypack_hops=0',
        '      while [ -L "$lazypack_at" ] && [ "$lazypack_hops" -lt 40 ]; do',
        '        lazypack_next="$(readlink "$lazypack_at" || true)"',
        '        case "$lazypack_next" in (/*) lazypack_at="$lazypack_next" ;; (*) lazypack_at="$(dirname "$lazypack_at")/$lazypack_next" ;; esac',
        '        lazypack_hops=$((lazypack_hops + 1))',
        '      done',
        '      lazypack_to=""',
        '      if [ -L "$lazypack_at" ]; then',
        '        lazypack_to=""',
        '      elif [ -d "$lazypack_at" ]; then',
        '        lazypack_to="$(cd -P "$lazypack_at" 2>/dev/null && pwd -P || true)"',
        '      else',
        '        lazypack_to="$(cd -P "$(dirname "$lazypack_at")" 2>/dev/null && printf \'%s/%s\' "$(pwd -P)" "$(basename "$lazypack_at")" || true)"',
        '      fi',
        '      case "$lazypack_to/" in',
        '        ("$lazypack_real"/*)',
        f'          case "/${{lazypack_to#"$lazypack_real"/}}/" in ({skipped}) ;; (*) continue ;; esac ;;',
        '      esac',
        '      printf \'  %s -> %s\\n\' "${lazypack_walk#"$lazypack_skill_dir"/}" "$(readlink "$lazypack_walk" || true)"',
        '      break',
        '    done',
        '  done | LC_ALL=C sort -u)"',
        '  if [ -n "$lazypack_links" ]; then',
        f'    printf \'%s\\n\' "{skill}：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2',
        '    exit 1',
        '  fi',
    ]


def backup_preamble(skill: str, shipped: list[str] | None = None) -> list[str]:
    """Shell lines that open one skill's install block: when the skill folder is already
    there, copy it to {{SYNC_ROOT}}/backups/<skill>.bak.<timestamp> before any file is
    overwritten. A first install (no folder yet) does nothing and prints nothing.

    - root_guard() runs first, link_guard() before the copy. Either one ends the block with
      a non-zero status and nothing written.
    - BACKUP_SKIPPED_DIRS are not copied.
    - File names are passed with a NUL between them (`find -print0`, `read -d ''`), so a
      name with a line break in it is one file here, not two names that do not exist.
    - Only content is copied: `cat` for files (plus the execute bit), a new link for a link,
      nothing for anything else (a FIFO, a socket, a device), which is named on stderr and
      skipped; reading one could block for ever. Owner, times and extended attributes are
      not carried over, because copying them fails on some cloud-drive folders and the
      backup would then never finish. `shipped` is the list backup_report() also uses.
    - When the newest finished backup of this skill already holds exactly what is installed
      now, it is used again instead of making another copy. Several Items ship the same
      skill, and a person usually runs them one after another.
    - When the copy fails (a file that cannot be read, a full disk), nothing is installed:
      the unfinished copy is renamed to <backup>.incomplete, one line says so, and the script
      ends with a non-zero status. Run through wrap_install_script() that ends bash only.

    The lines run in macOS's bash 3.2 and in zsh, under `set -e`. The timestamp is read once
    per skill block; the loop keeps a second run within the same second from writing into the
    first run's backup."""
    prune = " -o ".join(f"-name {name}" for name in BACKUP_SKIPPED_DIRS)
    same = " ".join(f"-x {name}" for name in BACKUP_SKIPPED_DIRS + (".DS_Store",))
    return [
        *root_guard(skill),
        f'lazypack_skill_dir="{{{{SYNC_ROOT}}}}/skills/{skill}"',
        'lazypack_backup=""',
        shipped_list_line(skill, shipped),
        'if [ -d "$lazypack_skill_dir" ]; then',
        *link_guard(skill),
        f'  lazypack_last="$(ls -d "{{{{SYNC_ROOT}}}}/backups/{skill}.bak."* 2>/dev/null | grep -v \'\\.incomplete$\' | LC_ALL=C sort | tail -n 1 || true)"',
        f'  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq {same} "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then',
        '    lazypack_backup="$lazypack_last"',
        '    touch "$lazypack_backup"',
        f'    printf \'%s\\n\' "{skill}：目前安裝的內容和上一份備份相同，沿用 ${{lazypack_backup}}，不再複製一份"',
        '  else',
        f'    lazypack_backup="{{{{SYNC_ROOT}}}}/backups/{skill}.bak.$(date +%Y%m%d-%H%M%S)"',
        '    while [ -e "$lazypack_backup" ] || [ -e "$lazypack_backup.incomplete" ]; do lazypack_backup="$lazypack_backup-1"; done',
        '    if ! mkdir -p "$lazypack_backup" || ! (',
        '      set -o pipefail',
        f'      (cd "$lazypack_skill_dir" && find . \\( {prune} \\) -prune -o -print0) | {{',
        '        lazypack_bad=0',
        "        while IFS= read -r -d '' lazypack_file; do",
        '          if [ -L "$lazypack_skill_dir/$lazypack_file" ]; then',
        '            ln -s "$(readlink "$lazypack_skill_dir/$lazypack_file")" "$lazypack_backup/$lazypack_file" || lazypack_bad=1',
        '          elif [ -d "$lazypack_skill_dir/$lazypack_file" ]; then',
        '            mkdir -p "$lazypack_backup/$lazypack_file" || lazypack_bad=1',
        '          elif [ -f "$lazypack_skill_dir/$lazypack_file" ]; then',
        '            cat "$lazypack_skill_dir/$lazypack_file" > "$lazypack_backup/$lazypack_file" || lazypack_bad=1',
        '            if [ -x "$lazypack_skill_dir/$lazypack_file" ]; then chmod +x "$lazypack_backup/$lazypack_file" 2>/dev/null || true; fi',
        '          else',
        f'            printf \'%s\\n\' "{skill}：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${{lazypack_file#./}}" >&2',
        '          fi',
        '        done',
        '        [ "$lazypack_bad" = 0 ]',
        '      }',
        '    ); then',
        '      if [ -d "$lazypack_backup" ]; then',
        '        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi',
        f'        printf \'%s\\n\' "{skill}：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${{lazypack_backup}}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2',
        '      else',
        f'        printf \'%s\\n\' "{skill}：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2',
        '      fi',
        '      exit 1',
        '    fi',
        '    touch "$lazypack_backup"',
        '  fi',
        'fi',
    ]


def backup_report(skill: str, shipped: list[str] | None = None) -> list[str]:
    """Shell lines that close one skill's install block: say where the backup is, which
    files now differ from the previous copy, and which files the previous copy had that
    this version no longer ships. Nothing is merged or deleted; the lists are for the
    person to carry their own edits over. `cmp`, `grep` and the loops never end the block
    under `set -e`: a difference is reported, not treated as a failure.

    The installer leaves old files in place, so "no longer shipped" cannot be read off the
    skill folder afterwards; the block carries the list in `lazypack_shipped`, which
    backup_preamble() sets (shipped_list_line()). `shipped` is kept so both halves take the
    same arguments; this half only reads the variable."""
    ignored = " ".join(f"-not -path '*/{name}/*'" for name in REPORT_IGNORED_DIRS)
    find = f'find "$lazypack_backup" -type f -not -name .DS_Store {ignored} | LC_ALL=C sort'
    strip = 'lazypack_rel="${lazypack_file#"$lazypack_backup"/}"'
    return [
        'if [ -n "$lazypack_backup" ]; then',
        f'  lazypack_changed="$({find} | while IFS= read -r lazypack_file; do',
        f'    {strip}',
        '    if [ -f "$lazypack_skill_dir/$lazypack_rel" ]; then',
        '      cmp -s "$lazypack_file" "$lazypack_skill_dir/$lazypack_rel" || printf \'  %s\\n\' "$lazypack_rel"',
        '    fi',
        '  done)"',
        f'  lazypack_removed="$({find} | while IFS= read -r lazypack_file; do',
        f'    {strip}',
        '    printf \'%s\\n\' "$lazypack_shipped" | grep -qxF -e "$lazypack_rel" || printf \'  %s\\n\' "$lazypack_rel"',
        '  done)"',
        f'  printf \'%s\\n\' "{skill}：重裝前的舊版已整份備份到 $lazypack_backup"',
        '  if [ -n "$lazypack_changed" ]; then',
        f'    printf \'%s\\n\' "{skill}：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"',
        '  fi',
        '  if [ -n "$lazypack_removed" ]; then',
        f'    printf \'%s\\n\' "{skill}：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"',
        '  fi',
        '  if [ -z "$lazypack_changed$lazypack_removed" ]; then',
        f'    printf \'%s\\n\' "{skill}：和舊版相比沒有內容不同或多出來的檔"',
        '  fi',
        'fi',
    ]


def heredoc_text(raw: bytes) -> str | None:
    """The file as text when a here-document can carry it byte for byte, else None (the
    caller then embeds it as base64, which is byte-exact for anything).

    None for: bytes that are not UTF-8; text holding a NUL, which bash drops from a
    here-document; and text holding a carriage return. Bash itself would pass a carriage
    return through, but the block is text in a Markdown page: a browser hands CRLF over as
    LF when the block is copied, and Python, git and editors normalise it on the way. Files
    that need their CRLF (`.bat`, `.cmd`: cmd.exe mis-parses labels in LF-only batch files;
    vendored licence texts) therefore stay exact only through base64."""
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if "\r" in content or "\x00" in content:
        return None
    return content


def trim_lines(target: str) -> list[str]:
    """Shell lines that take every trailing line break off the file just written. `$( )`
    drops them, `printf '%s'` adds none. Only used after a here-document whose source text
    ends without a line break, so the one line break removed is the one the here-document
    added. Two statements, so the file is read in full before it is opened for writing."""
    return [f'lazypack_body="$(cat "{target}")"', f'printf \'%s\' "$lazypack_body" > "{target}"']


def text_file_lines(target: str, marker: str, content: str) -> list[str]:
    """Shell lines that write `content` to `target` byte for byte (see heredoc_text()).

    A here-document writes its body plus exactly one line break, so:
    - text ending in one or more line breaks: the body is the text without its last line
      break (any further ones are blank lines of the body);
    - text ending without a line break: the body is the text, and trim_lines() takes the
      added line break off again;
    - an empty file: `: >`, no here-document at all.
    The file always starts with the same `cat > "<target>" <<'<marker>'` line, which
    check-lazypack-version-pins.py and verify-lazypack-embeds.py look for."""
    if content == "":
        return [f': > "{target}"']
    ends_with_break = content.endswith("\n")
    lines = [f'cat > "{target}" <<\'{marker}\'', content[:-1] if ends_with_break else content, marker]
    if not ends_with_break:
        lines.extend(trim_lines(target))
    return lines


def render_skill(skill: str) -> str:
    source = SYNC_SKILLS / skill
    if not (source / "SKILL.md").is_file():
        raise MissingSkill(skill, source)

    lines = [f"# ---- {skill} ----", *backup_preamble(skill), f'mkdir -p "{{{{SYNC_ROOT}}}}/skills/{skill}"']
    for path in source_files(source):
        relative = path.relative_to(source)
        raw = path.read_bytes()
        content = heredoc_text(raw)
        marker = delimiter(skill, relative)
        if content is not None and marker in content:
            raise ValueError(f"Generated delimiter occurs in {path}")
        target = f"{{{{SYNC_ROOT}}}}/skills/{skill}/{relative.as_posix()}"
        lines.extend([f"# {skill}/{relative.as_posix()}", f'mkdir -p "$(dirname "{target}")"'])
        if content is not None:
            lines.extend(text_file_lines(target, marker, content))
        else:
            encoded = "\n".join(textwrap.wrap(base64.b64encode(raw).decode("ascii"), 76))
            lines.extend(
                [
                    f'python3 - "{target}" <<\'{marker}\'',
                    "import base64",
                    "from pathlib import Path",
                    "import sys",
                    f'payload = """{encoded}"""',
                    "Path(sys.argv[1]).write_bytes(base64.b64decode(payload))",
                    marker,
                ]
            )
        if path.stat().st_mode & 0o111:
            lines.append(f'chmod +x "{target}"')
        lines.append("")
    lines.extend(backup_report(skill))
    lines.append(f'test -f "{{{{SYNC_ROOT}}}}/skills/{skill}/SKILL.md" && echo "{skill} installed for Codex, Claude, and AntiGravity"')
    return "\n".join(lines)


def build_embedded_section(path: Path, skills: list[str]) -> str:
    text = path.read_text(encoding="utf-8")
    start = "<!-- BEGIN EMBEDDED_SKILLS -->"
    end = "<!-- END EMBEDDED_SKILLS -->"
    if start not in text or end not in text:
        raise ValueError(f"Embedded markers missing in {path}")
    install_list = "、".join(f"`{skill}`" for skill in skills)
    body = "\n\n".join(render_skill(skill) for skill in skills)
    script = wrap_install_script(f"set -e\n\n{body}")
    script_first, script_last = script.split("\n", 1)[0], script.rsplit("\n", 1)[1]
    # An embedded file may itself hold a line of four or more backquotes (a Markdown sample).
    # In a rendered page that line would close a four-backquote fence early, and the copy
    # button would hand over a cut-off script. The fence is one longer than the longest run.
    longest = max((len(run) for run in re.findall(r"(?m)^[ \t]*(`{4,})", script)), default=3)
    fence = "`" * (longest + 1)
    section = f"""{start}

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：{install_list}。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{{{SYNC_ROOT}}}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `{script_first}` 到最後一行 `{script_last}` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{{{SYNC_ROOT}}}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{{{SYNC_ROOT}}}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{{{SYNC_ROOT}}}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

{fence}bash
{script}
{fence}

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

{end}"""
    before, remainder = text.split(start, 1)
    _, after = remainder.split(end, 1)
    return before + section + after


def build_one_skill_block(path: Path, skill: str) -> str:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"# ---- {re.escape(skill)} ----\n.*?test -f \"\{{\{{(?:CODEX_HOME|SYNC_ROOT)\}}\}}/skills/{re.escape(skill)}/SKILL\.md\" && echo \"{re.escape(skill)} installed(?: for Codex, Claude, and AntiGravity)?\"",
        re.DOTALL,
    )
    replacement = render_skill(skill)
    updated, count = pattern.subn(lambda _: replacement, text, count=1)
    if count != 1:
        raise ValueError(f"Expected one {skill} block in {path}, found {count}")
    return wrap_enclosing_fence(updated, f"# ---- {skill} ----")


FENCE = re.compile(r"^(`{3,})([\w-]*)\s*$")


def wrap_enclosing_fence(text: str, needle: str) -> str:
    """Wrap the body of the fenced code block that holds the line `needle` with
    wrap_install_script(). The text around a single block is written by hand (Item 09 puts
    its own heredocs before the skill), so the generator cannot rebuild that fence; it only
    makes sure the whole of it goes to bash.

    Raises ValueError when no backtick fence holding `needle` is found (a `~~~` fence, a
    fence that never closes, or a here-document inside it holding a line of four backticks
    that reads as the closing fence). Returning the text unchanged would leave an install
    block that ends the terminal session when pasted into zsh, with nothing said."""
    lines = text.split("\n")
    target = lines.index(needle)
    opened = None  # (line index, backtick run) of the fence being read
    for index, line in enumerate(lines):
        found = FENCE.match(line)
        if not found:
            continue
        if opened is None:
            opened = (index, found.group(1))
        elif not found.group(2) and len(found.group(1)) >= len(opened[1]):
            if opened[0] < target < index:
                body = wrap_install_script("\n".join(lines[opened[0] + 1:index]))
                return "\n".join(lines[:opened[0] + 1] + [body] + lines[index:])
            opened = None
    raise ValueError(f"The line {needle!r} is not inside a closed backtick code fence, so the install block "
                     "could not be wrapped for bash. Use a ``` or ```` fence around it, longer than any "
                     "backtick run inside it.")


# ---------------------------------------------------------------------------
# Script embedding for Antigravity LazyPack
# ---------------------------------------------------------------------------

# Found from the main checkout, so a non-dry run inside a worktree also updates the shared
# antigravity_installation copy, exactly as a run from the main checkout would.
ANTIGRAVITY_REPO = Path(
    os.environ.get("ANTIGRAVITY_REPO", MAIN_REPO.parent / "antigravity_installation")
).expanduser()
ANTIGRAVITY_LAZYPACK = ANTIGRAVITY_REPO / "200_Reference" / "lazy-pack"

LANG_MAP = {
    ".py": "python",
    ".sh": "bash",
    ".js": "javascript",
    ".ts": "typescript",
}


# ---------------------------------------------------------------------------
# Output handling
# ---------------------------------------------------------------------------


class Reporter:
    """Writes files, or in dry-run mode only reports what would change."""

    def __init__(self, dry_run: bool, show_diff: bool) -> None:
        self.dry_run = dry_run
        self.show_diff = show_diff
        self.identical: list[str] = []
        self.changed: list[str] = []
        self.skipped: list[str] = []

    def emit(self, path: Path, new_text: str, label: str) -> None:
        current = path.read_text(encoding="utf-8") if path.is_file() else ""
        if current == new_text:
            self.identical.append(label)
            print(f"IDENTICAL  {label}")
            return
        self.changed.append(label)
        verb = "WOULD WRITE" if self.dry_run else "WROTE"
        print(f"{verb} {label}")
        if self.show_diff:
            diff = difflib.unified_diff(
                current.splitlines(keepends=True),
                new_text.splitlines(keepends=True),
                fromfile=f"a/{path.name}",
                tofile=f"b/{path.name}",
            )
            sys.stdout.writelines(diff)
        if not self.dry_run:
            path.write_text(new_text, encoding="utf-8")

    def skip(self, label: str, reason: str) -> None:
        self.skipped.append(f"{label}: {reason}")
        print(f"SKIPPED    {label} ({reason})")

    def summary(self) -> int:
        print()
        print(
            f"summary: {len(self.identical)} identical, "
            f"{len(self.changed)} {'to change' if self.dry_run else 'changed'}, "
            f"{len(self.skipped)} skipped"
        )
        for entry in self.skipped:
            print(f"  skipped -> {entry}")
        return 1 if self.skipped else 0


SECTIONS = {
    "01-Codex-必裝-Skills-與-Plugins.md": ["pdf", "playwright"],
    "02-Codex-MCP-Essentials.md": ["heptabase-cli"],
    "05-第二大腦設定指南.md": ["secondbrain-research-digest"],
    "07-連接-NotebookLM.md": ["notebooklm-architecture", "presentation-workflow"],
    "10-專案初始化工作模式.md": ["project-init-sync", "startup-sync", "shutdown-sync"],
    "11-Codex-Skill-Creator-工作流.md": ["codex-skill-creator"],
    "12-外部工具整合工作流.md": ["tool-integration-workflow", "cli-anything"],
    "13-Brainstorm-規劃模式.md": ["brainstorm"],
    "14-Social-Cards-Skill-安裝.md": ["social-cards"],
    "15-Landing-Page-Skill-安裝.md": ["landing-page"],
    "16-Codex-全域-Skills-跨裝置同步.md": ["cross-device-sync"],
    "17-RightProblem-Coach-Skill-安裝.md": ["rightproblem-coach"],
    "18-Document-to-Markdown-Skill-安裝.md": ["doc-to-md"],
    "19-SOIL-HTML-Deck-Skill-安裝.md": ["soil-html-deck"],
    "20-SOIL-Image-Deck-Skill-安裝.md": ["soil-image-deck"],
    "21-SOIL-General-Deck-Skill-安裝.md": ["soil-general-deck"],
    "22-Image-Generator-Skill-安裝.md": ["image-generator"],
    "23-Visual-Note-Generator-Skill-安裝.md": ["visual-note-generator"],
    "24-Diary-Interview-Assistant-Skill-安裝.md": ["diary-interview-assistant"],
    "25-Gemini-Free-API-Skill-安裝.md": ["gemini-free-api"],
    # 2026-11-28: rebuilt on upstream's structure; the 11 former skills now live in hyperframes/references.
    "26-HyperFrames-Skill-安裝.md": [
        "video-tool-evaluation", "hyperframes", "hyperframes-cli", "hyperframes-registry",
        "remotion-to-hyperframes",
        # 2026-12-20: upstream's on-demand community skill, adapted (no events beacon, shared launcher).
        "agent-wrapped",
    ],
    "27-Video-Spec-Builder-Skill-安裝.md": [
        "video-tool-evaluation", "video-spec-builder",
    ],
    "28-Netlify-Deploy-Skill-安裝.md": ["netlify-deploy"],
    "29-Video-Processing-Automation-Skill-安裝.md": [
        "video-tool-evaluation", "video-processing-automation",
    ],
    "30-Video-Creation-Automation-Skill-安裝.md": [
        "video-tool-evaluation", "video-creation-automation",
    ],
    "31-YouTube-Transcript-Collector-Skill-安裝.md": ["youtube-transcript-collector"],
    "32-VoxCPM2-Voice-Cloner-Skill-安裝.md": ["voxcpm2-voice-cloner"],
    "33-Audio-to-Markdown-Skill-安裝.md": ["audio-to-md"],
    "36-Voice-Input-Normalization.md": ["voice-input-normalization"],
    "37-Voice-Reply-Skill-安裝.md": ["voice-reply"],
    "38-YAML-Image-Deck-Skill-安裝.md": ["yaml-image-deck"],
    "40-Engineering-Methods-Skill-Suite-安裝.md": [
        "engineering-methods",
        "code-review",
        "codebase-design",
        "diagnosing-bugs",
        "domain-modeling",
        "grill-with-docs",
        "implement",
        "implement-spec",
        "improve-codebase-architecture",
        "pr",
        "prototype",
        "research",
        "retro",
        "tdd",
        "to-spec",
        "to-tickets",
        "triage",
        "wayfinder",
        "wizard",
        "setup-engineering-methods",
        "grill-me",
        "grilling",
        "handoff",
        "teach",
        "to-questionnaire",
        "wait-what",
        "writing-for-agents",
    ],
    "41-Clasp-Apps-Script-Skill-安裝.md": ["clasp-setup"],
    "42-Speak-Human-TW-Skill-安裝.md": ["speak-human-tw"],
    "43-Visual-Prompt-Kit-Skill-安裝.md": ["visual-prompt-kit"],
    "44-Personal-Style-Loop-Skill-安裝.md": ["personal-style-loop"],
    "45-Agent-Dev-Coach-Skill-安裝.md": ["agent-dev-coach"],
    "47-Agent-Weekly-Review-Skill-安裝.md": ["agent-weekly-review"],
    "49-Deid-去識別化-Skill-安裝.md": ["deid"],
    "50-Local-AI-Short-Film-Skill-安裝.md": [
        "video-tool-evaluation", "local-ai-short-film",
    ],
    "51-Code-Animation-Video-Skill-安裝.md": [
        "video-tool-evaluation", "code-animation-video",
    ],
    "52-AI-Level-Check-Skill-安裝.md": ["ai-level-check"],
    "53-Media-Asset-Kit-Skill-安裝.md": [
        "video-tool-evaluation", "media-asset-kit",
    ],
    "54-Data-Review-Bridge-Skill-安裝.md": ["data-review-bridge"],
    "55-Report-Page-Skill-安裝.md": ["report-page"],
    "56-Personal-Wiki-Skill-安裝.md": ["personal-wiki"],
    "57-Stoic-Review-Skill-安裝.md": ["stoic-review"],
    "58-Weekly-Update-Check-Skill-安裝.md": ["weekly-update-check"],
    "59-SOIL-Motion-Deck-Skill-安裝.md": ["soil-motion-deck"],
    "60-Rap-Battle-Skill-安裝.md": ["rap-battle"],
    "61-Math-Concept-Page-Skill-安裝.md": ["math-concept-page"],
    "62-Math-Practice-Kit-Skill-安裝.md": ["math-practice-kit"],
    "63-AI-Study-Commander-Skill-安裝.md": ["ai-study-commander"],
    "64-Homework-Grader-Skill-安裝.md": ["homework-grader"],
    "65-Question-Bank-Builder-Skill-安裝.md": ["question-bank-builder"],
    "66-Mock-Exam-Builder-Skill-安裝.md": ["mock-exam-builder"],
    "67-Learning-Diagnosis-Skill-安裝.md": ["learning-diagnosis"],
    "68-Google-Flow-Video-Skill-安裝.md": [
        "video-tool-evaluation", "google-flow-video",
    ],
    "69-Muse-Video-Skill-安裝.md": [
        "video-tool-evaluation", "google-flow-video", "muse-video",
    ],
    "70-Motion-Craft-Skill-安裝.md": ["motion-craft"],
    "71-Reply-Drafter-Skill-安裝.md": ["reply-drafter"],
    # 72 is not a skill: its checker is an embedded script, see SCRIPT_ITEMS.
    "73-Admin-Docs-Skill-安裝.md": ["admin-docs"],
    "74-Watch-Patrol-Skill-安裝.md": ["watch-patrol"],
}

# Items that carry a script from this repo (not a skill) between EMBEDDED_SCRIPT markers.
# Script name in the marker -> path under 200_Reference/scripts/.
SCRIPT_ITEMS = {
    "34-Python-Tools-全域工具包安裝.md": {
        "install_python_tools.sh": "python-tools/install_python_tools.sh",
        "verify_python_tools.py": "python-tools/verify_python_tools.py",
    },
    # Item 46 carries a read-only checker for the Wrangler auth state.
    "46-Cloudflare-D1-OAuth-安裝.md": {"check_wrangler_auth.py": "cloudflare/check_wrangler_auth.py"},
    # Item 07 carries a read-only checker for the NotebookLM CLI, login files and MCP configs.
    "07-連接-NotebookLM.md": {"check_notebooklm.py": "notebooklm/check_notebooklm.py"},
    # Item 72 carries the read-only environment check a newcomer runs before anything else.
    "72-新手第零步-環境健檢.md": {"env_doctor.py": "env_doctor.py"},
}

SINGLE_BLOCKS = {
    "09-個人助手設定.md": "arry-assistant",
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sync-root",
        help=(
            "Shared sync root holding the skill master copies (its skills/ subdirectory "
            f"is used). Default: {DEFAULT_SYNC_ROOT}"
        ),
    )
    parser.add_argument(
        "--skills-root",
        help="Skills directory itself, bypassing --sync-root. Overrides SYNC_SKILLS_ROOT.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Render everything and report differences without writing any file.",
    )
    parser.add_argument(
        "--show-diff",
        action="store_true",
        help="Print a unified diff for every file that differs.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    global SYNC_SKILLS
    args = parse_args(argv)
    SYNC_SKILLS = resolve_skills_root(args.sync_root, args.skills_root)
    if not SYNC_SKILLS.is_dir():
        print(f"error: skills root not found: {SYNC_SKILLS}", file=sys.stderr)
        print(
            "hint: pass --sync-root <dir containing skills/> or set SYNC_ROOT.",
            file=sys.stderr,
        )
        return 2

    print(f"skills root: {SYNC_SKILLS}")
    print(f"lazypack:    {LAZYPACK}")
    print(f"mode:        {'dry-run' if args.dry_run else 'write'}")
    print()

    reporter = Reporter(args.dry_run, args.show_diff)

    for filename, skills in SECTIONS.items():
        path = LAZYPACK / filename
        if not path.is_file():
            reporter.skip(filename, "LazyPack file not found")
            continue
        try:
            new_text = build_embedded_section(path, skills)
        except MissingSkill as error:
            # Rendering a section without one of its skills would silently drop
            # install content from a published LazyPack item, so skip the whole
            # file and report it instead.
            reporter.skip(filename, f"no package for skill '{error.skill}' at {error.source}")
            continue
        reporter.emit(path, new_text, f"{filename}: {', '.join(skills)}")

    for filename, skill in SINGLE_BLOCKS.items():
        path = LAZYPACK / filename
        if not path.is_file():
            reporter.skip(filename, "LazyPack file not found")
            continue
        try:
            new_text = build_one_skill_block(path, skill)
        except MissingSkill as error:
            reporter.skip(filename, f"no package for skill '{error.skill}' at {error.source}")
            continue
        except ValueError as error:
            # No block, or no fence to wrap: say so and leave the file as it is.
            reporter.skip(filename, str(error))
            continue
        reporter.emit(path, new_text, f"{filename}: {skill}")

    for filename, scripts in SCRIPT_ITEMS.items():
        emit_embedded_scripts(
            reporter,
            LAZYPACK / filename,
            {name: REPO / "200_Reference" / "scripts" / relative for name, relative in scripts.items()},
        )

    ag_lazypack = ANTIGRAVITY_LAZYPACK / "01-antigravity-lazypack.md"
    ag_scripts = {
        "register_mcp.py": ANTIGRAVITY_REPO / "200_Reference" / "scripts" / "register_mcp.py",
        "setup.sh": ANTIGRAVITY_REPO / "200_Reference" / "scripts" / "setup.sh",
    }
    emit_embedded_scripts(reporter, ag_lazypack, ag_scripts)

    return reporter.summary()


def emit_embedded_scripts(
    reporter: Reporter, lazypack_file: Path, scripts: dict[str, Path]
) -> None:
    """Refresh every EMBEDDED_SCRIPT block in one LazyPack file, then emit once."""
    if not lazypack_file.is_file():
        reporter.skip(lazypack_file.name, "LazyPack file not found")
        return
    missing = [name for name, path in scripts.items() if not path.is_file()]
    if missing:
        reporter.skip(lazypack_file.name, f"source script not found: {', '.join(missing)}")
        return
    new_text = lazypack_file.read_text(encoding="utf-8")
    for script_name, script_path in scripts.items():
        new_text = _apply_script_block(new_text, script_name, script_path, lazypack_file)
    reporter.emit(lazypack_file, new_text, f"{lazypack_file.name}: {', '.join(scripts)}")


def _apply_script_block(
    text: str, script_name: str, script_path: Path, lazypack_file: Path
) -> str:
    start = f"<!-- BEGIN EMBEDDED_SCRIPT:{script_name} -->"
    end = f"<!-- END EMBEDDED_SCRIPT:{script_name} -->"
    if start not in text or end not in text:
        raise ValueError(f"Embedded script markers for {script_name} missing in {lazypack_file}")
    lang = LANG_MAP.get(script_path.suffix, "")
    content = script_path.read_text(encoding="utf-8").rstrip("\n")
    section = f"""{start}

```{lang}
{content}
```

{end}"""
    before, remainder = text.split(start, 1)
    _, after = remainder.split(end, 1)
    return before + section + after


if __name__ == "__main__":
    raise SystemExit(main())
