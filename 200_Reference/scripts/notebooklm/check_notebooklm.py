#!/usr/bin/env python3
"""Read-only NotebookLM MCP check for macOS (LazyPack Item 07).

Looks at what is on disk and prints one OK / WARN / FAIL line per item plus a
single next step. It never runs nlm or notebooklm-mcp (`nlm --version` asks
PyPI for updates and nlm creates its storage folder), never opens login data
(so no Keychain prompt), never connects to the network, and never prints an
e-mail address, a profile name, a cookie or the home folder path.

Checked:
  nlm / notebooklm-mcp   on PATH; version read from the uv tool's dist-info
  login data             ~/.notebooklm-mcp-cli (or NOTEBOOKLM_MCP_CLI_PATH):
                         whether profiles hold credentials.enc (protected) or
                         cookies.json / auth.json (plain); existence only
  Claude MCP             ~/.claude.json (user and this project's local scope)
                         and <project>/.mcp.json
  Codex MCP              $CODEX_HOME/config.toml (default ~/.codex)
  AntiGravity MCP        ~/.gemini/config/mcp_config.json,
                         ~/.gemini/antigravity/mcp_config.json and
                         <project>/.agents/mcp_config.json
  download folder        every NotebookLM entry sets the same
                         NOTEBOOKLM_DOWNLOAD_DIR and the folder exists

A server counts as NotebookLM when its command's file name is notebooklm-mcp,
whatever the server is called. Whether the login has expired cannot be seen
without the network: run `nlm login --check` for that.

Exit codes: 0 everything OK; 1 at least one WARN or FAIL; 2 wrong arguments.

Examples:
  python3 check_notebooklm.py
  python3 check_notebooklm.py --project . --json
  NOTEBOOKLM_CHECK_HOME=/tmp/fakehome python3 check_notebooklm.py
"""

from __future__ import annotations  # "dict | None" hints on Python 3.9

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

try:
    import tomllib  # Python 3.11+
except ImportError:  # macOS system Python is 3.9
    tomllib = None

OK, WARN, FAIL = "OK", "WARN", "FAIL"
ALL_OK, PROBLEM, USAGE = 0, 1, 2
MCP_NAMES = ("notebooklm-mcp", "notebooklm-mcp.exe")
DOWNLOAD_VAR = "NOTEBOOKLM_DOWNLOAD_DIR"
# Item 07 says these never belong in an MCP config: the first overrides the saved login.
COOKIE_VARS = ("NOTEBOOKLM_COOKIES", "NOTEBOOKLM_CSRF_TOKEN", "NOTEBOOKLM_SESSION_ID")
PROTECTED_FILES = ("credentials.enc",)
PLAIN_FILES = ("cookies.json", "auth.json")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
INSTALL = "uv tool install --force --upgrade --python 3.12 notebooklm-mcp-cli"
SAFE_VERSION = "0.21.2"  # below it: GHSA-q56g-hvqw-f948 and no MCP confirmation before uploads and sharing


class Check:
    def __init__(self, name: str, status: str, detail: str, next_step: str | None = None, rank: int = 99):
        self.name, self.status, self.detail, self.next_step, self.rank = name, status, detail, next_step, rank


# --- small helpers ---------------------------------------------------------------


def _is_dir(path) -> bool:
    return os.path.isdir(str(path))


def _is_file(path) -> bool:
    return os.path.isfile(str(path))


def _blocked(path: Path) -> bool:
    """True when the nearest existing folder above path cannot be listed, so absence is unknown."""
    for parent in path.parents:
        if os.path.lexists(str(parent)):
            return not os.access(str(parent), os.R_OK | os.X_OK)
    return False


def _load_json(path: Path):
    """(data, error) where error is None, "missing" or "unreadable"."""
    if not _is_file(path):
        if os.path.lexists(str(path)) or _blocked(path):
            return None, "unreadable"
        return None, "missing"
    try:
        with path.open(encoding="utf-8-sig") as handle:
            return json.load(handle), None
    except (OSError, ValueError):
        return None, "unreadable"


def _servers(data) -> dict:
    servers = data.get("mcpServers") if isinstance(data, dict) else None
    return servers if isinstance(servers, dict) else {}


def _normalise(servers: dict) -> dict:
    """Keep only what is checked: {name: {"command": str, "env": {str: str}}}."""
    result = {}
    for name, entry in servers.items():
        if not isinstance(entry, dict):
            continue
        env = entry.get("env")
        env = {str(k): str(v) for k, v in env.items()} if isinstance(env, dict) else {}
        result[str(name)] = {"command": str(entry.get("command") or ""), "env": env}
    return result


def _parse_codex(text: str) -> dict:
    if tomllib is None:
        return _parse_codex_fallback(text)
    data = tomllib.loads(text)
    servers = data.get("mcp_servers")
    return _normalise(servers if isinstance(servers, dict) else {})


_KEY_PART = re.compile(r'"((?:[^"\\]|\\.)*)"|\'([^\']*)\'|([A-Za-z0-9_-]+)')
_PAIR = re.compile(r'\s*([A-Za-z0-9_-]+|"[^"]*")\s*=\s*("(?:[^"\\]|\\.)*"|\'[^\']*\')\s*,?')


def _key_parts(key: str) -> list:
    return [a or b or c for a, b, c in _KEY_PART.findall(key)]


def _toml_string(raw: str):
    raw = raw.strip()
    if raw.startswith('"'):
        end = re.match(r'"((?:[^"\\]|\\.)*)"', raw)
        return json.loads(f'"{end.group(1)}"') if end else None
    if raw.startswith("'"):
        end = raw.find("'", 1)
        return raw[1:end] if end > 0 else None
    return None


def _strip_comment(line: str) -> str:
    """Drop a trailing # comment, keeping any # inside a quoted string."""
    quote, escaped = None, False
    for index, char in enumerate(line):
        if quote == '"' and escaped:
            escaped = False
        elif quote == '"' and char == "\\":
            escaped = True
        elif quote and char == quote:
            quote = None
        elif not quote and char in "\"'":
            quote = char
        elif not quote and char == "#":
            return line[:index]
    return line


def _parse_codex_fallback(text: str) -> dict:
    """Enough TOML for [mcp_servers.<name>] command/env on Python 3.9 (no tomllib)."""
    servers: dict = {}
    current, in_env = None, False
    for line in text.splitlines():
        stripped = _strip_comment(line).strip()
        if not stripped:
            continue
        if stripped.startswith("[["):  # array of tables: never a plain server entry
            current, in_env = None, False
            continue
        header = re.match(r"^\[\s*([^\[\]]+?)\s*\]$", stripped)
        if header:
            parts = _key_parts(header.group(1))
            current, in_env = None, False
            if len(parts) >= 2 and parts[0] == "mcp_servers":
                current = servers.setdefault(parts[1], {"command": "", "env": {}})
                in_env = len(parts) == 3 and parts[2] == "env"
                if len(parts) > 3 or (len(parts) == 3 and not in_env):
                    current = None
            continue
        if current is None or "=" not in stripped:
            continue
        raw_key, value = (s.strip() for s in stripped.split("=", 1))
        parts = _key_parts(raw_key) or [raw_key]
        key = parts[0]
        if not in_env and len(parts) == 2 and key == "env":  # env.NAME = "..."
            parsed = _toml_string(value)
            if parsed is not None:
                current["env"][parts[1]] = parsed
            continue
        if len(parts) != 1:
            continue
        if in_env:
            parsed = _toml_string(value)
            if parsed is not None:
                current["env"][key] = parsed
        elif key == "command":
            current["command"] = _toml_string(value) or ""
        elif key == "env" and value.startswith("{"):
            for name, raw in _PAIR.findall(value.strip("{} ")):
                current["env"][name.strip('"')] = _toml_string(raw) or ""
    return servers


class Context:
    def __init__(self, home: Path, project: Path, environ: dict):
        self.home, self.project, self.environ = home, project, environ
        self.homes = {str(home), os.path.realpath(str(home))}
        real_home = environ.get("HOME")
        if real_home:
            self.homes |= {real_home, os.path.realpath(real_home)}

    def scrub(self, text: str) -> str:
        for prefix in sorted(self.homes, key=len, reverse=True):
            if prefix and prefix != "/":
                text = text.replace(prefix, "~")
        return EMAIL.sub("<email>", text)

    def label(self, path: Path) -> str:
        return self.scrub(str(path))

    def expand(self, value: str) -> str:
        if value == "~" or value.startswith("~/"):
            return str(self.home) + value[1:]
        return value

    def which(self, name: str):
        return shutil.which(name, path=self.environ.get("PATH", ""))


# --- checks ----------------------------------------------------------------------


def check_cli(ctx: Context) -> list:
    checks = []
    nlm = ctx.which("nlm")
    local = ctx.home / ".local" / "bin" / "nlm"
    if nlm:
        checks.append(Check("nlm", OK, "已安裝，在 PATH 上"))
    elif os.path.lexists(str(local)):
        nlm = str(local)
        checks.append(Check("nlm", WARN, "已安裝在 ~/.local/bin，但不在 PATH 上",
                            "把 ~/.local/bin 加進 PATH（可跑 `uv tool update-shell`），重開終端機", 2))
    else:
        checks.append(Check("nlm", FAIL, "找不到 nlm 指令",
                            f"取得本人同意後安裝：`{INSTALL}`（Item 07〈共用步驟：安裝〉）", 1))
        return checks
    version = _installed_version(Path(nlm), ctx)
    if version and _older(version, SAFE_VERSION):
        checks.append(Check("版本", WARN, f"notebooklm-mcp-cli {version} 有已公開的安全漏洞，要 {SAFE_VERSION} 以上",
                            f"取得本人同意後更新：`{INSTALL}`，再重新開啟三個 Agent（開著的 MCP 還在跑舊版）", 4))
    elif version:
        checks.append(Check("版本", OK, f"notebooklm-mcp-cli {version}（讀安裝資料，不連網查新版）"))
    else:
        checks.append(Check("版本", WARN, "看不出版本：可能不是用 uv tool 安裝",
                            f"用 `uv tool list` 確認；不是 uv 裝的就照 Item 07 改用 `{INSTALL}`", 40))
    mcp = ctx.which("notebooklm-mcp") or (
        str(ctx.home / ".local" / "bin" / "notebooklm-mcp")
        if os.path.lexists(str(ctx.home / ".local" / "bin" / "notebooklm-mcp")) else None)
    if mcp:
        checks.append(Check("notebooklm-mcp", OK, "已安裝"))
    else:
        checks.append(Check("notebooklm-mcp", FAIL, "有 nlm 但找不到 notebooklm-mcp",
                            f"取得本人同意後重裝：`{INSTALL}`", 3))
    return checks


def _older(version: str, floor: str) -> bool:
    """True when `version` is below `floor`; a version it cannot read is not called old."""
    numbers = re.match(r"\d+(?:\.\d+)*", version)
    if not numbers:
        return False
    return [int(n) for n in numbers[0].split(".")] < [int(n) for n in floor.split(".")]


def _installed_version(nlm: Path, ctx: Context):
    roots = []
    try:
        roots.append(Path(os.path.realpath(str(nlm))).parent.parent)
    except OSError:
        pass
    roots.append(ctx.home / ".local" / "share" / "uv" / "tools" / "notebooklm-mcp-cli")
    for root in roots:
        for info in sorted(root.glob("lib/python*/site-packages/notebooklm_mcp_cli-*.dist-info")):
            return info.name[len("notebooklm_mcp_cli-"):-len(".dist-info")]
    return None


def check_login(ctx: Context) -> list:
    custom = ctx.environ.get("NOTEBOOKLM_MCP_CLI_PATH")
    storage = Path(ctx.expand(custom)) if custom else ctx.home / ".notebooklm-mcp-cli"
    login_step = ("請本人在看得到的一般終端機視窗跑一次 `nlm login`，完成後再跑 `nlm login --check`"
                  "（Item 07〈登入信任邊界與有限修復〉第 2、3 步）")
    perm_step = "用 `ls -ld` 看 ~/.notebooklm-mcp-cli 與 profiles 的權限，應該是本人可讀；不要自行改權限，先回報"
    if not _is_dir(storage):
        if os.path.lexists(str(storage)) or _blocked(storage):
            return [Check("登入資料", WARN, "設定資料夾讀不到（權限不足）", perm_step, 5)]
        return [Check("登入資料", FAIL, "設定資料夾不存在：還沒登入過", login_step, 4)]
    if not os.access(str(storage), os.R_OK | os.X_OK):
        return [Check("登入資料", WARN, "設定資料夾讀不到（權限不足）", perm_step, 5)]
    profiles_dir = storage / "profiles"
    with_data, modes, default_has, unreadable = 0, set(), False, 0
    if _is_dir(profiles_dir):
        try:
            profiles = sorted(profiles_dir.iterdir())
        except OSError:
            return [Check("登入資料", WARN, "profiles 資料夾讀不到（權限不足）", perm_step, 5)]
        for profile in profiles:
            if not _is_dir(profile):
                continue
            if not os.access(str(profile), os.R_OK | os.X_OK):
                unreadable += 1
                continue
            found = [m for m, names in (("protected", PROTECTED_FILES), ("plain", PLAIN_FILES))
                     if any(_is_file(profile / n) for n in names)]
            if found:
                with_data += 1
                modes.update(found)
                default_has = default_has or profile.name == "default"
    if unreadable:
        return [Check("登入資料", WARN, f"{unreadable} 個 profile 資料夾讀不到（權限不足），另有 {with_data} 個有登入資料",
                      perm_step, 5)]
    if _is_file(storage / "auth.json"):  # plain mode mirrors the default profile here
        modes.add("plain")
        default_has = True
        with_data = max(with_data, 1)
    if not with_data:
        return [Check("登入資料", FAIL, "設定資料夾在，但沒有任何 profile 有登入資料", login_step, 4)]
    mode = "、".join(sorted(modes))
    detail = f"{with_data} 個 profile 有登入資料（{mode}；只看檔案在不在，沒讀內容）"
    if not default_has:
        return [Check("登入資料", WARN, detail + "；沒有名為 default 的 profile",
                      "跑 `nlm login --check` 確認預設帳號是哪個 profile、登入是否有效", 30)]
    return [Check("登入資料", OK, detail)]


def check_legacy(ctx: Context) -> list:
    legacy = ctx.home / ".notebooklm-mcp" / "auth.json"
    if _is_file(legacy):
        return [Check("舊版登入檔", WARN, "~/.notebooklm-mcp/auth.json 還在（舊版留下，不受 protected 模式保護）",
                      "把這個檔案的位置告訴本人，由本人決定要不要移到垃圾桶", 50)]
    return []


def _agent_sources(ctx: Context) -> list:
    """(agent, [(label, servers-or-None, error)])"""
    claude = []
    data, error = _load_json(ctx.home / ".claude.json")
    label = "~/.claude.json"
    if error != "missing":
        claude.append((label, _normalise(_servers(data)) if data is not None else None, error))
        projects = data.get("projects") if isinstance(data, dict) else None
        if isinstance(projects, dict):
            for key in {str(ctx.project), os.path.realpath(str(ctx.project))}:
                entry = projects.get(key)
                if isinstance(entry, dict) and _servers(entry):
                    claude.append((label + "（本專案 local scope）", _normalise(_servers(entry)), None))
    mcp_json = ctx.project / ".mcp.json"
    data, error = _load_json(mcp_json)
    if error != "missing":
        claude.append((ctx.label(mcp_json), _normalise(_servers(data)) if data is not None else None, error))

    codex = []
    codex_home = Path(ctx.expand(ctx.environ["CODEX_HOME"])) if ctx.environ.get("CODEX_HOME") else ctx.home / ".codex"
    codex_file = codex_home / "config.toml"
    if _is_file(codex_file):
        try:
            codex.append((ctx.label(codex_file), _parse_codex(codex_file.read_text(encoding="utf-8")), None))
        except (OSError, ValueError, UnicodeDecodeError):
            codex.append((ctx.label(codex_file), None, "unreadable"))

    antigravity = []
    for path in (ctx.home / ".gemini" / "config" / "mcp_config.json",
                 ctx.home / ".gemini" / "antigravity" / "mcp_config.json",
                 ctx.project / ".agents" / "mcp_config.json"):
        data, error = _load_json(path)
        if error != "missing":
            antigravity.append((ctx.label(path), _normalise(_servers(data)) if data is not None else None, error))
    return [("Claude", claude, "Claude adapter"), ("Codex", codex, "Codex adapter"),
            ("AntiGravity", antigravity, "AntiGravity adapter")]


def check_agents(ctx: Context):
    checks, downloads = [], []
    for agent, sources, section in _agent_sources(ctx):
        name = f"{agent} MCP"
        problems, found_in = [], []
        for label, servers, error in sources:
            if error == "unreadable":
                problems.append((f"{label} 讀不懂（格式錯誤或沒有讀取權限）",
                                 f"看 {label} 的格式與權限（`ls -l`），要修改先備份"))
                continue
            matches = {n: e for n, e in servers.items() if Path(e["command"]).name in MCP_NAMES}
            if not matches:
                continue
            found_in.append(label)
            if len(matches) > 1:
                problems.append((f"{label} 有 {len(matches)} 個 NotebookLM server",
                                 f"{label} 只留一個 NotebookLM server（Item 07 不建同義 server）"))
            for server, entry in matches.items():
                where = f"{label} 的 {server}"
                command = Path(ctx.expand(entry["command"]))
                if not command.is_absolute() or not os.access(str(command), os.X_OK):
                    problems.append((f"{where} 的 command 不是存在的絕對路徑",
                                     f"把 {where} 的 command 改成 `command -v notebooklm-mcp` 的結果，再重載 {agent}"))
                leaked = [v for v in COOKIE_VARS if v in entry["env"]]
                if leaked:
                    problems.append((f"{where} 設了 {'、'.join(leaked)}（值未顯示）",
                                     f"取得本人同意後，從 {where} 拿掉 {'、'.join(leaked)}，登入一律交給 `nlm login`"))
                value = entry["env"].get(DOWNLOAD_VAR, "").strip()
                if value:
                    downloads.append(value)
                else:
                    problems.append((f"{where} 沒有 {DOWNLOAD_VAR}",
                                     f"在 {where} 的 env 補上 {DOWNLOAD_VAR}（和其他 Agent 同一個資料夾），"
                                     f"再重載 {agent}（Item 07〈{section}〉）"))
        if not found_in:
            missing = "、".join(label for label, _, _ in sources) or "設定檔不存在"
            detail = f"沒有 command 指向 notebooklm-mcp 的 server（看過：{missing}）"
            if problems:
                detail += "；" + "；".join(p for p, _ in problems)
            checks.append(Check(name, FAIL, detail,
                                f"取得本人同意後，照 Item 07〈{section}〉加入 server，"
                                f"command 用 notebooklm-mcp 的絕對路徑，再重載 {agent}", 10))
        elif problems:
            checks.append(Check(name, WARN, "；".join(p for p, _ in problems), problems[0][1], 20))
        else:
            checks.append(Check(name, OK, f"已設定，有 {DOWNLOAD_VAR}（{'、'.join(found_in)}）"))
    return checks, downloads


def check_downloads(ctx: Context, values: list) -> list:
    if not values:
        return []
    distinct = sorted({os.path.normpath(ctx.expand(v)) for v in values})
    if len(distinct) > 1:
        shown = "、".join(ctx.scrub(v) for v in distinct)
        return [Check("下載資料夾", WARN, f"各 server 指到不同資料夾：{shown}",
                      f"把所有 NotebookLM server 的 {DOWNLOAD_VAR} 改成同一個資料夾，再重載受影響的 Agent", 25)]
    target = distinct[0]
    if not _is_dir(target):
        return [Check("下載資料夾", WARN, f"{ctx.scrub(target)} 不存在",
                      "照 Item 07〈建立輸出資料夾〉建立這個資料夾與分類子資料夾", 26)]
    return [Check("下載資料夾", OK, f"全部指到 {ctx.scrub(target)}，資料夾存在")]


# --- entry point -----------------------------------------------------------------


def _guarded(name: str, func, *args):
    """Run one check; a crash becomes a WARN for that item instead of ending the report."""
    try:
        return func(*args)
    except Exception as error:  # noqa: BLE001 - report the type only, never a traceback or path
        return [Check(name, WARN, f"這項檢查出錯（{type(error).__name__}），其他項目照常檢查",
                      f"回報「{name}」這一行的錯誤類型，不要因此改設定檔", 60)]


def collect(ctx: Context) -> list:
    checks = _guarded("nlm", check_cli, ctx)
    checks += _guarded("登入資料", check_login, ctx)
    downloads: list = []

    def agents(c):
        found, values = check_agents(c)
        downloads.extend(values)
        return found

    checks += _guarded("Agent MCP", agents, ctx)
    checks += _guarded("下載資料夾", check_downloads, ctx, downloads)
    checks += _guarded("舊版登入檔", check_legacy, ctx)
    return checks


def next_step(checks: list) -> str:
    for status in (FAIL, WARN):
        pending = [c for c in checks if c.status == status and c.next_step]
        if pending:
            return min(pending, key=lambda c: c.rank).next_step
    return ("跑 `nlm login --check` 確認登入沒有過期（本程式不連網，看不出來），"
            "再重載 Agent，請它列出 notebooks 做唯讀驗收（只回報數量）")


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        sys.stderr.write(f"參數錯誤：{message}\n")
        raise SystemExit(USAGE)


def _run(argv, out, environ) -> int:
    cli = _Parser(description=(__doc__ or "").split("\n\n", 1)[0],
                  epilog="結束碼：0 全部 OK；1 有 WARN 或 FAIL；2 參數錯誤",
                  formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--home", help="改看這個家目錄（測試用）；也可用環境變數 NOTEBOOKLM_CHECK_HOME")
    cli.add_argument("--project", default=".", help="一併檢查這個專案的 .mcp.json 與 .agents/mcp_config.json（預設目前資料夾）")
    cli.add_argument("--json", action="store_true", help="輸出 JSON")
    args = cli.parse_args(argv)
    home_value = args.home or environ.get("NOTEBOOKLM_CHECK_HOME") or environ.get("HOME") or str(Path.home())
    home = Path(home_value).expanduser()
    if not _is_dir(home):
        cli.error("--home 指定的不是資料夾")
    project = Path(args.project).expanduser()
    if not project.is_absolute():
        project = Path(os.path.abspath(str(project)))
    ctx = Context(home, project, environ)
    checks = collect(ctx)
    code = ALL_OK if all(c.status == OK for c in checks) else PROBLEM
    step = ctx.scrub(next_step(checks))
    if args.json:
        payload = {"checks": [{"name": c.name, "status": c.status, "detail": ctx.scrub(c.detail)} for c in checks],
                   "next_step": step, "exit_code": code}
        out.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
        return code
    for c in checks:
        out.write(ctx.scrub(f"[{c.status}] {c.name}：{c.detail}") + "\n")
    bad = [c for c in checks if c.status != OK]
    out.write(f"結果：{len(checks) - len(bad)} 項 OK、{sum(c.status == WARN for c in bad)} 項 WARN、"
              f"{sum(c.status == FAIL for c in bad)} 項 FAIL\n")
    out.write(f"下一步：{step}\n")
    return code


def main(argv: list | None = None, out=None, environ=None) -> int:
    if out is None:
        reconfigure = getattr(sys.stdout, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass
        out = sys.stdout
    try:
        return _run(argv, out, dict(os.environ) if environ is None else environ)
    except SystemExit:
        raise
    except Exception as error:  # never let a traceback print local paths
        step = "回報這個錯誤類型，不要改設定檔"
        if "--json" in (sys.argv[1:] if argv is None else argv):
            out.write(json.dumps({"checks": [], "error": f"內部錯誤：{type(error).__name__}",
                                  "next_step": step, "exit_code": PROBLEM}, ensure_ascii=False, indent=2) + "\n")
        else:
            out.write(f"[FAIL] 內部錯誤：{type(error).__name__}\n下一步：{step}\n")
        return PROBLEM


if __name__ == "__main__":
    raise SystemExit(main())
