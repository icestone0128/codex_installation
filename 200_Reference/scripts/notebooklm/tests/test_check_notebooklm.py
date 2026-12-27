"""Tests for check_notebooklm.py: verdicts, exit codes, and that it stays read-only and private."""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "check_notebooklm.py"
sys.path.insert(0, str(HERE.parent))
import check_notebooklm as cn  # noqa: E402

EMAIL = "someone.private@example.org"
VERSION = "9.9.9"


class FakeHome:
    """A home folder laid out the way uv, nlm and the three Agents leave it."""

    def __init__(self, root: Path):
        self.home = root / "home"
        self.project = root / "project"
        self.home.mkdir()
        self.project.mkdir()
        self.bin = self.home / ".local" / "bin"
        self.bin.mkdir(parents=True)
        self.download = self.home / "Documents" / "NotebookLM"
        self.storage = self.home / ".notebooklm-mcp-cli"

    # --- CLI -------------------------------------------------------------
    def install_cli(self, version: str = VERSION) -> None:
        tool = self.home / ".local" / "share" / "uv" / "tools" / "notebooklm-mcp-cli"
        (tool / "bin").mkdir(parents=True)
        site = tool / "lib" / "python3.12" / "site-packages"
        (site / f"notebooklm_mcp_cli-{version}.dist-info").mkdir(parents=True)
        for name in ("nlm", "notebooklm-mcp"):
            real = tool / "bin" / name
            real.write_text("#!/bin/sh\necho should-never-run >&2\nexit 99\n")
            real.chmod(0o755)
            (self.bin / name).symlink_to(real)

    # --- login data ----------------------------------------------------------
    def login(self, profile: str = "default", protected: bool = True) -> None:
        folder = self.storage / "profiles" / profile
        folder.mkdir(parents=True)
        (folder / ("credentials.enc" if protected else "cookies.json")).write_text("secret-cookie-blob")
        (folder / "metadata.json").write_text(json.dumps({"email": EMAIL}))

    # --- MCP configs -----------------------------------------------------------
    def entry(self, download: bool = True, extra_env: dict | None = None) -> dict:
        env = {"NOTEBOOKLM_DOWNLOAD_DIR": str(self.download)} if download else {}
        env.update(extra_env or {})
        return {"command": str(self.bin / "notebooklm-mcp"), "args": [], "env": env}

    def claude(self, servers: dict | None = None, projects: dict | None = None) -> None:
        data = {"oauthAccount": {"emailAddress": EMAIL}, "mcpServers": servers or {}}
        if projects:
            data["projects"] = projects
        (self.home / ".claude.json").write_text(json.dumps(data))

    def codex(self, text: str) -> None:
        (self.home / ".codex").mkdir(exist_ok=True)
        (self.home / ".codex" / "config.toml").write_text(text)

    def codex_entry(self, name: str = "gemini-notebook-mcp", download: bool = True) -> None:
        lines = [f"[mcp_servers.{name}]", f'command = "{self.bin / "notebooklm-mcp"}"', "args = []"]
        if download:
            lines += ["", f"[mcp_servers.{name}.env]", f'NOTEBOOKLM_DOWNLOAD_DIR = "{self.download}"']
        self.codex('model = "x"\n\n' + "\n".join(lines) + "\n")

    def antigravity(self, servers: dict, where: str = "config") -> Path:
        path = self.home / ".gemini" / where / "mcp_config.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"mcpServers": servers}, indent=2))
        return path

    def all_good(self) -> None:
        self.install_cli()
        self.login()
        self.download.mkdir(parents=True)
        self.claude({"gemini-notebook-mcp": self.entry()})
        self.codex_entry()
        self.antigravity({"gemini-notebook-mcp": self.entry()}, "config")
        self.antigravity({"gemini-notebook-mcp": self.entry()}, "antigravity")

    def environ(self, **extra) -> dict:
        env = {"PATH": str(self.bin), "HOME": str(self.home)}
        env.update(extra)
        return env


def run(fake: FakeHome, *extra_args, environ=None):
    out = io.StringIO()
    argv = ["--home", str(fake.home), "--project", str(fake.project), *extra_args]
    code = cn.main(argv, out=out, environ=fake.environ() if environ is None else environ)
    return code, out.getvalue()


def line_for(text: str, key: str) -> str:
    for line in text.splitlines():
        if f" {key}：" in line or line.startswith(f"[OK] {key}") or f"] {key}：" in line:
            return line
    return ""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.fake = FakeHome(Path(self.tmp.name))

    def assertPrivate(self, text: str) -> None:
        self.assertNotIn(EMAIL, text)
        self.assertNotIn(str(self.fake.home), text)
        self.assertNotIn("secret-cookie-blob", text)
        self.assertNotIn("Traceback", text)


class HappyPath(Base):
    def test_everything_in_place_is_all_ok_and_exit_zero(self):
        self.fake.all_good()
        code, text = run(self.fake)
        self.assertEqual(code, 0, text)
        self.assertNotIn("[WARN]", text)
        self.assertNotIn("[FAIL]", text)
        self.assertIn(VERSION, text)
        self.assertIn("protected", text)
        self.assertIn("下一步：", text)
        self.assertEqual(text.count("下一步："), 1)
        self.assertPrivate(text)

    def test_download_dir_is_shown_with_tilde(self):
        self.fake.all_good()
        _, text = run(self.fake)
        self.assertIn("~/Documents/NotebookLM", text)

    def test_home_can_come_from_environment_variable(self):
        self.fake.all_good()
        out = io.StringIO()
        env = {"PATH": str(self.fake.bin), "NOTEBOOKLM_CHECK_HOME": str(self.fake.home)}
        code = cn.main(["--project", str(self.fake.project)], out=out, environ=env)
        self.assertEqual(code, 0, out.getvalue())

    def test_storage_dir_override_variable_is_honoured(self):
        self.fake.all_good()
        moved = self.fake.home / "elsewhere"
        self.fake.storage.rename(moved)
        code, text = run(self.fake, environ=self.fake.environ(NOTEBOOKLM_MCP_CLI_PATH=str(moved)))
        self.assertEqual(code, 0, text)


class ReadOnly(Base):
    def snapshot(self):
        return {str(p): p.stat().st_mtime_ns for p in Path(self.tmp.name).rglob("*")}

    def test_nothing_is_written_and_no_program_is_run(self):
        self.fake.all_good()
        before = self.snapshot()
        code, text = run(self.fake)
        self.assertEqual(code, 0, text)
        self.assertEqual(before, self.snapshot())
        self.assertNotIn("should-never-run", text)

    def test_missing_storage_dir_is_not_created(self):
        self.fake.install_cli()
        run(self.fake)
        self.assertFalse(self.fake.storage.exists())


class CliChecks(Base):
    def test_missing_cli_fails_and_next_step_is_install(self):
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("[FAIL] nlm", text)
        self.assertIn("uv tool install", text.split("下一步：", 1)[1])
        self.assertPrivate(text)

    def test_cli_installed_but_not_on_path_is_a_warning(self):
        self.fake.all_good()
        code, text = run(self.fake, environ=self.fake.environ(PATH="/nonexistent"))
        self.assertEqual(code, 1)
        self.assertIn("PATH", text)
        self.assertNotIn("[FAIL] nlm", text)

    def test_a_version_with_a_published_hole_is_a_warning(self):
        for version, old in (("0.16.9", True), ("0.21.1", True), ("0.21.2", False), ("0.21.10", False), ("1.0", False), ("dev", False)):
            with self.subTest(version=version):
                self.assertEqual(cn._older(version, cn.SAFE_VERSION), old)
        self.fake.all_good()
        site = next(self.fake.home.rglob("notebooklm_mcp_cli-*.dist-info"))
        site.rename(site.with_name("notebooklm_mcp_cli-0.20.3.dist-info"))
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("[WARN] 版本", text)
        self.assertIn("要 0.21.2 以上", text)
        self.assertIn("重新開啟三個 Agent", text.split("下一步：", 1)[1])

    def test_unknown_version_is_a_warning(self):
        self.fake.all_good()
        site = next(self.fake.home.rglob("notebooklm_mcp_cli-*.dist-info"))
        site.rename(site.parent / "something-else")
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("[WARN] 版本", text)


class LoginChecks(Base):
    def test_no_login_data_fails_and_points_to_visible_login(self):
        self.fake.all_good()
        for path in sorted(self.fake.storage.rglob("*"), reverse=True):
            path.unlink() if path.is_file() else path.rmdir()
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("[FAIL] 登入資料", text)
        self.assertIn("nlm login", text.split("下一步：", 1)[1])

    def test_plain_file_mode_is_reported_as_plain(self):
        self.fake.all_good()
        enc = self.fake.storage / "profiles" / "default" / "credentials.enc"
        enc.rename(enc.with_name("cookies.json"))
        code, text = run(self.fake)
        self.assertIn("plain", text)
        self.assertPrivate(text)

    def test_default_profile_missing_but_other_profile_present_warns(self):
        self.fake.install_cli()
        self.fake.login(profile="work")
        _, text = run(self.fake)
        self.assertIn("[WARN] 登入資料", text)

    def test_profile_names_are_never_printed(self):
        self.fake.all_good()
        self.fake.login(profile=EMAIL)
        _, text = run(self.fake)
        self.assertPrivate(text)

    def test_legacy_auth_file_is_a_warning(self):
        self.fake.all_good()
        legacy = self.fake.home / ".notebooklm-mcp"
        legacy.mkdir()
        (legacy / "auth.json").write_text("{}")
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("[WARN] 舊版登入檔", text)


class McpChecks(Base):
    def test_antigravity_entry_without_download_dir_warns(self):
        self.fake.all_good()
        self.fake.antigravity({"gemini-notebook-mcp": self.fake.entry(download=False)}, "antigravity")
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("[WARN] AntiGravity", text)
        self.assertIn("NOTEBOOKLM_DOWNLOAD_DIR", text.split("下一步：", 1)[1])

    def test_agent_without_any_entry_fails(self):
        self.fake.all_good()
        self.fake.codex('model = "x"\n')
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("[FAIL] Codex", text)
        self.assertIn("Codex", text.split("下一步：", 1)[1])

    def test_server_name_does_not_matter_only_command(self):
        self.fake.all_good()
        self.fake.claude({"my-notes": self.fake.entry()})
        self.fake.codex_entry(name="custom_name")
        code, text = run(self.fake)
        self.assertEqual(code, 0, text)

    def test_name_alone_without_matching_command_is_not_enough(self):
        self.fake.all_good()
        self.fake.claude({"gemini-notebook-mcp": {"command": "/usr/bin/true", "args": []}})
        code, text = run(self.fake)
        self.assertIn("[FAIL] Claude", text)

    def test_claude_project_scope_and_mcp_json_are_read(self):
        self.fake.all_good()
        self.fake.claude({}, projects={str(self.fake.project): {"mcpServers": {"nb": self.fake.entry()}}})
        code, text = run(self.fake)
        self.assertEqual(code, 0, text)
        self.fake.claude({})
        (self.fake.project / ".mcp.json").write_text(json.dumps({"mcpServers": {"nb": self.fake.entry()}}))
        code, text = run(self.fake)
        self.assertEqual(code, 0, text)

    def test_project_agents_config_counts_for_antigravity(self):
        self.fake.all_good()
        for where in ("config", "antigravity"):
            (self.fake.home / ".gemini" / where / "mcp_config.json").unlink()
        (self.fake.project / ".agents").mkdir()
        (self.fake.project / ".agents" / "mcp_config.json").write_text(
            json.dumps({"mcpServers": {"nb": self.fake.entry()}}))
        code, text = run(self.fake)
        self.assertEqual(code, 0, text)

    def test_cookie_variables_in_mcp_config_warn_without_value(self):
        self.fake.all_good()
        self.fake.claude({"gemini-notebook-mcp": self.fake.entry(extra_env={"NOTEBOOKLM_COOKIES": "SID=topsecret"})})
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("NOTEBOOKLM_COOKIES", text)
        self.assertNotIn("topsecret", text)

    def test_different_download_dirs_warn(self):
        self.fake.all_good()
        other = self.fake.home / "Downloads" / "nb"
        entry = self.fake.entry()
        entry["env"]["NOTEBOOKLM_DOWNLOAD_DIR"] = str(other)
        self.fake.antigravity({"gemini-notebook-mcp": entry}, "antigravity")
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("[WARN] 下載資料夾", text)
        self.assertPrivate(text)

    def test_download_dir_with_email_is_masked(self):
        self.fake.all_good()
        target = self.fake.home / f"GoogleDrive-{EMAIL}" / "NB"
        target.mkdir(parents=True)
        entry = self.fake.entry()
        entry["env"]["NOTEBOOKLM_DOWNLOAD_DIR"] = str(target)
        self.fake.claude({"nb": entry})
        self.fake.antigravity({"nb": entry}, "config")
        self.fake.antigravity({"nb": entry}, "antigravity")
        self.fake.codex(f'[mcp_servers.nb]\ncommand = "{self.fake.bin / "notebooklm-mcp"}"\n'
                        f'env = {{ NOTEBOOKLM_DOWNLOAD_DIR = "{target}" }}\n')
        code, text = run(self.fake)
        self.assertEqual(code, 0, text)
        self.assertPrivate(text)

    def test_missing_download_folder_warns(self):
        self.fake.all_good()
        self.fake.download.rmdir()
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("[WARN] 下載資料夾", text)

    def test_command_that_does_not_exist_warns(self):
        self.fake.all_good()
        entry = self.fake.entry()
        entry["command"] = str(self.fake.home / "gone" / "notebooklm-mcp")
        self.fake.claude({"nb": entry})
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("[WARN] Claude", text)

    def test_broken_json_warns_without_traceback(self):
        self.fake.all_good()
        (self.fake.home / ".gemini" / "antigravity" / "mcp_config.json").write_text("{ not json")
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("讀不懂", text)
        self.assertPrivate(text)

    def test_codex_fallback_parser_matches_tomllib(self):
        self.fake.all_good()
        text = (self.fake.home / ".codex" / "config.toml").read_text()
        self.assertEqual(cn._parse_codex_fallback(text), cn._parse_codex(text))
        inline = f'[mcp_servers.nb]\ncommand = "/x/notebooklm-mcp"\nenv = {{ NOTEBOOKLM_DOWNLOAD_DIR = "/d" }}\n'
        self.assertEqual(cn._parse_codex_fallback(inline)["nb"]["env"], {"NOTEBOOKLM_DOWNLOAD_DIR": "/d"})

    def test_json_output_is_machine_readable(self):
        self.fake.all_good()
        code, text = run(self.fake, "--json")
        data = json.loads(text)
        self.assertEqual(code, 0)
        self.assertEqual(data["exit_code"], 0)
        self.assertTrue(all(item["status"] == "OK" for item in data["checks"]))
        self.assertIn("next_step", data)
        self.assertPrivate(text)


TRICKY_TOML = """# top comment
model = "x"  # trailing

[mcp_servers.nb]   # the NotebookLM server
command = "/x/bin/notebooklm-mcp"  # path with # inside? no
args = []
env.NOTEBOOKLM_DOWNLOAD_DIR = "/d/with # hash"

[mcp_servers.quoted]
command = '/y/notebooklm-mcp' # literal string
env = { NOTEBOOKLM_DOWNLOAD_DIR = "/e", OTHER = 'v' } # inline

[[mcp_servers.listed]]
command = "/z/notebooklm-mcp"

[mcp_servers."dotted.name"]
command = "/w/notebooklm-mcp"
[mcp_servers."dotted.name".env]
NOTEBOOKLM_DOWNLOAD_DIR = "/f" # comment after value
"""

EXPECTED_TRICKY = {
    "nb": {"command": "/x/bin/notebooklm-mcp", "env": {"NOTEBOOKLM_DOWNLOAD_DIR": "/d/with # hash"}},
    "quoted": {"command": "/y/notebooklm-mcp", "env": {"NOTEBOOKLM_DOWNLOAD_DIR": "/e", "OTHER": "v"}},
    "dotted.name": {"command": "/w/notebooklm-mcp", "env": {"NOTEBOOKLM_DOWNLOAD_DIR": "/f"}},
}


class FallbackToml(Base):
    def test_fallback_handles_comments_dotted_keys_and_array_tables(self):
        self.assertEqual(cn._parse_codex_fallback(TRICKY_TOML), EXPECTED_TRICKY)

    @unittest.skipIf(cn.tomllib is None, "tomllib needs Python 3.11+")
    def test_fallback_agrees_with_tomllib(self):
        self.assertEqual(cn._parse_codex(TRICKY_TOML), EXPECTED_TRICKY)

    def test_whole_check_with_fallback_parser_and_dotted_env_key(self):
        self.fake.all_good()
        self.fake.codex(f'[mcp_servers.notebooklm] # NotebookLM\n'
                        f'command = "{self.fake.bin / "notebooklm-mcp"}"\n'
                        f'env.NOTEBOOKLM_DOWNLOAD_DIR = "{self.fake.download}"\n')
        saved = cn.tomllib
        cn.tomllib = None
        try:
            code, text = run(self.fake)
        finally:
            cn.tomllib = saved
        self.assertEqual(code, 0, text)
        self.assertIn("[OK] Codex MCP", text)


class Resilience(Base):
    def lock(self, path: Path) -> None:
        path.chmod(0o000)
        self.addCleanup(path.chmod, 0o755)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root ignores permissions")
    def test_unreadable_profiles_folder_warns_and_other_checks_still_run(self):
        self.fake.all_good()
        self.lock(self.fake.storage / "profiles")
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("[WARN] 登入資料", text)
        self.assertIn("[OK] Claude MCP", text)
        self.assertIn("[OK] AntiGravity MCP", text)
        self.assertPrivate(text)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root ignores permissions")
    def test_unreadable_storage_and_gemini_folders_do_not_abort(self):
        self.fake.all_good()
        self.lock(self.fake.storage)
        self.lock(self.fake.home / ".gemini")
        code, text = run(self.fake)
        self.assertEqual(code, 1)
        self.assertIn("[WARN] 登入資料", text)
        self.assertIn("[OK] Codex MCP", text)
        self.assertNotIn("內部錯誤", text)
        self.assertPrivate(text)

    def test_one_crashing_check_becomes_warn_not_abort(self):
        self.fake.all_good()
        saved = cn.check_login
        cn.check_login = lambda ctx: 1 / 0
        try:
            code, text = run(self.fake)
        finally:
            cn.check_login = saved
        self.assertEqual(code, 1)
        self.assertIn("ZeroDivisionError", text)
        self.assertIn("[OK] Codex MCP", text)

    def test_internal_error_with_json_flag_is_still_json(self):
        self.fake.all_good()
        saved = cn.collect
        cn.collect = lambda ctx: 1 / 0
        try:
            code, text = run(self.fake, "--json")
        finally:
            cn.collect = saved
        self.assertEqual(code, 1)
        data = json.loads(text)
        self.assertEqual(data["exit_code"], 1)
        self.assertIn("ZeroDivisionError", data["error"])
        self.assertIn("next_step", data)
        self.assertPrivate(text)


class Usage(unittest.TestCase):
    def test_unknown_argument_exits_two(self):
        proc = subprocess.run([sys.executable, str(SCRIPT), "--bogus"], capture_output=True)
        self.assertEqual(proc.returncode, 2)

    def test_home_that_is_not_a_folder_exits_two(self):
        proc = subprocess.run([sys.executable, str(SCRIPT), "--home", "/nonexistent/nowhere"],
                              capture_output=True)
        self.assertEqual(proc.returncode, 2)

    def test_runs_on_system_python_three_nine_syntax(self):
        source = SCRIPT.read_text(encoding="utf-8")
        import ast
        ast.parse(source, feature_version=(3, 9))


if __name__ == "__main__":
    unittest.main()
