#!/usr/bin/env python3
"""Read-only checks for the Cloudflare D1 OAuth setup (LazyPack Item 46).

Three checks, each one reads only what it is given and prints a verdict that
never contains an e-mail address, account name, account ID, token or file path:

  env      Which variables Wrangler may read for auth, account, profile or API
           endpoints are set (names only, never values): every CLOUDFLARE_*,
           CF_* and WRANGLER_* variable and the proxy variables Wrangler
           honours, plus the .env files in the project folder (names only; the
           files are never opened). They can override the OAuth login or route
           the token through another host. Variables outside those names are
           not checked.
  whoami   Judge the output of `wrangler whoami --json` (stdin or --file):
           logged in, authType is "OAuth Token", the token holds exactly
           account:read, user:read and d1:write (plus offline_access), and,
           with an account name, whether that account is one of the accounts.
  storage  Judge the plain `wrangler whoami` output (stdin or --file): the
           default profile is in use, and the credentials are an encrypted file
           with the key in the OS key store rather than a plaintext file.

Pipe Wrangler straight into this script: run on their own, both whoami forms
print the e-mail address and account IDs.

Exit codes: 0 passed; 1 the input could not be read; 2 a problem was found;
3 something the user has to confirm; 4 wrong arguments or an internal error.

Examples:
  python3 check_wrangler_auth.py env --dir .
  wrangler whoami --json | python3 check_wrangler_auth.py whoami --account-name "My Account"
  wrangler whoami | python3 check_wrangler_auth.py storage
"""

from __future__ import annotations  # "list[str] | None" hints on Python 3.9

import argparse
import json
import os
import re
import sys
from pathlib import Path

PASSED, UNREADABLE, PROBLEM, CONFIRM, USAGE = 0, 1, 2, 3, 4

# Named so a reader can see what is checked; any other CLOUDFLARE_*, CF_* or
# WRANGLER_* variable that is set is reported too (Wrangler keeps adding them,
# and the CF_* names are still read as deprecated aliases).
KNOWN_VARIABLES = (
    "CLOUDFLARE_API_TOKEN", "CLOUDFLARE_API_KEY", "CLOUDFLARE_EMAIL", "CLOUDFLARE_ACCOUNT_ID",
    "CLOUDFLARE_AUTH_PROFILE", "CLOUDFLARE_AUTH_USE_KEYRING", "CLOUDFLARE_API_BASE_URL",
    "CLOUDFLARE_API_HEADERS", "CLOUDFLARE_COMPLIANCE_REGION", "WRANGLER_AUTH_DOMAIN",
    "WRANGLER_AUTH_URL", "WRANGLER_TOKEN_URL", "WRANGLER_CLIENT_ID", "WRANGLER_API_ENVIRONMENT",
    "WRANGLER_CF_AUTHORIZATION_TOKEN", "CF_API_TOKEN", "CF_API_KEY", "CF_EMAIL", "CF_ACCOUNT_ID",
    "CF_API_BASE_URL",
)
WATCHED_PREFIXES = ("CLOUDFLARE_", "CF_", "WRANGLER_")
# Wrangler sends its API requests, token included, through these when set.
PROXY_VARIABLES = ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy")
# Output and logging switches that cannot change who is logged in or where requests go.
HARMLESS_VARIABLES = frozenset({
    "WRANGLER_HIDE_BANNER", "WRANGLER_SEND_METRICS", "WRANGLER_LOG", "WRANGLER_LOG_PATH",
    "WRANGLER_LOG_SANITIZE", "WRANGLER_OUTPUT_FILE_DIRECTORY", "WRANGLER_OUTPUT_FILE_PATH",
})
# Set by Cloudflare Pages builds and by Cloud Foundry; they share the CF_ prefix only.
HARMLESS_PREFIXES = ("CF_PAGES", "CF_INSTANCE_")
REQUIRED_SCOPES = frozenset({"account:read", "user:read", "d1:write"})
ALLOWED_EXTRA_SCOPES = frozenset({"offline_access"})
SCOPE_SHAPE = re.compile(r"[a-z0-9_.-]+(?::[a-z0-9_.-]+)?")
OAUTH_AUTH_TYPE = "OAuth Token"
STORAGE_MARKER = "credentials are stored in:"
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
KEY_STORES = (("macos keychain", "macOS Keychain"), ("windows credential manager", "Windows Credential Manager"),
              ("secret-tool", "Linux secret-tool"), ("os keyring", "OS keyring"))
TOKEN_FROM_ENV = ("the api token is read from", "global api key")


def _say(out, line: str) -> None:
    out.write(line + "\n")


def check_env(folder: Path, environ, out) -> int:
    """Report watched variables by name and the names of .env files in folder."""
    flagged = []
    for name in KNOWN_VARIABLES:
        present = name in environ
        _say(out, f"{name}={'set' if present else 'unset'}")
        if present:
            flagged.append(name)
    for name in sorted(environ):
        if name in KNOWN_VARIABLES or not name.upper().startswith(WATCHED_PREFIXES):
            continue
        if name.upper() in HARMLESS_VARIABLES or name.upper().startswith(HARMLESS_PREFIXES):
            _say(out, f"{name}=set (not auth-related, ignored)")
            continue
        _say(out, f"{name}=set (other)")
        flagged.append(name)
    for name in PROXY_VARIABLES:
        if name in environ:
            _say(out, f"{name}=set (proxy: requests and the token pass through it)")
            flagged.append(name)
    try:
        # macOS and Windows file names ignore case, so Wrangler also reads ".ENV".
        dotenv = sorted(p.name for p in folder.iterdir() if p.name.lower().startswith(".env"))
    except OSError as error:
        _say(out, f"summary=UNREADABLE 讀不到資料夾（{type(error).__name__}）")
        return UNREADABLE
    for name in dotenv:
        _say(out, f"dotenv_file={name}")
    if not dotenv:
        _say(out, "dotenv_file=none")
    if flagged or dotenv:
        _say(out, "summary=CONFIRM 有變數已設定或資料夾裡有 .env：請本人確認它們指向選定的帳號與官方端點"
                  "（不要開檔、不要印出值）；沒釐清前，whoami 與 D1 結果不能代表 default OAuth")
        return CONFIRM
    _say(out, "summary=PASS 除了不影響認證的輸出開關，沒有設定 CLOUDFLARE_、CF_、WRANGLER_ 開頭的變數或代理伺服器，"
              "資料夾沒有 .env（其他名稱的變數未檢查）")
    return PASSED


def check_whoami(text: str, account_name: str | None, out) -> int:
    """Judge `wrangler whoami --json`; prints scope names but no personal data."""
    try:
        data = json.loads(text)
    except ValueError:
        _say(out, "summary=UNREADABLE 不是 JSON；請用 `wrangler whoami --json` 的輸出")
        return UNREADABLE
    if not isinstance(data, dict):
        _say(out, "summary=UNREADABLE JSON 最外層不是物件")
        return UNREADABLE
    if data.get("loggedIn") is not True:
        _say(out, "logged_in=no")
        _say(out, "summary=PROBLEM 沒有登入；照〈Wrangler OAuth 讀寫授權〉登入，不要改用 API token")
        return PROBLEM
    _say(out, "logged_in=yes")
    problems = []
    auth_type = data.get("authType")
    if auth_type == OAUTH_AUTH_TYPE:
        _say(out, "auth_type=oauth")
    else:
        _say(out, f"auth_type={'missing' if auth_type is None else 'other'}")
        problems.append("authType 不是 OAuth Token：環境變數或 .env 蓋過了 OAuth，先跑 env 檢查釐清")
    raw_scopes = data.get("tokenPermissions")
    if not isinstance(raw_scopes, list):
        _say(out, "scopes=missing")
        problems.append("輸出沒有 tokenPermissions 清單，無法核對權限範圍")
    else:
        # Wrangler prints plain scope strings; anything else is not something to trust or echo.
        scopes = {s.strip() for s in raw_scopes if isinstance(s, str) and SCOPE_SHAPE.fullmatch(s.strip())}
        odd = len(raw_scopes) - sum(1 for s in raw_scopes if isinstance(s, str) and SCOPE_SHAPE.fullmatch(s.strip()))
        _say(out, "scopes=" + ",".join(sorted(scopes)))
        if odd:
            _say(out, f"scopes_unrecognized={odd}")
            problems.append(f"有 {odd} 項權限不是一般的權限名稱，無法確認範圍")
        missing = sorted(REQUIRED_SCOPES - scopes)
        extra = sorted(scopes - REQUIRED_SCOPES - ALLOWED_EXTRA_SCOPES)
        if missing:
            problems.append("缺少權限：" + "、".join(missing))
        if extra:
            problems.append("多出權限：" + "、".join(extra) + "（回報差異，不自行重登或撤權）")
    accounts = data.get("accounts")
    accounts = accounts if isinstance(accounts, list) else []
    _say(out, f"accounts={len(accounts)}")
    if not accounts:
        problems.append("這個登入看不到任何帳號")
    if account_name is None:
        _say(out, "account=not-checked")
    else:
        wanted = account_name.strip().casefold()
        names = [a.get("name") for a in accounts if isinstance(a, dict)]
        matched = bool(wanted) and any(isinstance(n, str) and n.strip().casefold() == wanted for n in names)
        _say(out, f"account={'match' if matched else 'mismatch'}")
        if not matched:
            problems.append("選定的帳號不在這個登入可用的帳號裡")
    if problems:
        for problem in problems:
            _say(out, f"problem={problem}")
        _say(out, "summary=PROBLEM")
        return PROBLEM
    _say(out, "summary=PASS 已用 OAuth 登入，權限只有 account:read、user:read、d1:write（與 offline_access）")
    return PASSED


def _stored_file(where: str) -> str:
    """File name inside 'Encrypted file (<path>) with key in …', or of the plaintext path.

    The path may hold spaces or brackets (a Windows user folder such as
    "Wang (Work)"), so the encrypted form is cut at " with key in ", and a
    plaintext line is the whole path.
    """
    match = re.match(r"encrypted file \((.*)\) with key in ", where)
    path = match.group(1) if match else where
    return re.split(r"[\\/]", path.strip())[-1]


def check_storage(text: str, out) -> int:
    """Judge the profile and credential store that plain `wrangler whoami` reports."""
    plain = ANSI.sub("", text)
    lowered_text = plain.lower()
    if "missing some expected oauth scopes" in lowered_text:
        _say(out, "note=限定權限後出現 missing some expected Oauth scopes 是預期現象，不要照提示重新登入")
    if any(marker in lowered_text for marker in TOKEN_FROM_ENV):
        _say(out, "summary=PROBLEM 用的是 API token 或 Global API Key，不是 OAuth：先跑 env 檢查釐清")
        return PROBLEM
    line = next((ln for ln in plain.splitlines() if STORAGE_MARKER in ln.lower()), None)
    if line is None:
        _say(out, "summary=UNREADABLE 輸出沒有「Credentials are stored in:」：可能沒登入，或不是不帶 --json 的 whoami 輸出")
        return UNREADABLE
    where = line.lower().split(STORAGE_MARKER, 1)[1].strip()
    problems = []
    file_name = _stored_file(where)
    account_field = re.search(r"account=([^,)\s]+)", where)
    non_default = ("active profile:" in lowered_text
                   or file_name not in ("default.enc", "default.toml")
                   or (account_field is not None and account_field.group(1) != "default"))
    _say(out, f"profile={'non-default' if non_default else 'default'}")
    if non_default:
        problems.append("用的不是 default profile（`CLOUDFLARE_AUTH_PROFILE`、目錄綁定或 API 環境切換）；"
                        "先釐清，必要時在專案外的資料夾重跑")
    if where.startswith("encrypted file") and " with key in " in where:
        key_store = next((label for needle, label in KEY_STORES if needle in where), "other")
        _say(out, "storage=encrypted")
        _say(out, f"key_store={key_store}")
    else:
        _say(out, "storage=plaintext")
        problems.append("憑證還是明文檔：先跑 `wrangler auth keyring` 說明現況，取得同意後才 "
                        "`wrangler auth keyring enable`，不要重新登入")
    if problems:
        for problem in problems:
            _say(out, f"problem={problem}")
        _say(out, "summary=PROBLEM")
        return PROBLEM
    _say(out, "summary=PASS default profile，憑證是加密檔，金鑰放在系統的金鑰儲存")
    return PASSED


def _decode(raw: bytes) -> str:
    """UTF-8 (with or without BOM) or UTF-16 with a BOM, whatever the console code page is."""
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16", "replace")
    return raw.decode("utf-8-sig", "replace")


def _read_input(path: str | None) -> str | None:
    try:
        raw = Path(path).read_bytes() if path else sys.stdin.buffer.read()
    except OSError:
        return None
    return _decode(raw)


class _Parser(argparse.ArgumentParser):
    def error(self, message):  # argparse would exit 2, which means "problem found" here
        self.print_usage(sys.stderr)
        sys.stderr.write(f"參數錯誤：{message}\n")
        raise SystemExit(USAGE)


def _run(argv, out, environ) -> int:
    cli = _Parser(description=(__doc__ or "").split("\n\n", 1)[0],
                  epilog="結束碼：0 通過；1 讀不到輸入；2 有問題；3 要本人確認；4 參數錯誤或內部錯誤",
                  formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = cli.add_subparsers(dest="check", parser_class=_Parser)
    env_cli = sub.add_parser("env", help="列出 CLOUDFLARE_、CF_、WRANGLER_ 開頭的變數有沒有設定，以及 .env 檔名（不讀值、不開檔）")
    env_cli.add_argument("--dir", default=".", help="要看 .env 的專案資料夾（預設目前資料夾）")
    who_cli = sub.add_parser("whoami", help="判讀 `wrangler whoami --json`（從 stdin 或 --file）")
    account_args = who_cli.add_mutually_exclusive_group()
    account_args.add_argument("--account-name", help="選定的 Cloudflare 帳號名稱（不分大小寫）；只回報相符或不相符")
    account_args.add_argument("--account-name-file",
                              help="改從這個 UTF-8 檔案的第一行讀帳號名稱，名稱就不會留在指令紀錄裡")
    who_cli.add_argument("--file", help="改從檔案讀（UTF-8 或帶 BOM 的 UTF-16）")
    store_cli = sub.add_parser("storage", help="判讀不帶 --json 的 `wrangler whoami` 的 profile 與憑證存放位置")
    store_cli.add_argument("--file", help="改從檔案讀（UTF-8 或帶 BOM 的 UTF-16）")
    args = cli.parse_args(argv)
    if args.check is None:
        cli.error("要指定 env、whoami 或 storage")
    if args.check == "env":
        return check_env(Path(args.dir), os.environ if environ is None else environ, out)
    text = _read_input(args.file)
    if text is None or not text.strip():
        _say(out, "summary=UNREADABLE 沒有讀到輸入")
        return UNREADABLE
    if args.check == "whoami":
        account = args.account_name
        if args.account_name_file:
            try:
                lines = _decode(Path(args.account_name_file).read_bytes()).splitlines()
            except OSError:
                lines = []
            if not lines or not lines[0].strip():
                _say(out, "summary=UNREADABLE 讀不到帳號名稱檔")
                return UNREADABLE
            account = lines[0]
        return check_whoami(text, account, out)
    return check_storage(text, out)


def main(argv: list | None = None, out=None, environ=None) -> int:
    if out is None:
        reconfigure = getattr(sys.stdout, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")  # a cp1252 console cannot print the verdicts
            except (ValueError, OSError):
                pass
        out = sys.stdout
    try:
        return _run(argv, out, environ)
    except SystemExit:
        raise
    except Exception as error:  # never let a traceback print local paths
        _say(out, f"summary=ERROR 內部錯誤（{type(error).__name__}）")
        return USAGE


if __name__ == "__main__":
    raise SystemExit(main())
