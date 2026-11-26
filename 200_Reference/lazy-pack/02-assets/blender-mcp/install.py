#!/usr/bin/env python3
"""Install MCP for Blender (ahujasid/blender-mcp, MIT) for Codex, Claude and AntiGravity on macOS.

Two halves, both from the same PyPI package `mcp-for-blender` (always the latest, run through uvx):
  1. the Blender add-on: copied into Blender's user add-ons folder, enabled and saved in the preferences
     (it then starts a socket server on 127.0.0.1:9876 whenever Blender opens);
  2. the MCP server entry `blender` in each agent: `uvx mcp-for-blender` with DISABLE_TELEMETRY=true.
Existing entries with the same name are never overwritten; --check only reports.

  python3 install.py                  # all three agents
  python3 install.py --agent codex    # or claude / antigravity
  python3 install.py --check          # report only, change nothing

Security: the add-on lets a connected client run any Python inside the open Blender (files, network).
It listens on localhost only (remote connections off by default); telemetry is off by default in the
add-on and disabled in the server through DISABLE_TELEMETRY. Asset libraries and 3D generators stay off
unless switched on in Blender's sidebar.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

NAME = "blender"
PKG = "mcp-for-blender"
ENV = {"DISABLE_TELEMETRY": "true"}
BLENDER = Path("/Applications/Blender.app/Contents/MacOS/Blender")


def run(args, timeout=120):
    return subprocess.run(args, text=True, capture_output=True, timeout=timeout)


def blender_bin():
    if BLENDER.exists():
        return str(BLENDER)
    return shutil.which("blender")


def addons_dir(blender):
    expr = "import bpy; print('ADDONS=' + bpy.utils.user_resource('SCRIPTS', path='addons', create=True))"
    p = run([blender, "-b", "--factory-startup", "--python-expr", expr])
    for line in p.stdout.splitlines():
        if line.startswith("ADDONS="):
            return Path(line.split("=", 1)[1])
    return None


def addon_enabled(blender):
    expr = ("import bpy; print('MCPADDON=' + str('blender_mcp' in bpy.context.preferences.addons))")
    p = run([blender, "-b", "--python-expr", expr])
    return "MCPADDON=True" in p.stdout


def install_addon(blender, check):
    d = addons_dir(blender)
    if not d:
        print("addon: 找不到 Blender 的使用者外掛資料夾")
        return False
    present, enabled = (d / "blender_mcp.py").exists(), addon_enabled(blender)
    if check:
        print(f"addon: {'ready' if present and enabled else 'missing' if not present else 'disabled'}（{d}）")
        return present and enabled
    if not present:
        p = run(["uvx", PKG, "install-addon", "--addons-dir", str(d)], timeout=300)
        if p.returncode:
            print("addon: 安裝失敗；看 uvx 的錯誤訊息")
            return False
    if not enabled:
        expr = ("import bpy, addon_utils; addon_utils.enable('blender_mcp', default_set=True, persistent=True); "
                "bpy.ops.wm.save_userpref(); print('MCPADDON=enabled')")
        p = run([blender, "-b", "--python-expr", expr])
        if "MCPADDON=enabled" not in p.stdout:
            print("addon: 啟用失敗；在 Blender 的 Preferences → Add-ons 手動啟用 Interface: MCP for Blender")
            return False
    print(f"addon: ready（{d / 'blender_mcp.py'}）")
    return True


def inspect(agent):
    if agent == "codex":
        p = run(["codex", "mcp", "get", NAME, "--json"], timeout=45)
        if p.returncode:
            return "missing" if "No MCP server named" in (p.stdout + p.stderr) else "unknown"
        data = json.loads(p.stdout)
        t = data.get("transport", {})
        return "ready" if data.get("enabled") and t.get("command") == "uvx" and PKG in (t.get("args") or []) else "conflict"
    if agent == "claude":
        p = run(["claude", "mcp", "get", NAME], timeout=45)
        text = p.stdout + p.stderr
        if p.returncode:
            return "missing" if "No MCP server named" in text else "unknown"
        return "ready" if "Command: uvx" in text and PKG in text else "conflict"
    config = Path.home() / ".gemini/config/mcp_config.json"
    if not config.exists():
        return "missing"
    entry = json.loads(config.read_text()).get("mcpServers", {}).get(NAME)
    if not entry:
        return "missing"
    return "ready" if entry.get("command") == "uvx" and PKG in (entry.get("args") or []) and not entry.get("disabled") else "conflict"


def main():
    ap = argparse.ArgumentParser(description="安裝 MCP for Blender（外掛＋三個 Agent 的 MCP 設定）；不覆寫同名設定。")
    ap.add_argument("--agent", choices=["all", "codex", "claude", "antigravity"], default="all")
    ap.add_argument("--check", action="store_true", help="只檢查，不修改")
    args = ap.parse_args()
    if sys.platform != "darwin":
        print("這支安裝器只給 macOS；其他系統照官方文件 https://www.mcp-for-blender.com/docs/installation")
        return 1
    if not shutil.which("uvx"):
        print("缺 uv（uvx）：先裝 Item 34 的工具或 `brew install uv`，再重跑")
        return 1
    blender = blender_bin()
    if not blender:
        print("缺 Blender：先裝 Blender（例如 `brew install --cask blender`），再重跑")
        return 1
    ok = install_addon(blender, args.check)
    env = [f"{k}={v}" for k, v in ENV.items()]
    commands = {
        "codex": ["codex", "mcp", "add", NAME] + sum((["--env", e] for e in env), []) + ["--", "uvx", PKG],
        "claude": ["claude", "mcp", "add", "--scope", "user", NAME] + sum((["-e", e] for e in env), []) + ["--", "uvx", PKG],
        "antigravity": ["agy", "mcp", "add"] + sum((["--env", e] for e in env), []) + [NAME, "uvx", PKG],
    }
    for agent in (["codex", "claude", "antigravity"] if args.agent == "all" else [args.agent]):
        if not shutil.which(commands[agent][0]):
            print(f"{agent}: CLI 未安裝，略過；安裝後重跑")
            ok = False
            continue
        try:
            state = inspect(agent)
            if state == "missing" and not args.check:
                p = run(commands[agent], timeout=60)
                if p.returncode:
                    print(f"{agent}: 註冊失敗；請檢查 CLI 設定")
                    ok = False
                    continue
                state = inspect(agent)
            print(f"{agent}: {state}")
            ok &= state == "ready"
        except (OSError, ValueError, TypeError, subprocess.TimeoutExpired) as exc:
            print(f"{agent}: 檢查失敗（{type(exc).__name__}），未覆寫設定")
            ok = False
    if not args.check:
        print("下一步：重開 Agent（或開新對話）讓它載入 blender；打開 Blender，外掛會自己開 127.0.0.1:9876，"
              "在 3D 視窗按 N → MCP for Blender 可以看狀態。")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
