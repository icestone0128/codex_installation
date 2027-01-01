#!/usr/bin/env python3
"""驗證 LazyPack 內嵌的 skill 檔案是否與 codex_symlink 主版本逐字相同。

`sync-lazypack-embeds.py` 負責產生內嵌內容，整批驗證請用它的 `--dry-run`。這支是單一 Item
的細部檢查：手動同步某個 Item 的內嵌區塊之後，用它逐檔確認沒有漏檔或內容漂移。

delimiter 演算法與 `sync-lazypack-embeds.py` 的 `delimiter()` 相同，所以驗證通過就代表
generator 重跑會產生一致的結果。

「逐字相同」有兩處刻意不比（2027-01-01 實裝 2,158 檔時量到 31 檔雜湊不同，都屬這兩種）：
文字檔結尾的換行不比，裝出來的檔固定以一個換行結尾，主版本結尾是 0 個或 2 個換行的會差在這裡；
非批次檔的 CRLF 由產生器轉成 LF 後內嵌（理由寫在產生器裡）。`.bat`、`.cmd` 與二進位檔走 base64，
逐位元組比對。要拿安裝結果和主版本比雜湊時，先把這兩種差異排除。

另外確認該技能的安裝區塊帶有「已存在先備份、裝完列出差異」的前後段（文字直接取自
`sync-lazypack-embeds.py` 的 `backup_preamble()` 與 `backup_report()`）。少了任一段代表
內嵌還是舊格式，重跑安裝會直接覆寫，所以算不通過。

也確認整段安裝腳本包在產生器的 `bash <<'LAZYPACK_INSTALL_EOF'` … `LAZYPACK_INSTALL_EOF` 裡：
沒包的舊格式貼進互動式 zsh 會在第一行註解中斷，同樣算不通過。

包在那一層裡的腳本是從標準輸入讀進 bash 的，所以裡面不在 here-document 內文的 `read`、`ssh`、
`ffmpeg` 若沒有另外指定輸入來源，會把後面的腳本當成自己的輸入吃掉。看到這種行只印 WARN，
不影響結束碼（產生器自己的行都有指定來源；這是給手寫段落用的提醒）。

用法：
    python3 verify-lazypack-embeds.py --skill cross-device-sync \\
        --item 200_Reference/lazy-pack/16-Codex-全域-Skills-跨裝置同步.md
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

SKIP_FILES = {".DS_Store", ".gitkeep"}
# Keep in step with sync-lazypack-embeds.py: local-examples/ is never embedded.
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".git", "node_modules", ".venv", "local-examples"}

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


DEFAULT_SKILLS = main_checkout(REPO).parent.parent / "codex_symlink" / "skills"


def delimiter(skill: str, relative_path: str) -> str:
    stem = re.sub(r"[^A-Z0-9]+", "_", f"{skill}_{relative_path}".upper()).strip("_")
    digest = hashlib.sha256(relative_path.encode()).hexdigest()[:10].upper()
    return f"AGENT_LAZYPACK_{stem}_{digest}"


def backup_guard_missing(text: str, skill: str, skills_root: Path) -> list[str]:
    """Which of the generator's backup-before-overwrite parts are absent from the item text."""
    generator = Path(__file__).resolve().parent / "sync-lazypack-embeds.py"
    spec = importlib.util.spec_from_file_location("sync_lazypack_embeds", generator)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.SYNC_SKILLS = skills_root  # the closing part lists the files this version ships
    parts = {"備份前段": module.backup_preamble(skill), "差異清單後段": module.backup_report(skill)}
    missing = [name for name, lines in parts.items() if "\n".join(lines) not in text]
    if not inside_bash_wrapper(text, f"# ---- {skill} ----", module.WRAPPER_OPEN):
        missing.append("外層 bash 包裝（貼進互動式 zsh 時第一行註解就會中斷）")
    return missing


def inside_bash_wrapper(text: str, needle: str, opener: re.Pattern) -> bool:
    """True when the line `needle` sits between the generator's `bash <<'WORD'` line and the
    line that is exactly WORD, with no earlier WORD line closing the here-document first."""
    lines = text.split("\n")
    if needle not in lines:
        return False
    target = lines.index(needle)
    for index in range(target - 1, -1, -1):
        found = opener.match(lines[index])
        if found:
            word = found.group(1)
            return word not in lines[index + 1:target] and word in lines[target + 1:]
    return False


HEREDOC_OPEN = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
STDIN_READER = re.compile(r"^\s*(?:while\s+)?(?:IFS=\S*\s+)?(read|ssh|ffmpeg)\b")


def stdin_readers(text: str, needle: str, opener: re.Pattern) -> list[tuple[int, str]]:
    """(line number, command) for commands in the bash wrapper around `needle` that would
    read the rest of the script as their input. Here-document bodies are skipped: they are
    file content, not commands. A line that names its own input (`<`, `-nostdin`, `ssh -n`)
    is fine. Nothing is reported when the block is not wrapped."""
    lines = text.split("\n")
    if needle not in lines:
        return []
    target = lines.index(needle)
    start = next((index for index in range(target - 1, -1, -1) if opener.match(lines[index])), None)
    if start is None:
        return []
    word = opener.match(lines[start]).group(1)
    found, closing = [], None
    for index in range(start + 1, len(lines)):
        line = lines[index]
        if closing is not None:
            if line.strip("\t") == closing:
                closing = None
            continue
        if line == word:
            break
        hit = STDIN_READER.match(line)
        # The generator's own loops (their variables start with lazypack_) read from a pipe.
        if hit and "lazypack_" not in line and "<" not in line and "-nostdin" not in line and not re.search(r"\bssh\s+(?:-\S+\s+)*-\S*n", line):
            found.append((index + 1, hit.group(1)))
        opened = HEREDOC_OPEN.search(line)
        if opened:
            closing = opened.group(2)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--skill", required=True, help="Skill 名稱，例如 cross-device-sync。")
    parser.add_argument("--item", required=True,
                        help="LazyPack Item 路徑，可相對於 repo 根目錄。")
    parser.add_argument("--skills-root", default=str(DEFAULT_SKILLS),
                        help="主版本 skills 目錄。預設 codex_symlink/skills。")
    args = parser.parse_args()

    source = Path(args.skills_root).expanduser() / args.skill
    if not (source / "SKILL.md").is_file():
        print(f"ERROR 找不到 skill 主版本：{source}", file=sys.stderr)
        return 1
    item = Path(args.item).expanduser()
    if not item.is_absolute():
        item = REPO / item
    if not item.is_file():
        print(f"ERROR 找不到 LazyPack Item：{item}", file=sys.stderr)
        return 1

    text = item.read_text(encoding="utf-8")
    identical = differs = missing = 0

    # Same table as EXCLUDED_SKILL_FILES in sync-lazypack-embeds.py: downloaded at install time.
    skipped = {"social-cards": {f"assets/fonts/NotoSansTC-{w}.otf" for w in ("Regular", "Medium", "Bold", "Black")}}.get(args.skill, set())
    for current, directories, filenames in os.walk(source):
        directories[:] = sorted(d for d in directories if d not in SKIP_DIRS)
        for filename in sorted(filenames):
            if filename in SKIP_FILES:
                continue
            path = Path(current) / filename
            relative = path.relative_to(source).as_posix()
            if relative in skipped:
                continue
            marker = delimiter(args.skill, relative)
            head = f"cat > \"{{{{SYNC_ROOT}}}}/skills/{args.skill}/{relative}\" <<'{marker}'\n"
            start = text.find(head)
            if start < 0:
                # 二進位檔與 CRLF 批次檔以 base64 內嵌，逐位元組比對。
                b64_head = (f"python3 - \"{{{{SYNC_ROOT}}}}/skills/{args.skill}/{relative}\""
                            f" <<'{marker}'\n")
                b64_start = text.find(b64_head)
                if b64_start >= 0:
                    payload_start = text.find('payload = """', b64_start) + len('payload = """')
                    payload_end = text.find('"""', payload_start)
                    embedded = base64.b64decode("".join(text[payload_start:payload_end].split()))
                    if embedded == path.read_bytes():
                        identical += 1
                    else:
                        print(f"  DIFFERS  {relative}")
                        differs += 1
                    continue
                print(f"  MISSING  {relative}")
                missing += 1
                continue
            body_start = start + len(head)
            body_end = text.find(f"\n{marker}\n", body_start)
            try:
                expected = path.read_text(encoding="utf-8").rstrip("\n")
            except UnicodeDecodeError:
                continue  # 二進位檔以 base64 內嵌，不在本檢查範圍
            if text[body_start:body_end] == expected:
                identical += 1
            else:
                print(f"  DIFFERS  {relative}")
                differs += 1

    guard_missing = backup_guard_missing(text, args.skill, source.parent)
    for name in guard_missing:
        print(f"  NO BACKUP GUARD  {args.skill} 的安裝區塊少了{name}（請重跑 sync-lazypack-embeds.py）")
    generator_spec = importlib.util.spec_from_file_location(
        "sync_lazypack_embeds_words", Path(__file__).resolve().parent / "sync-lazypack-embeds.py")
    generator = importlib.util.module_from_spec(generator_spec)
    generator_spec.loader.exec_module(generator)
    for number, command in stdin_readers(text, f"# ---- {args.skill} ----", generator.WRAPPER_OPEN):
        print(f"  WARN  第 {number} 行的 {command} 會從標準輸入讀，而這段腳本本身就是從標準輸入餵給 bash 的："
              "它會把後面的腳本行當成輸入吃掉。請在那一行加上 </dev/null，或改從 /dev/tty 讀")
    print(f"IDENTICAL={identical}  DIFFERS={differs}  MISSING={missing}"
          f"  BACKUP_GUARD={'missing' if guard_missing else 'ok'}")
    return 0 if differs == 0 and missing == 0 and not guard_missing else 1


if __name__ == "__main__":
    sys.exit(main())
