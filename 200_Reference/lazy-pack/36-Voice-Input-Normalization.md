# 36 Voice Input Normalization

> 來源：`AGENT_SETUP_語音輸入文字正規化_跨Agent全域安裝.md`。本項只安裝 `voice-input-normalization`，用於把語音輸入文字正規化規則安全套用到支援的本機 AI Agent 全域設定。

## 用途

安裝 `voice-input-normalization` 全域 skill，並提供可重複執行的 installer：

- `--dry-run`：偵測 Codex、Claude Code、AntiGravity/Gemini、OpenCode 的設定位置，不寫入。
- `--apply`：建立備份後寫入受控 marker block 或專用 instruction 檔。
- `--remove --apply`：只移除受控區塊或專用規則檔，保留其他設定。
- OpenCode 會同步維護 `opencode.json` 的 `instructions` 陣列。

跨 Agent 全域設定規範不在本項獨立安裝；已併入 Item 16 `cross-device-sync` 的多 Agent 相容性與 global settings reference。

## 安裝位置

```text
{{SYNC_ROOT}}/skills/voice-input-normalization/
```

## 直接安裝

把本文文末「內建 Skill 完整安裝內容」整段複製執行。可先用環境變數指定安裝位置：

```bash
CODEX_HOME="${CODEX_HOME}" bash install-voice-input-normalization.sh
```

安裝後對 Codex、Claude、AntiGravity 分別開新對話或重載原生入口，讓 skill discovery 重新載入。

## 驗證安裝

```bash
test -f "{{SYNC_ROOT}}/skills/voice-input-normalization/SKILL.md"
test -f "{{SYNC_ROOT}}/skills/voice-input-normalization/references/normalization-rules.md"
test -x "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py"
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --dry-run
```

若安裝者有 Codex 內建 validator，可當作 Codex adapter 的額外驗證；Claude 與 AntiGravity 仍要各自做原生 discovery 測試：

```bash
python3 "{{CODEX_HOME}}/skills/.system/skill-creator/scripts/quick_validate.py" "{{SYNC_ROOT}}/skills/voice-input-normalization"
```

## 語音輸入正規化安裝方式

預設先 dry-run，不寫入任何 Agent 設定：

```bash
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --dry-run
```

確認後才套用：

```bash
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --apply
```

移除受控區塊或專用規則檔：

```bash
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --remove --apply
```

安全邊界：

- installer 只改使用者層級全域設定，不改專案設定。
- 修改既有檔案前會建立 timestamp backup。
- Codex / Claude / Gemini 使用 Markdown 受控區塊 upsert。
- OpenCode 使用獨立 instruction 檔與 `opencode.json` 的 `instructions` 陣列。
- 不修改模型、MCP、API key、登入憑證、cookies、tokens 或 provider 設定。
- 一般 ChatGPT 雲端聊天無法由本機檔案 installer 安裝，需使用者手動設定。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`voice-input-normalization`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- voice-input-normalization ----
mkdir -p "{{SYNC_ROOT}}/skills/voice-input-normalization"
# voice-input-normalization/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-input-normalization/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/voice-input-normalization/SKILL.md" <<'AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SKILL_MD_0E95F5A366'
---
name: voice-input-normalization
description: "Use to install, audit or package speech-to-text and voice-input rules across the agents."
metadata:
  short-description: Install speech-to-text correction rules
---

# Voice Input Normalization

Use this skill when the user wants AI agents to interpret speech-to-text mistakes safely, such as tool-name misrecognition, missing punctuation, homophones, or ambiguous file/path/command text.

## Safety Boundaries

- Only modify user-level global settings when the user explicitly asks for installation or removal.
- Never overwrite a full config file. Use controlled-block upsert or a dedicated rule file.
- Always create timestamped backups before changing existing files. Backups are plain copies with a fresh modification time, so an mtime-based retention cleanup does not delete them early. They land next to each changed file by default; pass `--backup-dir <folder>` to collect them elsewhere. On a machine with the shared assistant layer, use `--backup-dir "{{SYNC_ROOT}}/backups"`.
- Never write the shared rules master through an agent entry. Each target is resolved first; when it is a symlink whose real file is `core-rules.md`, or whose real file sits outside that agent's own home folder, the script reports `skipped` and leaves it alone. Adding the block to the shared rules file is a separate proposal the user approves and makes once in the master copy.
- Two entries that resolve to the same real file are handled once.
- Do not print full config files, tokens, cookies, OAuth credentials, API keys, or passwords.
- Do not change models, providers, MCP servers, connector permissions, login settings, or project-local files.
- If only one controlled-block marker is present, stop and report the malformed file.

## Standard Workflow

1. Read `references/normalization-rules.md`.
2. If the user asks to install or audit, run a dry-run first:

```bash
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --dry-run
```

3. Show the Codex, Claude, and AntiGravity targets plus any optional detected Agent surfaces. The dry-run prints each target's resolved real path; point out every `skipped` entry and why.
4. Apply only after the user confirms:

```bash
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --apply --backup-dir "{{SYNC_ROOT}}/backups"
```

Without the shared assistant layer, drop `--backup-dir` and the backups stay next to each file.

5. Verify marker counts and config syntax using the script output.
6. Tell the user which agents require restart or a fresh session.

## Supported Targets

- Codex: `{{CODEX_HOME}}/AGENTS.md`.
- Claude Code: `{{CLAUDE_HOME}}/rules/voice-input-normalization.md`.
- AntiGravity / Gemini: `{{GEMINI_HOME}}/GEMINI.md`.
- OpenCode: `{{HOME}}/.config/opencode/instructions/voice-input-normalization.md` and `{{HOME}}/.config/opencode/opencode.json` when OpenCode is detected.

The first three targets are always prepared, even when the matching app binary
is not installed yet, so a new machine remains future-ready.

## Verification

Run the tests before shipping changes to the script. They build a throwaway home folder and never touch the real one:

```bash
# needs pytest; on a machine with the shared Python tools use python-tools-python instead of python3
python3 -m pytest -q -p no:cacheprovider "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/test_install_voice_input_normalization.py"
```

For a manual check, use `--home <temporary folder>`; never test `--apply` against the real home.

## Uninstall

Use the same script with `--remove --apply`. It removes only the managed block and the OpenCode `instructions` entry, and preserves unrelated settings. A dedicated rule file (Claude's `rules/voice-input-normalization.md`, OpenCode's `instructions/voice-input-normalization.md`) that holds nothing else afterwards is moved to the Trash with the `trash` command; without that command the empty file stays and the result says so. Shared entry files such as `AGENTS.md` or `GEMINI.md` are never deleted. A missing `opencode.json` is reported as skipped, not created. A file whose markers are damaged or out of order, or that is not UTF-8, is reported as failed and left unchanged; a target that is already current is not rewritten or backed up again.

```bash
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --remove --apply
```
AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SKILL_MD_0E95F5A366

# voice-input-normalization/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-input-normalization/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/voice-input-normalization/agents/openai.yaml" <<'AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "Voice Input Normalization"
  short_description: "Install speech-to-text correction rules"
  default_prompt: "Use $voice-input-normalization to install voice input normalization rules."
AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_AGENTS_OPENAI_YAML_DEB9755D27

# voice-input-normalization/references/normalization-rules.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-input-normalization/references/normalization-rules.md")"
cat > "{{SYNC_ROOT}}/skills/voice-input-normalization/references/normalization-rules.md" <<'AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_REFERENCES_NORMALIZATION_RULES_MD_CC249321DA'
# Voice Input Normalization Rules

This reference adapts `AGENT_SETUP_語音輸入文字正規化_跨Agent全域安裝.md` into shared Codex, Claude, and AntiGravity instructions.

## Managed Block

Installers must preserve the begin/end markers.

```markdown
<!-- BEGIN:SENSEBAR_VOICE_INPUT_NORMALIZATION_V1 -->
## 語音輸入文字正規化

使用者可能以語音輸入，文字中可能出現同音錯字、詞界切分錯誤、標點遺失、英文工具名稱音譯，以及路徑或指令辨識錯誤。

- 先依對話上下文理解使用者最合理的原意，不要逐字死讀。
- 明顯且不影響實際行動的小錯字，直接理解並繼續，不要逐項糾正或打斷使用者。
- 工具名稱可能被音譯或誤辨識。例如在 AI Agent 情境中，`Call Desk` 可能是 `Codex`、`Cloud Code` 可能是 `Claude Code`、`scheme` 可能是 `Skill`。這些只是語境提示，不得在所有情況下強制替換。
- 如果模糊內容會影響實際行動，例如人名、檔名、路徑、指令、工具名稱、數字、日期、金額或核心需求，而且無法從上下文可靠判斷，先用一句話確認理解，再執行。
- 不要默默把關鍵資訊改成猜測版本後直接執行。
- 不要捏造使用者沒有說過的數值、路徑、日期、名稱或授權。
- 回覆時使用自然、修正後的語意即可；除非使用者詢問，否則不必列出所有辨識錯字。
<!-- END:SENSEBAR_VOICE_INPUT_NORMALIZATION_V1 -->
```

## Upsert Rules

1. Resolve the target to its real file first. If it is reached through a symlink and the real file is the shared rules master (`core-rules.md`) or lies outside that agent's own home folder, do not write it: report `skipped` and suggest adding the block to the master copy as a separate, user-approved proposal.
2. If two targets resolve to the same real file, process it once.
3. If the target Markdown file does not exist, create it with UTF-8.
4. If the target exists, back it up before modifying it with a plain copy that gets a fresh modification time (not a metadata-preserving copy). The default location is beside the file; `--backup-dir` moves it.
5. If both markers exist exactly once, replace only the managed block.
6. If neither marker exists, append the block after one blank line.
7. If only one marker exists or marker counts are greater than one, stop and report the file as malformed.
8. Verify each marker appears exactly once after writing.

## Interpretation Rules

- Treat obvious low-risk speech-to-text mistakes as context, not as user errors to lecture about.
- Confirm before acting on ambiguous names, dates, commands, paths, file names, tool names, money, quantities, destructive operations, or authorization.
- Do not silently convert critical information into guessed values.
- Keep corrected responses natural; do not list every possible transcription mistake unless asked.

## Target Notes

- Codex may use `{{CODEX_HOME}}/AGENTS.md`; this can be a symlink to a portable global rules file, and AntiGravity's `GEMINI.md` can point to the same file. The installer skips such links instead of editing the shared file through them.
- Claude Code should prefer a dedicated `{{HOME}}/.claude/rules/voice-input-normalization.md` rule file when supported.
- Gemini / AntiGravity can use `{{HOME}}/.gemini/GEMINI.md`.
- OpenCode uses a dedicated instruction file plus a JSON `instructions` entry.
AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_REFERENCES_NORMALIZATION_RULES_MD_CC249321DA

# voice-input-normalization/scripts/install_voice_input_normalization.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py")"
cat > "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" <<'AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SCRIPTS_INSTALL_VOICE_INPUT_NORMALIZATION_PY_B97D5B4209'
#!/usr/bin/env python3
from __future__ import annotations

# Standard library only, so it runs on a fresh machine before any setup.
import argparse
import json
import shutil
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


BEGIN = "<!-- BEGIN:SENSEBAR_VOICE_INPUT_NORMALIZATION_V1 -->"
END = "<!-- END:SENSEBAR_VOICE_INPUT_NORMALIZATION_V1 -->"
BLOCK = """<!-- BEGIN:SENSEBAR_VOICE_INPUT_NORMALIZATION_V1 -->
## 語音輸入文字正規化

使用者可能以語音輸入，文字中可能出現同音錯字、詞界切分錯誤、標點遺失、英文工具名稱音譯，以及路徑或指令辨識錯誤。

- 先依對話上下文理解使用者最合理的原意，不要逐字死讀。
- 明顯且不影響實際行動的小錯字，直接理解並繼續，不要逐項糾正或打斷使用者。
- 工具名稱可能被音譯或誤辨識。例如在 AI Agent 情境中，`Call Desk` 可能是 `Codex`、`Cloud Code` 可能是 `Claude Code`、`scheme` 可能是 `Skill`。這些只是語境提示，不得在所有情況下強制替換。
- 如果模糊內容會影響實際行動，例如人名、檔名、路徑、指令、工具名稱、數字、日期、金額或核心需求，而且無法從上下文可靠判斷，先用一句話確認理解，再執行。
- 不要默默把關鍵資訊改成猜測版本後直接執行。
- 不要捏造使用者沒有說過的數值、路徑、日期、名稱或授權。
- 回覆時使用自然、修正後的語意即可；除非使用者詢問，否則不必列出所有辨識錯字。
<!-- END:SENSEBAR_VOICE_INPUT_NORMALIZATION_V1 -->
"""


@dataclass
class Result:
    agent: str
    status: str
    target: str
    real: str
    verification: str
    restart: str


def command_exists(name: str) -> bool:
    return shutil.which(name) is not None


def find_trash() -> str | None:
    """Path of the `trash` command (macOS ships /usr/bin/trash), or None."""
    return shutil.which("trash")


# Files that hold nothing but this rule. When --remove empties one, it goes to the
# Trash instead of staying behind as an empty file; shared entry files are kept.
DEDICATED_NAME = "voice-input-normalization.md"


def read_text(path: Path) -> tuple[str | None, str]:
    """Return (text, error). A missing file reads as empty text."""
    if not path.exists():
        return "", ""
    try:
        return path.read_text(encoding="utf-8"), ""
    except UnicodeDecodeError:
        return None, f"{path} is not UTF-8 text; not changed"
    except OSError as exc:
        return None, f"cannot read {path}: {exc}"


def backup_file(path: Path, backup_dir: Path | None = None) -> str:
    """Copy an existing file before it is changed.

    shutil.copy (not copy2) gives the backup a fresh modification time, so a
    retention cleanup that looks at mtime keeps it for the full period.
    """
    if not path.exists():
        return "new file"
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    if backup_dir is None:
        backup = path.with_name(f"{path.name}.bak-{stamp}")
    else:
        backup_dir.mkdir(parents=True, exist_ok=True)
        backup = backup_dir / f"{path.name}.bak.{stamp}"
    base, n = backup, 1
    while backup.exists():
        backup = base.with_name(f"{base.name}.{n}")
        n += 1
    shutil.copy(path, backup)
    return str(backup)


SHARED_RULES_NAME = "core-rules.md"


def resolve_target(path: Path, agent_home: Path) -> tuple[Path, bool, str]:
    """Return (real path, writable, reason).

    A target reached through a symlink (the file itself or a folder between it
    and the agent home) is not written when it lands on the shared rules master
    file or outside that agent's own home: writing there would silently change
    a file every agent shares.
    """
    real = path.resolve()
    linked = path.is_symlink()
    p = path.parent
    while not linked:
        linked = p.is_symlink()
        if p == agent_home or p == p.parent:
            break
        p = p.parent
    if not linked:
        return real, True, ""
    home_real = agent_home.resolve()
    outside = real != home_real and home_real not in real.parents
    if real.name == SHARED_RULES_NAME:
        return real, False, (
            f"symlink to the shared rules master file {real}; not written. "
            "這是共用主規則檔，請把這段規則以提案方式加進主版本"
        )
    if outside:
        return real, False, (
            f"symlink resolves outside {agent_home} to {real}; not written. "
            "這可能是共用主規則檔，請把這段規則以提案方式加進主版本"
        )
    return real, True, ""


def upsert_markdown(path: Path, *, apply: bool, remove: bool, backup_dir: Path | None = None) -> tuple[str, str]:
    old, error = read_text(path)
    if old is None:
        return "failed", error
    begin_count = old.count(BEGIN)
    end_count = old.count(END)
    if begin_count != end_count or begin_count > 1:
        return "failed", f"malformed markers begin={begin_count} end={end_count}"
    if begin_count == 1 and old.index(END) < old.index(BEGIN):
        return "failed", "malformed markers: END comes before BEGIN (wrong order); not changed"

    if remove:
        if begin_count == 0:
            return "skipped", "managed block absent"
        start = old.index(BEGIN)
        end = old.index(END) + len(END)
        new = (old[:start] + old[end:]).rstrip() + "\n"
    elif begin_count == 1:
        start = old.index(BEGIN)
        end = old.index(END) + len(END)
        new = old[:start] + BLOCK.rstrip() + old[end:]
    else:
        sep = "\n\n" if old.strip() else ""
        new = old.rstrip() + sep + BLOCK

    drop_file = remove and not new.strip() and path.name == DEDICATED_NAME
    if not apply:
        if new == old:
            return "dry-run", "already current"
        return "dry-run", "would move the emptied rule file to the Trash" if drop_file else "would update"
    if new == old:
        return "unchanged", "already current; not rewritten"

    path.parent.mkdir(parents=True, exist_ok=True)
    backup = backup_file(path, backup_dir)
    path.write_text(new, encoding="utf-8")
    check = path.read_text(encoding="utf-8")
    ok = check.count(BEGIN) == (0 if remove else 1) and check.count(END) == (0 if remove else 1)
    detail = f"backup={backup}; marker check={'ok' if ok else 'failed'}"
    if ok and drop_file:
        detail += "; " + trash_file(path)
    return ("updated" if ok else "failed"), detail


def trash_file(path: Path) -> str:
    """Move an emptied dedicated rule file to the Trash; keep it when that is not possible."""
    exe = find_trash()
    if not exe:
        return "no `trash` command found, kept the empty file"
    try:
        done = subprocess.run([exe, str(path)], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"`trash` did not run ({exc}), kept the empty file"
    if done.returncode != 0 or path.exists():
        msg = (done.stderr or done.stdout).strip()[:120]
        return f"`trash` exit {done.returncode} {msg}, kept the empty file".rstrip()
    return "emptied rule file moved to the Trash"


def update_opencode_config(config: Path, instruction_rel: str, *, apply: bool, remove: bool, backup_dir: Path | None = None) -> tuple[str, str]:
    if not config.exists():
        if remove:
            return "skipped", "opencode.json absent; nothing to remove"
        data = {}
        old = ""
    else:
        old, error = read_text(config)
        if old is None:
            return "failed", error
        try:
            data = json.loads(old or "{}")
        except json.JSONDecodeError as exc:
            return "failed", f"invalid JSON: {exc}"
        if not isinstance(data, dict):
            return "failed", f"top-level JSON is not an object ({type(data).__name__}); not changed"
    instructions = data.get("instructions", [])
    if not isinstance(instructions, list):
        return "failed", "top-level instructions is not an array"
    # Compare entries, not text: re-serialising alone would rewrite an untouched file.
    if remove and instruction_rel not in instructions:
        return ("dry-run" if not apply else "skipped"), "instruction absent; nothing to remove"
    if not remove and instructions.count(instruction_rel) == 1:
        return ("dry-run" if not apply else "unchanged"), "already current; not rewritten"
    if remove:
        new_instructions = [x for x in instructions if x != instruction_rel]
    else:
        new_instructions = [x for x in instructions if x != instruction_rel] + [instruction_rel]
    data["instructions"] = new_instructions
    new = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if not apply:
        return "dry-run", "would update opencode.json"
    config.parent.mkdir(parents=True, exist_ok=True)
    backup = backup_file(config, backup_dir)
    config.write_text(new, encoding="utf-8")
    json.loads(config.read_text(encoding="utf-8"))
    count = data["instructions"].count(instruction_rel)
    expected = 0 if remove else 1
    return ("updated" if count == expected else "failed"), f"backup={backup}; instruction count={count}"


def combine_status(md_status: str, cfg_status: str, apply: bool) -> str:
    both = {md_status, cfg_status}
    if "failed" in both:
        return "failed"
    if not apply:
        return "dry-run"
    if "updated" in both:
        return "updated"
    return "skipped" if both == {"skipped"} else "unchanged"


def detect_targets(home: Path) -> list[tuple[str, Path, str, Path]]:
    """Return (agent, target file, restart note, agent home) tuples."""
    targets: list[tuple[str, Path, str, Path]] = [
        ("ChatGPT Codex", home / ".codex" / "AGENTS.md", "fresh Codex session required", home / ".codex"),
        ("Claude Code", home / ".claude" / "rules" / "voice-input-normalization.md", "restart or fresh Claude session required", home / ".claude"),
        ("AntiGravity/Gemini", home / ".gemini" / "GEMINI.md", "restart or fresh Gemini/AntiGravity session required", home / ".gemini"),
    ]
    if (home / ".config" / "opencode").exists() or command_exists("opencode"):
        targets.append(("OpenCode", home / ".config" / "opencode" / "instructions" / "voice-input-normalization.md", "restart or fresh OpenCode session required", home / ".config" / "opencode"))
    return targets


def run(home: Path, *, apply: bool, remove: bool, backup_dir: Path | None = None) -> list[Result]:
    results: list[Result] = []
    seen: dict[Path, str] = {}
    for agent, target, restart, agent_home in detect_targets(home):
        real, writable, reason = resolve_target(target, agent_home)
        if not writable:
            results.append(Result(agent, "skipped", str(target), str(real), reason, restart))
            continue
        if real in seen:
            results.append(Result(agent, "skipped", str(target), str(real), f"same file as {seen[real]}; handled once", restart))
            continue
        seen[real] = agent
        if agent == "OpenCode":
            status, detail = upsert_markdown(target, apply=apply, remove=remove, backup_dir=backup_dir)
            config = agent_home / "opencode.json"
            cfg_real, cfg_ok, cfg_reason = resolve_target(config, agent_home)
            if not cfg_ok:
                cfg_status, cfg_detail = "failed", cfg_reason
            else:
                cfg_status, cfg_detail = update_opencode_config(
                    config,
                    "./instructions/voice-input-normalization.md",
                    apply=apply,
                    remove=remove,
                    backup_dir=backup_dir,
                )
            combined_status = combine_status(status, cfg_status, apply)
            results.append(Result(agent, combined_status, f"{target}; {config}", f"{real}; {cfg_real}", f"{detail}; {cfg_detail}", restart))
        else:
            status, detail = upsert_markdown(target, apply=apply, remove=remove, backup_dir=backup_dir)
            results.append(Result(agent, status, str(target), str(real), detail, restart))
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install voice input normalization for Codex, Claude, and AntiGravity, plus optional detected agents.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Preview detected targets, their resolved real paths and intended changes.")
    mode.add_argument("--apply", action="store_true", help="Apply changes with backups.")
    parser.add_argument("--remove", action="store_true", help="Remove managed blocks/files instead of installing them.")
    parser.add_argument("--home", default=str(Path.home()), help="Override home directory for testing.")
    parser.add_argument("--backup-dir", default=None, help="Folder for backups (default: next to each changed file).")
    args = parser.parse_args(argv)
    apply = bool(args.apply)

    home = Path(args.home).expanduser()
    backup_dir = Path(args.backup_dir).expanduser() if args.backup_dir else None
    results = run(home, apply=apply, remove=args.remove, backup_dir=backup_dir)
    if not results:
        print("No AI agent targets available.")
        return 0

    print("語音輸入文字正規化：跨 Agent 安裝結果")
    for item in results:
        print(f"\n[{item.status}] {item.agent}")
        print(f"- 設定檔：{item.target}")
        print(f"- 實際路徑：{item.real}")
        print(f"- 驗證：{item.verification}")
        print(f"- 重啟：{item.restart}")

    return 1 if any(r.status == "failed" for r in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SCRIPTS_INSTALL_VOICE_INPUT_NORMALIZATION_PY_B97D5B4209
chmod +x "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py"

# voice-input-normalization/scripts/test_install_voice_input_normalization.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/test_install_voice_input_normalization.py")"
cat > "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/test_install_voice_input_normalization.py" <<'AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SCRIPTS_TEST_INSTALL_VOICE_INPUT_NORMALIZATION_PY_BF07CDF961'
"""Tests for install_voice_input_normalization.py, run against a throwaway home folder.

    python3 -m pytest -q -p no:cacheprovider test_install_voice_input_normalization.py
"""
from __future__ import annotations

import importlib.util
import os
import sys
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("installer", HERE / "install_voice_input_normalization.py")
installer = importlib.util.module_from_spec(spec)
sys.modules["installer"] = installer
spec.loader.exec_module(installer)


@pytest.fixture(autouse=True)
def no_opencode(monkeypatch):
    # Keep the target list fixed no matter what is installed on the test machine.
    monkeypatch.setattr(installer, "command_exists", lambda name: False)


def make_home(tmp_path: Path) -> Path:
    home = tmp_path / "home"
    for d in (".codex", ".claude", ".gemini"):
        (home / d).mkdir(parents=True)
    return home


def by_agent(results):
    return {r.agent: r for r in results}


def test_symlink_to_core_rules_is_skipped(tmp_path):
    home = make_home(tmp_path)
    shared = tmp_path / "sync" / "core-rules.md"
    shared.parent.mkdir()
    shared.write_text("# shared rules\n", encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(shared)
    (home / ".gemini" / "GEMINI.md").symlink_to(shared)

    dry = by_agent(installer.run(home, apply=False, remove=False))
    assert dry["ChatGPT Codex"].status == "skipped"
    assert dry["ChatGPT Codex"].real == str(shared.resolve())
    assert "共用主規則檔" in dry["ChatGPT Codex"].verification

    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["ChatGPT Codex"].status == "skipped"
    assert res["AntiGravity/Gemini"].status == "skipped"
    assert res["Claude Code"].status == "updated"
    assert shared.read_text(encoding="utf-8") == "# shared rules\n"
    assert not list(shared.parent.glob("*.bak*"))


def test_symlink_outside_agent_home_is_skipped(tmp_path):
    home = make_home(tmp_path)
    other = tmp_path / "elsewhere" / "AGENTS.md"
    other.parent.mkdir()
    other.write_text("x\n", encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(other)
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["ChatGPT Codex"].status == "skipped"
    assert other.read_text(encoding="utf-8") == "x\n"


def test_two_entries_same_real_file(tmp_path):
    # V24: both entries must pass the "inside the agent home" rule so that only the
    # same-file check can stop the second write. ~/.gemini is a symlink to ~/.codex and
    # AGENTS.md links to GEMINI.md, so both targets resolve to one file inside that home.
    home = tmp_path / "home"
    (home / ".codex").mkdir(parents=True)
    (home / ".claude").mkdir()
    (home / ".gemini").symlink_to(home / ".codex")
    real = home / ".codex" / "GEMINI.md"
    real.write_text("# shared inside home\n", encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(real)
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["ChatGPT Codex"].status == "updated"
    assert res["AntiGravity/Gemini"].status == "skipped"
    assert "handled once" in res["AntiGravity/Gemini"].verification
    assert res["ChatGPT Codex"].real == res["AntiGravity/Gemini"].real == str(real.resolve())
    assert real.read_text(encoding="utf-8").count(installer.BEGIN) == 1


def test_two_entries_outside_home_are_both_skipped(tmp_path):
    # Codex and Gemini both link to one portable rules file outside both homes.
    home = make_home(tmp_path)
    shared = tmp_path / "portable" / "rules.md"
    shared.parent.mkdir()
    shared.write_text("# portable\n", encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(shared)
    (home / ".gemini" / "GEMINI.md").symlink_to(shared)
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["ChatGPT Codex"].status == "skipped"
    assert res["AntiGravity/Gemini"].status == "skipped"
    assert "outside" in res["AntiGravity/Gemini"].verification
    assert shared.read_text(encoding="utf-8") == "# portable\n"


def test_link_inside_agent_home_is_written(tmp_path):
    home = make_home(tmp_path)
    real = home / ".codex" / "rules" / "main.md"
    real.parent.mkdir()
    real.write_text("# codex\n", encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(real)
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["ChatGPT Codex"].status == "updated"
    assert real.read_text(encoding="utf-8").count(installer.BEGIN) == 1
    assert (home / ".codex" / "AGENTS.md").is_symlink()


def test_dedupe_when_agent_home_is_shared(tmp_path, monkeypatch):
    home = make_home(tmp_path)
    target = home / ".codex" / "AGENTS.md"
    target.write_text("# codex\n", encoding="utf-8")
    orig = installer.detect_targets

    def doubled(h):
        items = orig(h)
        return items + [("Codex copy", target, "-", h / ".codex")]

    monkeypatch.setattr(installer, "detect_targets", doubled)
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["ChatGPT Codex"].status == "updated"
    assert res["Codex copy"].status == "skipped"
    assert "handled once" in res["Codex copy"].verification
    assert target.read_text(encoding="utf-8").count(installer.BEGIN) == 1


def test_regular_files_updated_with_fresh_mtime_backup(tmp_path):
    home = make_home(tmp_path)
    target = home / ".codex" / "AGENTS.md"
    target.write_text("# codex\n", encoding="utf-8")
    old = time.time() - 30 * 86400
    os.utime(target, (old, old))
    backups = tmp_path / "backups"

    res = by_agent(installer.run(home, apply=True, remove=False, backup_dir=backups))
    assert res["ChatGPT Codex"].status == "updated"
    assert res["ChatGPT Codex"].real == str(target.resolve())
    made = list(backups.glob("AGENTS.md.bak.*"))
    assert len(made) == 1
    assert made[0].read_text(encoding="utf-8") == "# codex\n"
    assert made[0].stat().st_mtime > old + 86400
    assert not list(target.parent.glob("*.bak*"))

    # Running again keeps exactly one managed block; remove takes it out.
    installer.run(home, apply=True, remove=False, backup_dir=backups)
    assert target.read_text(encoding="utf-8").count(installer.BEGIN) == 1
    res = by_agent(installer.run(home, apply=True, remove=True, backup_dir=backups))
    assert res["ChatGPT Codex"].status == "updated"
    assert installer.BEGIN not in target.read_text(encoding="utf-8")


def test_default_backup_stays_next_to_file(tmp_path):
    home = make_home(tmp_path)
    target = home / ".gemini" / "GEMINI.md"
    target.write_text("# g\n", encoding="utf-8")
    installer.run(home, apply=True, remove=False)
    assert len(list(target.parent.glob("GEMINI.md.bak-*"))) == 1


def test_cli_dry_run_prints_real_path(tmp_path, capsys):
    home = make_home(tmp_path)
    shared = tmp_path / "core-rules.md"
    shared.write_text("r\n", encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(shared)
    code = installer.main(["--dry-run", "--home", str(home)])
    out = capsys.readouterr().out
    assert code == 0
    assert f"實際路徑：{shared.resolve()}" in out
    assert "[skipped] ChatGPT Codex" in out


def opencode_home(tmp_path: Path) -> Path:
    home = make_home(tmp_path)
    (home / ".config" / "opencode").mkdir(parents=True)
    return home


def test_end_before_begin_fails_without_writing(tmp_path):
    # V4: END then BEGIN passed the count check and the write added a second BEGIN.
    home = make_home(tmp_path)
    target = home / ".codex" / "AGENTS.md"
    text = f"# codex\n{installer.END}\nmiddle\n{installer.BEGIN}\n"
    target.write_text(text, encoding="utf-8")
    for apply in (False, True):
        res = by_agent(installer.run(home, apply=apply, remove=False))
        assert res["ChatGPT Codex"].status == "failed"
        assert "order" in res["ChatGPT Codex"].verification
    res = by_agent(installer.run(home, apply=True, remove=True))
    assert res["ChatGPT Codex"].status == "failed"
    assert target.read_text(encoding="utf-8") == text
    assert not list(target.parent.glob("*.bak*"))


def test_already_current_is_not_rewritten(tmp_path):
    # V12: a second install rewrote the file and made another backup.
    home = make_home(tmp_path)
    backups = tmp_path / "backups"
    installer.run(home, apply=True, remove=False, backup_dir=backups)
    target = home / ".codex" / "AGENTS.md"
    old = time.time() - 3600
    os.utime(target, (old, old))
    made = len(list(backups.iterdir())) if backups.exists() else 0
    res = by_agent(installer.run(home, apply=True, remove=False, backup_dir=backups))
    assert res["ChatGPT Codex"].status == "unchanged"
    assert "already current" in res["ChatGPT Codex"].verification
    assert target.stat().st_mtime == old
    assert (len(list(backups.iterdir())) if backups.exists() else 0) == made


@pytest.fixture
def fake_trash(tmp_path, monkeypatch):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    bin_trash = tmp_path / "trash-can"
    bin_trash.mkdir()
    script = bin_dir / "trash"
    script.write_text(f'#!/bin/sh\nmv "$1" "{bin_trash}/"\n', encoding="utf-8")
    script.chmod(0o755)
    monkeypatch.setattr(installer, "find_trash", lambda: str(script))
    return bin_trash


def test_remove_moves_empty_dedicated_rule_file_to_trash(tmp_path, fake_trash):
    # V9: --remove left a 1-byte file behind for Claude's dedicated rules file.
    home = make_home(tmp_path)
    installer.run(home, apply=True, remove=False)
    rule = home / ".claude" / "rules" / "voice-input-normalization.md"
    assert rule.exists()
    res = by_agent(installer.run(home, apply=True, remove=True))
    assert res["Claude Code"].status == "updated"
    assert "Trash" in res["Claude Code"].verification
    assert not rule.exists()
    assert (fake_trash / rule.name).exists()
    # Shared entry files that become empty are kept: they are not ours to delete.
    assert (home / ".codex" / "AGENTS.md").exists()


def test_remove_keeps_empty_file_when_trash_missing(tmp_path, monkeypatch):
    home = make_home(tmp_path)
    installer.run(home, apply=True, remove=False)
    monkeypatch.setattr(installer, "find_trash", lambda: None)
    rule = home / ".claude" / "rules" / "voice-input-normalization.md"
    res = by_agent(installer.run(home, apply=True, remove=True))
    assert res["Claude Code"].status == "updated"
    assert "kept the empty file" in res["Claude Code"].verification
    assert rule.read_text(encoding="utf-8").strip() == ""


def test_remove_keeps_dedicated_file_with_other_text(tmp_path, fake_trash):
    home = make_home(tmp_path)
    rule = home / ".claude" / "rules" / "voice-input-normalization.md"
    rule.parent.mkdir(parents=True)
    rule.write_text("# my own note\n", encoding="utf-8")
    installer.run(home, apply=True, remove=False)
    installer.run(home, apply=True, remove=True)
    assert rule.read_text(encoding="utf-8") == "# my own note\n"


def test_remove_does_not_create_opencode_json(tmp_path, fake_trash):
    # V10: --remove --apply created opencode.json when it did not exist.
    home = opencode_home(tmp_path)
    res = by_agent(installer.run(home, apply=True, remove=True))
    assert res["OpenCode"].status == "skipped"
    assert not (home / ".config" / "opencode" / "opencode.json").exists()


def test_opencode_install_then_remove(tmp_path, fake_trash):
    home = opencode_home(tmp_path)
    cfg = home / ".config" / "opencode" / "opencode.json"
    cfg.write_text('{"model": "x"}\n', encoding="utf-8")
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["OpenCode"].status == "updated"
    assert "./instructions/voice-input-normalization.md" in cfg.read_text(encoding="utf-8")
    again = by_agent(installer.run(home, apply=True, remove=False))
    assert again["OpenCode"].status == "unchanged"
    res = by_agent(installer.run(home, apply=True, remove=True))
    assert res["OpenCode"].status == "updated"
    assert "voice-input-normalization" not in cfg.read_text(encoding="utf-8")
    assert not (home / ".config" / "opencode" / "instructions" / "voice-input-normalization.md").exists()


def test_opencode_json_array_fails_cleanly(tmp_path):
    # V11: a top-level array raised AttributeError.
    home = opencode_home(tmp_path)
    cfg = home / ".config" / "opencode" / "opencode.json"
    cfg.write_text("[1, 2]\n", encoding="utf-8")
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["OpenCode"].status == "failed"
    assert "not an object" in res["OpenCode"].verification
    assert cfg.read_text(encoding="utf-8") == "[1, 2]\n"


def test_non_utf8_target_fails_cleanly(tmp_path, capsys):
    # V11: a non-UTF-8 file raised UnicodeDecodeError and stopped every agent.
    home = opencode_home(tmp_path)
    target = home / ".codex" / "AGENTS.md"
    target.write_bytes(b"\xff\xfe big5 \xa7\x41\n")
    cfg = home / ".config" / "opencode" / "opencode.json"
    cfg.write_bytes(b'{"a": "\xff"}')
    code = installer.main(["--apply", "--home", str(home)])
    out = capsys.readouterr().out
    assert code == 1
    assert "[failed] ChatGPT Codex" in out
    assert "[failed] OpenCode" in out
    assert "UTF-8" in out
    assert "[updated] Claude Code" in out
    assert target.read_bytes() == b"\xff\xfe big5 \xa7\x41\n"
AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SCRIPTS_TEST_INSTALL_VOICE_INPUT_NORMALIZATION_PY_BF07CDF961

test -f "{{SYNC_ROOT}}/skills/voice-input-normalization/SKILL.md" && echo "voice-input-normalization installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->

## 安全邊界

- 不打包任何個人 API key、token、cookie、OAuth secret、session、Claude/OpenCode/Gemini 實際設定檔或 Codex local state。
- `voice-input-normalization` 的 script 預設可 dry-run；只有 `--apply` 才寫檔。
- 若目標設定檔由 chezmoi、dotfiles repo 或企業設定管理控制，先更新同步來源或模板，不要只改生成結果。
