#!/usr/bin/env python3
"""Register the official Excalidraw MCP without replacing existing servers."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

URL = 'https://mcp.excalidraw.com/mcp'


def run(args):
    return subprocess.run(args, text=True, capture_output=True, timeout=45)


def inspect(agent):
    if agent == 'codex':
        p = run(['codex', 'mcp', 'get', 'excalidraw', '--json'])
        if p.returncode:
            return 'missing' if 'No MCP server named' in p.stderr else 'unknown'
        data = json.loads(p.stdout)
        return 'ready' if data.get('enabled') and data.get('transport', {}).get('url') == URL else 'conflict'
    if agent == 'claude':
        p = run(['claude', 'mcp', 'get', 'excalidraw'])
        text = p.stdout + p.stderr
        if p.returncode:
            return 'missing' if 'No MCP server named' in text else 'unknown'
        return 'ready' if f'URL: {URL}' in text and 'Disabled' not in text else 'conflict'
    config = Path.home() / '.gemini/config/mcp_config.json'
    if not config.exists():
        return 'missing'
    data = json.loads(config.read_text())
    servers = data.get('mcpServers', {})
    if 'excalidraw' not in servers:
        return 'missing'
    entry = servers['excalidraw']
    return 'ready' if entry.get('serverUrl') == URL and not entry.get('disabled', False) else 'conflict'


def main():
    parser = argparse.ArgumentParser(description='安裝官方 Excalidraw 遠端 MCP；不覆寫同名設定。')
    parser.add_argument('--agent', choices=['all', 'codex', 'claude', 'antigravity'], default='all')
    parser.add_argument('--check', action='store_true', help='只檢查，不修改設定')
    args = parser.parse_args()
    agents = ['codex', 'claude', 'antigravity'] if args.agent == 'all' else [args.agent]
    commands = {
        'codex': ['codex', 'mcp', 'add', 'excalidraw', '--url', URL],
        'claude': ['claude', 'mcp', 'add', '--scope', 'user', '--transport', 'http', 'excalidraw', URL],
        'antigravity': ['agy', 'mcp', 'add', '--type', 'http', 'excalidraw', URL],
    }
    failed = False
    for agent in agents:
        if not shutil.which(commands[agent][0]):
            print(f'{agent}: CLI 未安裝，略過；安裝後請重跑')
            failed = True
            continue
        try:
            state = inspect(agent)
            if state == 'missing' and not args.check:
                p = run(commands[agent])
                if p.returncode:
                    print(f'{agent}: 註冊失敗；請檢查 CLI 設定')
                    failed = True
                    continue
                state = inspect(agent)
            print(f'{agent}: {state}')
            failed |= state != 'ready'
        except (OSError, ValueError, TypeError, subprocess.TimeoutExpired) as exc:
            print(f'{agent}: 檢查失敗（{type(exc).__name__}），未覆寫設定')
            failed = True
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
