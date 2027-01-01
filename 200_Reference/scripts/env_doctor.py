#!/usr/bin/env python3
"""新手第零步：環境健檢（唯讀）。

  python3 env_doctor.py [--drive <雲端硬碟資料夾>] [--json]

只看、不裝、不改：不安裝任何東西、不寫任何檔、不登入任何服務。每一項印出
「有／沒有／版本太舊／注意」與下一步該看懶人包的哪一份文件。結束代碼一律是 0
（這是一份報告，不是關卡）；參數寫錯才是 2。

檢查項目：作業系統、shell、git、GitHub CLI 與登入狀態、Python、Node.js、npm、
Homebrew（只在 macOS）、uv、chezmoi、三個 Agent 的命令列（codex、claude、agy）、
雲端硬碟資料夾、家目錄與三個 Agent 設定資料夾的權限、金鑰資料夾的權限。

輸出可以直接貼給別人看：不印家目錄路徑、使用者名稱、主機名稱，雲端硬碟只印供應商與個數
（資料夾名稱帶有信箱或公司名，所以不印）。

最低需求只寫下限（「以上」），不寫死最新版本；個別 Item 另有更高的需求時，以該
Item 文件為準。只用標準函式庫，Python 3.9 以上可執行。
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

HAVE, MISSING, OLD, NOTE = "有", "沒有", "版本太舊", "注意"
MIN_PYTHON = (3, 9)
MIN_NODE = (20,)
TIMEOUT = 15

DOC_README = "README〈共用前置條件〉"
DOC_GITHUB = "03-連接-GitHub"
DOC_MCP = "02-Codex-MCP-Essentials"
DOC_SKILLS = "01-Codex-必裝-Skills-與-Plugins"
DOC_SYNC = "16-Codex-全域-Skills-跨裝置同步"
DOC_PYTHON = "34-Python-Tools-全域工具包安裝"
DOC_VAULT = "04-建立第二大腦-Obsidian"
DOC_PROJECT = "10-專案初始化工作模式"
DOC_SAFETY = "README〈共同安全規則〉"


def run_command(argv, timeout=TIMEOUT):
    """Run a read-only command. Returns (exit code, combined output); (None, reason) when it cannot run."""
    try:
        done = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    except FileNotFoundError:
        return None, "not found"
    except subprocess.TimeoutExpired:
        return None, "timeout"
    except OSError as error:
        return None, "could not run (" + type(error).__name__ + ")"   # the message may hold a path; keep it out
    return done.returncode, (done.stdout or "") + (done.stderr or "")


def parse_version(text: str):
    """First dotted number in the text as a tuple of ints, or None."""
    match = re.search(r"(\d+)(?:\.(\d+))?(?:\.(\d+))?", text or "")
    if not match:
        return None
    return tuple(int(part) for part in match.groups() if part is not None)


def version_text(version) -> str:
    return ".".join(str(part) for part in version) if version else "版本讀不到"


VENDORS = (("googledrive", "Google Drive"), ("onedrive", "OneDrive"), ("dropbox", "Dropbox"),
           ("icloud", "iCloud"), ("box", "Box"))


def vendor_of(folder_name: str) -> str:
    """Provider of a cloud-storage folder. Never returns the folder name: it carries the account."""
    prefix = re.split(r"[-_ ]", folder_name, maxsplit=1)[0].lower()
    for key, label in VENDORS:
        if prefix.startswith(key):
            return label
    return "其他"


def item(name, state, detail, doc):
    return {"name": name, "state": state, "detail": detail, "doc": doc}


def check_tool(name, command, doc, which, runner, minimum=None, version_args=("--version",), hint=""):
    found = which(command)
    if not found:
        return item(name, MISSING, hint or f"找不到 `{command}` 指令", doc)
    code, output = runner([found, *version_args])
    version = parse_version(output) if code == 0 else None
    if minimum and version and version < minimum:
        return item(name, OLD, f"{version_text(version)}，需要 {version_text(minimum)} 以上", doc)
    if minimum and not version:
        return item(name, NOTE, f"裝了，但版本讀不到；需要 {version_text(minimum)} 以上", doc)
    return item(name, HAVE, version_text(version), "")


def check_system(system, release, env):
    if system == "Darwin":
        return item("作業系統", HAVE, "macOS", "")
    if system == "Linux":
        wsl = "microsoft" in (release or "").lower() or bool(env.get("WSL_DISTRO_NAME"))
        return item("作業系統", HAVE, "WSL" if wsl else "Linux", "")
    if system == "Windows":
        return item("作業系統", NOTE, "Windows 原生環境：文件以 macOS／Linux／WSL 為準，路徑與指令要自行改寫，建議改用 WSL",
                    DOC_README)
    return item("作業系統", NOTE, f"沒測過的系統：{system or '不明'}", DOC_README)


def check_shell(env, system):
    shell = env.get("SHELL") or env.get("COMSPEC") or ""
    if not shell:
        return item("shell", NOTE, "讀不到目前的 shell（環境變數 SHELL 是空的）", DOC_README)
    name = os.path.basename(shell.replace("\\", "/"))
    if name in ("zsh", "bash"):
        return item("shell", HAVE, name, "")
    return item("shell", NOTE, f"{name}：文件的指令以 zsh 與 bash 為準，其他 shell 可能要改寫", DOC_README)


def check_gh_login(which, runner):
    found = which("gh")
    if not found:
        return item("GitHub 登入", MISSING, "先裝 GitHub CLI 才能檢查", DOC_GITHUB)
    code, output = runner([found, "auth", "status"])
    if code == 0:
        return item("GitHub 登入", HAVE, "已登入", "")
    if code is None:
        reason = "逾時" if output == "timeout" else "指令沒有執行成功"
        return item("GitHub 登入", NOTE, f"檢查沒有跑完（{reason}）；連上網路後再試一次", DOC_GITHUB)
    return item("GitHub 登入", MISSING, "還沒登入，或登入已過期（自己在終端機跑 `gh auth login`）", DOC_GITHUB)


def check_python(version_info):
    current = tuple(version_info[:3])
    if current[:2] < MIN_PYTHON:
        return item("Python", OLD, f"{version_text(current)}，需要 {version_text(MIN_PYTHON)} 以上", DOC_PYTHON)
    return item("Python", HAVE, f"{version_text(current)}（部分 Item 需要更新的版本，以該 Item 文件為準）", "")


def find_drive(home: Path, system: str, given: str | None):
    """Return (candidate folders, how they were found)."""
    if given:
        return [Path(given).expanduser()], "given"
    if system == "Darwin":
        found = sorted(glob.glob(str(home / "Library" / "CloudStorage" / "*")))
        return [Path(path) for path in found], "auto"
    return [], "none"


def check_drive(home: Path, system: str, given: str | None):
    """Report providers and counts only. Folder names hold a mailbox or an organisation name, so none is printed."""
    name = "雲端硬碟資料夾"
    candidates, how = find_drive(home, system, given)
    if how == "none":
        return item(name, NOTE, "這個系統沒有固定位置可以自動找；用 `--drive <資料夾>` 指定後重跑", DOC_VAULT)
    if not candidates:
        return item(name, MISSING, "找不到已掛載的雲端硬碟（桌面同步程式還沒裝或還沒登入）", DOC_VAULT)
    ready, problems = {}, {}
    for folder in candidates:
        label = "指定的資料夾" if how == "given" else vendor_of(folder.name)
        reason = ""
        if not folder.is_dir():
            reason = "不是資料夾或不存在"
        else:
            try:
                with os.scandir(str(folder)) as entries:
                    children = [entry.path for _, entry in zip(range(20), entries) if entry.is_dir()]
            except OSError:
                children, reason = [], "列不出內容（同步程式沒在跑，或終端機沒有讀取權限）"
            # Some drives mount a read-only top folder and keep the writable area one level down.
            if not reason and not os.access(str(folder), os.W_OK) and not any(
                    os.access(child, os.W_OK) for child in children):
                reason = "不能寫入"
        if reason:
            problems[(label, reason)] = problems.get((label, reason), 0) + 1
        else:
            ready[label] = ready.get(label, 0) + 1
    if ready:
        if how == "given":
            return item(name, HAVE, "指定的資料夾可以使用", "")
        return item(name, HAVE, "、".join(f"{label} {count} 個" for label, count in sorted(ready.items())), "")
    if how == "given":
        return item(name, NOTE, "指定的資料夾" + next(iter(problems))[1], DOC_VAULT)
    return item(name, NOTE, "；".join(f"{label} {count} 個{reason}" for (label, reason), count in sorted(problems.items())),
                DOC_VAULT)


def check_home(home: Path):
    if not home.is_dir() or not os.access(str(home), os.W_OK):
        return item("家目錄可寫入", MISSING, "家目錄不能寫入，後面的安裝都會失敗", DOC_README)
    return item("家目錄可寫入", HAVE, "可以", "")


def check_agent_home(label: str, folder: Path, home: Path, doc: str):
    name = f"{label} 設定資料夾"
    shown = "~/" + folder.name          # fixed names only (.codex, .claude, .gemini); never a resolved path
    if not folder.exists():
        return item(name, MISSING, f"{shown} 還沒建立（裝好該 Agent 或做完入口建立後才會有）", doc)
    if not folder.is_dir() or not os.access(str(folder), os.W_OK | os.X_OK):
        return item(name, NOTE, f"{shown} 不能寫入", doc)
    return item(name, HAVE, shown, "")


def check_secrets(folder: Path, home: Path, system: str):
    name = "金鑰資料夾權限"
    if not folder.exists():
        return item(name, NOTE, f"~/.codex/secrets 還沒建立；需要存金鑰時再建，權限設成只有自己能讀（700）", DOC_SAFETY)
    if system == "Windows":
        return item(name, NOTE, "Windows 的權限表示法不同，這一項沒有檢查", DOC_SAFETY)
    try:
        mode = stat.S_IMODE(folder.stat().st_mode)
    except OSError:
        return item(name, NOTE, f"~/.codex/secrets 讀不到權限", DOC_SAFETY)
    if mode & 0o077:
        return item(name, NOTE, f"~/.codex/secrets 目前別的帳號也讀得到（{oct(mode)[2:]}），應該是 700", DOC_SAFETY)
    return item(name, HAVE, "只有自己能讀（700）", "")


def collect(env=None, which=shutil.which, runner=run_command, home: Path | None = None, system: str | None = None,
            release: str | None = None, version_info=None, drive: str | None = None):
    env = os.environ if env is None else env
    home = home or Path.home()
    system = platform.system() if system is None else system
    release = platform.release() if release is None else release
    version_info = sys.version_info if version_info is None else version_info
    results = [
        check_system(system, release, env),
        check_shell(env, system),
        check_tool("git", "git", DOC_GITHUB, which, runner),
        check_tool("GitHub CLI（gh）", "gh", DOC_GITHUB, which, runner),
        check_gh_login(which, runner),
        check_python(version_info),
        check_tool("Node.js", "node", DOC_MCP, which, runner, minimum=MIN_NODE,
                   hint="找不到 `node`；多數 MCP 與部分 Agent 命令列需要它"),
        check_tool("npm", "npm", DOC_MCP, which, runner),
    ]
    if system == "Darwin":
        results.append(check_tool("Homebrew", "brew", DOC_README, which, runner,
                                  hint="找不到 `brew`；macOS 上多數工具用它安裝"))
    results += [
        check_tool("uv", "uv", DOC_MCP, which, runner, hint="找不到 `uv`；Google Workspace MCP 與 Python 工具包需要它"),
        check_tool("chezmoi", "chezmoi", DOC_SYNC, which, runner, hint="找不到 `chezmoi`；建立三個 Agent 的全域入口時需要"),
        check_tool("Codex 命令列（codex）", "codex", DOC_SKILLS, which, runner),
        check_tool("Claude Code 命令列（claude）", "claude", DOC_SKILLS, which, runner),
        check_tool("AntiGravity 命令列（agy）", "agy", DOC_SKILLS, which, runner),
        check_drive(home, system, drive),
        check_home(home),
        check_agent_home("Codex", home / ".codex", home, DOC_SYNC),
        check_agent_home("Claude", home / ".claude", home, DOC_SYNC),
        check_agent_home("AntiGravity", home / ".gemini", home, DOC_SYNC),
        check_secrets(home / ".codex" / "secrets", home, system),
    ]
    return results


def render(results) -> str:
    lines = ["環境健檢（唯讀，沒有安裝或修改任何東西）", ""]
    for entry in results:
        line = f"[{entry['state']}] {entry['name']}：{entry['detail']}"
        if entry["doc"]:
            line += f" → 下一步看 {entry['doc']}"
        lines.append(line)
    counts = {state: sum(1 for entry in results if entry["state"] == state) for state in (HAVE, MISSING, OLD, NOTE)}
    agents = [entry for entry in results if "命令列（" in entry["name"] and entry["name"] != "GitHub CLI（gh）"]
    lines.append("")
    lines.append(f"小計：有 {counts[HAVE]}、沒有 {counts[MISSING]}、版本太舊 {counts[OLD]}、注意 {counts[NOTE]}")
    if agents and not any(entry["state"] == HAVE for entry in agents):
        lines.append("三個 Agent 的命令列都還沒裝：至少先裝一個，再從 01 號文件開始。")
    elif counts[MISSING] + counts[OLD] == 0:
        lines.append("基本條件都在，可以從 README〈安裝主線〉的第一份文件開始。")
    else:
        lines.append("先處理上面標「沒有」與「版本太舊」的項目；沒有要用到的功能可以先跳過（例如不用 GitHub 就不必裝 gh）。")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="新手第零步：環境健檢。唯讀，不安裝、不修改任何東西。")
    parser.add_argument("--drive", help="雲端硬碟資料夾的路徑（不給就自動找 macOS 的雲端儲存位置）")
    parser.add_argument("--json", action="store_true", help="改印 JSON（給 Agent 讀）")
    args = parser.parse_args(argv)
    results = collect(drive=args.drive)
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print(render(results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
