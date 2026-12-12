"""Tests for check_wrangler_auth.py: verdicts, exit codes and that nothing personal is printed."""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "check_wrangler_auth.py"
sys.path.insert(0, str(HERE.parent))
import check_wrangler_auth as cw  # noqa: E402

EMAIL = "someone.private@example.org"
ACCOUNT = "Teacher Workspace"
ACCOUNT_ID = "0123456789abcdef0123456789abcdef"
HOME_PATH = "/Users/someone"
# The format Wrangler 4 prints for an encrypted default profile on macOS.
ENCRYPTED = ("🔐 Credentials are stored in: Encrypted file "
             f"({HOME_PATH}/Library/Preferences/.wrangler/config/default.enc) "
             "with key in macOS Keychain (service=wrangler, account=default)\n")


def whoami(**overrides) -> str:
    data = {"loggedIn": True, "authType": "OAuth Token", "email": EMAIL,
            "accounts": [{"name": ACCOUNT, "id": ACCOUNT_ID}],
            "tokenPermissions": ["account:read", "user:read", "d1:write", "offline_access"]}
    data.update(overrides)
    return json.dumps(data)


def run(argv, stdin_text=None, environ=None):
    out = io.StringIO()
    old_stdin = sys.stdin
    if stdin_text is not None:
        sys.stdin = types.SimpleNamespace(buffer=io.BytesIO(stdin_text.encode("utf-8")))
    try:
        code = cw.main(argv, out=out, environ=environ)
    finally:
        sys.stdin = old_stdin
    return code, out.getvalue()


def cli(*args, stdin=None, env=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], input=stdin, capture_output=True, env=env)


class EnvCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def test_nothing_set_and_no_dotenv_passes(self):
        code, text = run(["env", "--dir", str(self.dir)], environ={"PATH": "/usr/bin"})
        self.assertEqual(code, cw.PASSED)
        self.assertEqual(text.count("=unset"), len(cw.KNOWN_VARIABLES))
        self.assertIn("dotenv_file=none", text)

    def test_set_variable_needs_confirmation_and_value_is_never_printed(self):
        secret = "cf-super-secret-token-value-123"
        code, text = run(["env", "--dir", str(self.dir)], environ={"CLOUDFLARE_API_TOKEN": secret})
        self.assertEqual(code, cw.CONFIRM)
        self.assertIn("CLOUDFLARE_API_TOKEN=set", text)
        self.assertNotIn(secret, text)

    def test_deprecated_and_endpoint_overrides_are_caught(self):
        for name in ("CF_ACCOUNT_ID", "CF_API_BASE_URL", "WRANGLER_API_ENVIRONMENT", "CLOUDFLARE_API_HEADERS"):
            code, text = run(["env", "--dir", str(self.dir)], environ={name: "x"})
            self.assertEqual(code, cw.CONFIRM, name)
            self.assertIn(f"{name}=set", text)

    def test_unknown_prefixed_variable_is_reported_by_name(self):
        code, text = run(["env", "--dir", str(self.dir)], environ={"WRANGLER_SOMETHING_NEW": "zzz-value"})
        self.assertEqual(code, cw.CONFIRM)
        self.assertIn("WRANGLER_SOMETHING_NEW=set (other)", text)
        self.assertNotIn("zzz-value", text)

    def test_output_switches_alone_do_not_need_confirmation(self):
        code, text = run(["env", "--dir", str(self.dir)], environ={"WRANGLER_HIDE_BANNER": "true"})
        self.assertEqual(code, cw.PASSED)
        self.assertIn("ignored", text)
        self.assertIn("除了不影響認證的輸出開關", text)

    def test_pages_and_cloud_foundry_variables_are_not_flagged(self):
        code, text = run(["env", "--dir", str(self.dir)], environ={"CF_PAGES": "1", "CF_INSTANCE_GUID": "a"})
        self.assertEqual(code, cw.PASSED, text)

    def test_proxy_variables_need_confirmation(self):
        for name in ("HTTPS_PROXY", "http_proxy"):
            code, text = run(["env", "--dir", str(self.dir)], environ={name: "http://proxy.example:8080"})
            self.assertEqual(code, cw.CONFIRM, name)
            self.assertIn(f"{name}=set (proxy", text)
            self.assertNotIn("proxy.example", text)

    def test_empty_value_still_counts_as_set(self):
        code, text = run(["env", "--dir", str(self.dir)], environ={"CLOUDFLARE_AUTH_PROFILE": ""})
        self.assertEqual(code, cw.CONFIRM)

    def test_dotenv_files_are_listed_by_name_and_never_opened(self):
        names = (".env", ".env.local", ".ENV.production")
        for name in names:
            path = self.dir / name
            path.write_text("CLOUDFLARE_API_TOKEN=do-not-print-me", encoding="utf-8")
            path.chmod(0)  # unreadable: the check must not try to open it
        self.addCleanup(lambda: [(self.dir / n).chmod(0o600) for n in names])
        (self.dir / "env.txt").write_text("x", encoding="utf-8")
        code, text = run(["env", "--dir", str(self.dir)], environ={})
        self.assertEqual(code, cw.CONFIRM)
        for name in names:
            self.assertIn(f"dotenv_file={name}\n", text)
        self.assertNotIn("env.txt", text)
        self.assertNotIn("do-not-print-me", text)

    def test_missing_folder_is_unreadable_without_the_path(self):
        missing = self.dir / "nope"
        code, text = run(["env", "--dir", str(missing)], environ={})
        self.assertEqual(code, cw.UNREADABLE)
        self.assertNotIn(str(missing), text)


class WhoamiCheck(unittest.TestCase):
    def assert_private(self, text):
        for private in (EMAIL, ACCOUNT, ACCOUNT_ID):
            self.assertNotIn(private, text)

    def test_oauth_with_exact_scopes_and_matching_account_passes(self):
        code, text = run(["whoami", "--account-name", ACCOUNT], whoami())
        self.assertEqual(code, cw.PASSED, text)
        self.assertIn("account=match", text)
        self.assert_private(text)

    def test_account_name_ignores_case_and_can_come_from_a_file(self):
        self.assertEqual(run(["whoami", "--account-name", ACCOUNT.upper()], whoami())[0], cw.PASSED)
        with tempfile.TemporaryDirectory() as tmp:
            name_file = Path(tmp) / "account.txt"
            name_file.write_text(ACCOUNT + "\n", encoding="utf-8")
            code, text = run(["whoami", "--account-name-file", str(name_file)], whoami())
        self.assertEqual(code, cw.PASSED, text)
        self.assertIn("account=match", text)

    def test_account_name_and_file_together_are_an_argument_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            name_file = Path(tmp) / "account.txt"
            name_file.write_text(ACCOUNT, encoding="utf-8")
            result = cli("whoami", "--account-name", "Nope", "--account-name-file", str(name_file), stdin=whoami().encode())
        self.assertEqual(result.returncode, cw.USAGE)

    def test_without_account_name_the_account_is_not_checked(self):
        code, text = run(["whoami"], whoami())
        self.assertEqual(code, cw.PASSED)
        self.assertIn("account=not-checked", text)

    def test_no_accounts_is_a_problem(self):
        self.assertEqual(run(["whoami"], whoami(accounts=[]))[0], cw.PROBLEM)

    def test_api_token_auth_type_is_a_problem(self):
        code, text = run(["whoami"], whoami(authType="Account API Token"))
        self.assertEqual(code, cw.PROBLEM)
        self.assertIn("auth_type=other", text)

    def test_extra_scope_is_reported(self):
        scopes = ["account:read", "user:read", "d1:write", "offline_access", "billing:write"]
        code, text = run(["whoami"], whoami(tokenPermissions=scopes))
        self.assertEqual(code, cw.PROBLEM)
        self.assertIn("多出權限：billing:write", text)

    def test_missing_scope_is_reported(self):
        code, text = run(["whoami"], whoami(tokenPermissions=["account:read", "user:read"]))
        self.assertEqual(code, cw.PROBLEM)
        self.assertIn("缺少權限：d1:write", text)

    def test_missing_permissions_field_is_a_problem_not_a_pass(self):
        data = json.loads(whoami())
        del data["tokenPermissions"]
        code, text = run(["whoami"], json.dumps(data))
        self.assertEqual(code, cw.PROBLEM)
        self.assertIn("scopes=missing", text)

    def test_non_string_scopes_are_not_dropped_silently(self):
        scopes = ["account:read", "user:read", "d1:write", {"key": "billing:write"}, ["zone:write"], 42]
        code, text = run(["whoami", "--account-name", ACCOUNT], whoami(tokenPermissions=scopes))
        self.assertEqual(code, cw.PROBLEM)
        self.assertIn("scopes_unrecognized=3", text)

    def test_a_scope_with_a_line_break_cannot_forge_a_verdict(self):
        scopes = ["account:read", "user:read", "d1:write", "zz\nsummary=PASS forged"]
        code, text = run(["whoami"], whoami(tokenPermissions=scopes))
        self.assertEqual(code, cw.PROBLEM)
        self.assertNotIn("summary=PASS forged", text)

    def test_wrong_account_name_mismatches_and_prints_no_names(self):
        code, text = run(["whoami", "--account-name", "Somebody Else"], whoami())
        self.assertEqual(code, cw.PROBLEM)
        self.assertIn("account=mismatch", text)
        self.assertNotIn("Somebody Else", text)
        self.assert_private(text)

    def test_not_logged_in_is_a_problem(self):
        code, text = run(["whoami"], json.dumps({"loggedIn": False}))
        self.assertEqual(code, cw.PROBLEM)
        self.assertIn("logged_in=no", text)

    def test_not_json_or_empty_is_unreadable(self):
        self.assertEqual(run(["whoami"], "Getting User settings...\n")[0], cw.UNREADABLE)
        self.assertEqual(run(["whoami"], "   ")[0], cw.UNREADABLE)
        self.assertEqual(run(["whoami"], "[1, 2]")[0], cw.UNREADABLE)

    def test_bom_and_utf16_files_are_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            bom = Path(tmp) / "bom.json"
            bom.write_bytes(b"\xef\xbb\xbf" + whoami().encode("utf-8"))
            utf16 = Path(tmp) / "utf16.json"
            utf16.write_bytes(whoami().encode("utf-16"))
            self.assertEqual(run(["whoami", "--file", str(bom)])[0], cw.PASSED)
            self.assertEqual(run(["whoami", "--file", str(utf16)])[0], cw.PASSED)


class StorageCheck(unittest.TestCase):
    def test_encrypted_default_profile_passes_and_hides_the_path(self):
        code, text = run(["storage"], "Getting User settings...\n" + ENCRYPTED)
        self.assertEqual(code, cw.PASSED, text)
        self.assertIn("profile=default", text)
        self.assertIn("storage=encrypted", text)
        self.assertIn("key_store=macOS Keychain", text)
        self.assertNotIn(HOME_PATH, text)

    def test_colour_codes_are_ignored(self):
        coloured = ENCRYPTED.replace("Encrypted file", "\x1b[34mEncrypted file").replace("account=default)", "account=default)\x1b[39m")
        self.assertEqual(run(["storage"], coloured)[0], cw.PASSED)

    def test_other_platform_key_stores(self):
        windows = ("🔐 Credentials are stored in: Encrypted file (C:\\Users\\x\\.wrangler\\config\\default.enc) with key in "
                   "Windows Credential Manager via @napi-rs/keyring (service=wrangler, account=default)\n")
        linux = ("🔐 Credentials are stored in: Encrypted file (/home/x/.config/.wrangler/config/default.enc) with key in "
                 "Linux secret-tool (service=wrangler, account=default)\n")
        self.assertIn("key_store=Windows Credential Manager", run(["storage"], windows)[1])
        self.assertIn("key_store=Linux secret-tool", run(["storage"], linux)[1])

    def test_paths_with_brackets_or_spaces_keep_the_default_profile(self):
        bracket = ("🔐 Credentials are stored in: Encrypted file (C:\\Users\\Wang (Work)\\.wrangler\\config\\default.enc) "  # secret-scan: allow（測試用假帳號）
                   "with key in Windows Credential Manager via @napi-rs/keyring (service=wrangler, account=default)\n")
        code, text = run(["storage"], bracket)
        self.assertEqual(code, cw.PASSED, text)
        self.assertNotIn("Wang", text)
        spaced = "🔐 Credentials are stored in: C:\\Users\\John Smith\\.wrangler\\config\\default.toml\n"
        code, text = run(["storage"], spaced)
        self.assertEqual(code, cw.PROBLEM)
        self.assertIn("profile=default", text)
        self.assertEqual(text.count("problem="), 1)

    def test_named_profile_is_a_problem_without_printing_its_name(self):
        named = ("Active profile: work-prof\n" + ENCRYPTED
                 .replace("default.enc", "work-prof.enc").replace("account=default", "account=work-prof"))
        code, text = run(["storage"], named)
        self.assertEqual(code, cw.PROBLEM)
        self.assertIn("profile=non-default", text)
        self.assertNotIn("work-prof", text)
        hidden_banner = ENCRYPTED.replace("default.enc", "staging.enc")
        self.assertEqual(run(["storage"], hidden_banner)[0], cw.PROBLEM)

    def test_plaintext_file_is_a_problem(self):
        code, text = run(["storage"], f"🔐 Credentials are stored in: {HOME_PATH}/.wrangler/config/default.toml\n")
        self.assertEqual(code, cw.PROBLEM)
        self.assertIn("storage=plaintext", text)
        self.assertNotIn(HOME_PATH, text)

    def test_api_token_output_is_a_problem(self):
        text_in = "ℹ️  The API Token is read from the CLOUDFLARE_API_TOKEN environment variable.\n"
        self.assertEqual(run(["storage"], text_in)[0], cw.PROBLEM)

    def test_output_without_a_storage_line_is_unreadable(self):
        self.assertEqual(run(["storage"], "Getting User settings...\n")[0], cw.UNREADABLE)

    def test_expected_scope_warning_is_explained(self):
        code, text = run(["storage"], ENCRYPTED + "Wrangler is missing some expected Oauth scopes.\n")
        self.assertEqual(code, cw.PASSED)
        self.assertIn("預期現象", text)


class CommandLine(unittest.TestCase):
    def test_help_and_pipe(self):
        self.assertEqual(cli("--help").returncode, 0)
        self.assertEqual(cli("whoami", stdin=whoami().encode()).returncode, 0)
        self.assertEqual(cli("whoami", stdin=whoami(authType="Global API Key").encode()).returncode, 2)

    def test_wrong_arguments_use_their_own_exit_code(self):
        result = cli("whoami", "--acount-name", "A", stdin=b"{}")
        self.assertEqual(result.returncode, cw.USAGE)
        self.assertEqual(cli().returncode, cw.USAGE)

    def test_a_legacy_console_encoding_neither_crashes_nor_prints_a_traceback(self):
        env = dict(os.environ, PYTHONIOENCODING="cp1252")
        result = cli("storage", stdin=ENCRYPTED.encode("utf-8"), env=env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)

    def test_internal_error_is_labelled_and_has_no_traceback(self):
        out = io.StringIO()
        original = cw.check_storage
        cw.check_storage = lambda text, out: (_ for _ in ()).throw(RuntimeError("boom /Users/someone"))
        try:
            old_stdin = sys.stdin
            sys.stdin = types.SimpleNamespace(buffer=io.BytesIO(ENCRYPTED.encode()))
            code = cw.main(["storage"], out=out)
        finally:
            sys.stdin = old_stdin
            cw.check_storage = original
        self.assertEqual(code, cw.USAGE)
        self.assertIn("summary=ERROR 內部錯誤（RuntimeError）", out.getvalue())
        self.assertNotIn("/Users/someone", out.getvalue())

    def test_optimised_mode_still_runs(self):
        result = subprocess.run([sys.executable, "-OO", str(SCRIPT), "storage"], input=ENCRYPTED.encode(), capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_env_reads_the_real_environment_by_default(self):
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith(cw.WATCHED_PREFIXES)}
        env["CLOUDFLARE_ACCOUNT_ID"] = "abc"
        with tempfile.TemporaryDirectory() as tmp:
            result = cli("env", "--dir", tmp, env=env)
        self.assertEqual(result.returncode, 3)
        self.assertIn(b"CLOUDFLARE_ACCOUNT_ID=set", result.stdout)
        self.assertNotIn(b"=abc", result.stdout)


if __name__ == "__main__":
    unittest.main()
