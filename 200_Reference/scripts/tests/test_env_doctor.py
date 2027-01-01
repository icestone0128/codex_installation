"""Tests for env_doctor.py (read-only environment check for LazyPack Item 72).

Run: python3 -m unittest 200_Reference/scripts/tests/test_env_doctor.py   (from the repo root)
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "env_doctor.py"
spec = importlib.util.spec_from_file_location("env_doctor", str(SCRIPT))
doctor = importlib.util.module_from_spec(spec)
sys.modules["env_doctor"] = doctor
spec.loader.exec_module(doctor)

ALL_TOOLS = ("git", "gh", "node", "npm", "brew", "uv", "chezmoi", "codex", "claude", "agy")


def fake_which(present):
    return lambda name: ("/fake/bin/" + name) if name in present else None


def fake_runner(versions=None, gh_login=0, calls=None):
    versions = versions or {}

    def runner(argv, timeout=15):
        if calls is not None:
            calls.append(list(argv))
        name = os.path.basename(argv[0])
        if name == "gh" and argv[1:3] == ["auth", "status"]:
            return gh_login, "status"
        return 0, versions.get(name, name + " version 30.1.2")
    return runner


def by_name(results):
    return {entry["name"]: entry for entry in results}


class EnvDoctorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name) / "home"
        self.home.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def collect(self, present=ALL_TOOLS, system="Darwin", **kwargs):
        kwargs.setdefault("runner", fake_runner())
        kwargs.setdefault("env", {"SHELL": "/bin/zsh"})
        kwargs.setdefault("version_info", (3, 12, 1))
        return doctor.collect(which=fake_which(present), home=self.home, system=system, release="", **kwargs)

    def ready_home(self):
        for name in (".codex", ".claude", ".gemini"):
            (self.home / name).mkdir()
        secrets = self.home / ".codex" / "secrets"
        secrets.mkdir()
        os.chmod(str(secrets), 0o700)
        drive = self.home / "Library" / "CloudStorage" / "Drive-demo"
        drive.mkdir(parents=True)
        (drive / "a.txt").write_text("x", encoding="utf-8")

    def test_everything_present_is_all_have(self):
        self.ready_home()
        results = self.collect()
        self.assertEqual({entry["state"] for entry in results}, {doctor.HAVE})
        text = doctor.render(results)
        self.assertIn("可以從 README〈安裝主線〉的第一份文件開始", text)
        self.assertIn("沒有 0、版本太舊 0", text)

    def test_missing_tools_name_the_next_document(self):
        results = by_name(self.collect(present=("git",)))
        self.assertEqual(results["GitHub CLI（gh）"]["state"], doctor.MISSING)
        self.assertEqual(results["GitHub CLI（gh）"]["doc"], "03-連接-GitHub")
        self.assertEqual(results["GitHub 登入"]["state"], doctor.MISSING)
        self.assertEqual(results["Node.js"]["doc"], "02-Codex-MCP-Essentials")
        self.assertEqual(results["chezmoi"]["doc"], "16-Codex-全域-Skills-跨裝置同步")
        text = doctor.render(list(results.values()))
        self.assertIn("[沒有] Node.js", text)
        self.assertIn("→ 下一步看 02-Codex-MCP-Essentials", text)
        self.assertIn("三個 Agent 的命令列都還沒裝", text)

    def test_old_node_and_old_python_are_too_old(self):
        results = by_name(self.collect(runner=fake_runner({"node": "v18.19.0"}), version_info=(3, 8, 10)))
        self.assertEqual(results["Node.js"]["state"], doctor.OLD)
        self.assertIn("需要 20 以上", results["Node.js"]["detail"])
        self.assertEqual(results["Python"]["state"], doctor.OLD)
        self.assertIn("需要 3.9 以上", results["Python"]["detail"])
        self.assertEqual(results["Python"]["doc"], "34-Python-Tools-全域工具包安裝")

    def test_minimum_version_itself_passes(self):
        results = by_name(self.collect(runner=fake_runner({"node": "v20.0.0"}), version_info=(3, 9, 6)))
        self.assertEqual(results["Node.js"]["state"], doctor.HAVE)
        self.assertEqual(results["Python"]["state"], doctor.HAVE)

    def test_gh_not_logged_in(self):
        results = by_name(self.collect(runner=fake_runner(gh_login=1)))
        self.assertEqual(results["GitHub CLI（gh）"]["state"], doctor.HAVE)
        self.assertEqual(results["GitHub 登入"]["state"], doctor.MISSING)
        self.assertIn("gh auth login", results["GitHub 登入"]["detail"])

    def test_gh_check_that_times_out_is_a_note_not_a_missing(self):
        def runner(argv, timeout=15):
            if argv[1:3] == ["auth", "status"]:
                return None, "timeout"
            return 0, "1.0.0"
        results = by_name(self.collect(runner=runner))
        self.assertEqual(results["GitHub 登入"]["state"], doctor.NOTE)

    def test_only_read_only_commands_are_run(self):
        calls = []
        self.collect(runner=fake_runner(calls=calls))
        for argv in calls:
            self.assertIn(argv[1:], (["--version"], ["auth", "status"]), argv)
        self.assertEqual(sum(1 for argv in calls if argv[1:] == ["auth", "status"]), 1)

    def test_homebrew_is_checked_only_on_macos(self):
        self.assertIn("Homebrew", by_name(self.collect(system="Darwin")))
        self.assertNotIn("Homebrew", by_name(self.collect(system="Linux")))

    def test_windows_and_unknown_shell_are_notes(self):
        results = by_name(self.collect(system="Windows", env={"SHELL": "/usr/bin/fish"}))
        self.assertEqual(results["作業系統"]["state"], doctor.NOTE)
        self.assertIn("WSL", results["作業系統"]["detail"])
        self.assertEqual(results["shell"]["state"], doctor.NOTE)

    def test_wsl_is_recognised(self):
        results = doctor.collect(which=fake_which(()), runner=fake_runner(), home=self.home, system="Linux",
                                 release="5.15.0-microsoft-standard-WSL2", env={"SHELL": "/bin/bash"},
                                 version_info=(3, 12, 0))
        self.assertEqual(by_name(results)["作業系統"]["detail"], "WSL")

    def test_drive_missing_given_and_unreadable(self):
        results = by_name(self.collect())
        self.assertEqual(results["雲端硬碟資料夾"]["state"], doctor.MISSING)
        self.assertEqual(results["雲端硬碟資料夾"]["doc"], "04-建立第二大腦-Obsidian")
        given = self.home / "MyDrive"
        given.mkdir()
        results = by_name(self.collect(drive=str(given)))
        self.assertEqual(results["雲端硬碟資料夾"]["state"], doctor.HAVE)
        self.assertEqual(results["雲端硬碟資料夾"]["detail"], "指定的資料夾可以使用")
        results = by_name(self.collect(drive=str(self.home / "nope")))
        self.assertEqual(results["雲端硬碟資料夾"]["state"], doctor.NOTE)
        results = by_name(self.collect(system="Linux"))
        self.assertIn("--drive", results["雲端硬碟資料夾"]["detail"])

    @unittest.skipIf(os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0), "POSIX permissions, not root")
    def test_drive_with_read_only_top_folder(self):
        top = self.home / "Library" / "CloudStorage" / "Drive-demo"
        inner = top / "My Drive"
        inner.mkdir(parents=True)
        os.chmod(str(top), 0o555)
        try:
            results = by_name(self.collect())
            self.assertEqual(results["雲端硬碟資料夾"]["state"], doctor.HAVE)
            os.chmod(str(inner), 0o555)
            results = by_name(self.collect())
            self.assertEqual(results["雲端硬碟資料夾"]["state"], doctor.NOTE)
            self.assertIn("不能寫入", results["雲端硬碟資料夾"]["detail"])
        finally:
            os.chmod(str(inner), 0o755)
            os.chmod(str(top), 0o755)

    @unittest.skipIf(os.name == "nt", "POSIX permissions")
    def test_secrets_folder_open_to_others_is_a_note(self):
        self.ready_home()
        os.chmod(str(self.home / ".codex" / "secrets"), 0o755)
        results = by_name(self.collect())
        self.assertEqual(results["金鑰資料夾權限"]["state"], doctor.NOTE)
        self.assertIn("700", results["金鑰資料夾權限"]["detail"])
        self.assertEqual(results["金鑰資料夾權限"]["doc"], "README〈共同安全規則〉")

    def test_agent_home_missing_points_to_the_sync_item(self):
        results = by_name(self.collect())
        self.assertEqual(results["Codex 設定資料夾"]["state"], doctor.MISSING)
        self.assertEqual(results["Codex 設定資料夾"]["doc"], "16-Codex-全域-Skills-跨裝置同步")

    def test_drive_line_names_vendors_and_counts_only(self):
        self.ready_home()
        cloud = self.home / "Library" / "CloudStorage"
        for name in ("GoogleDrive-someone@example.com", "GoogleDrive-other@example.org",   # secret-scan: allow (made-up test value)
                     "OneDrive-ExampleCorpInc", "Dropbox", "Weird-Vendor-acct9"):
            (cloud / name).mkdir()
        results = self.collect()
        entry = by_name(results)["雲端硬碟資料夾"]
        self.assertEqual(entry["state"], doctor.HAVE)
        self.assertIn("Google Drive 2 個", entry["detail"])
        self.assertIn("OneDrive 1 個", entry["detail"])
        self.assertIn("Dropbox 1 個", entry["detail"])
        self.assertIn("其他 2 個", entry["detail"])
        import json
        for text in (doctor.render(results), json.dumps(results, ensure_ascii=False)):
            for leak in ("someone", "example.com", "other@", "ExampleCorpInc", "acct9", "Drive-demo", "CloudStorage"):
                self.assertNotIn(leak, text)

    def test_no_output_carries_an_account_user_or_host_name(self):
        import json
        import socket
        user = "fakeuser" + "zq"                                    # secret-scan: allow (made-up test value)
        home = Path(self.tmp.name) / "Users" / user
        (home / "Library" / "CloudStorage" / ("GoogleDrive-" + user + "@example.com")).mkdir(parents=True)
        for name in (".codex", ".claude", ".gemini"):
            (home / name).mkdir()
        given = home / "Drive of fakeuserzq"
        cases = []
        for system, drive, present in (("Darwin", None, ALL_TOOLS), ("Darwin", str(given), ()), ("Linux", None, ("git",)),
                                       ("Darwin", str(home / "nope"), ALL_TOOLS), ("Windows", None, ())):
            cases.append(doctor.collect(which=fake_which(present), runner=fake_runner(gh_login=1), home=home,
                                        system=system, release="", env={"SHELL": "/" + "Users/" + user + "/bin/zsh"},
                                        version_info=(3, 12, 1), drive=drive))
        given.mkdir()
        cases.append(doctor.collect(which=fake_which(ALL_TOOLS), runner=fake_runner(), home=home, system="Darwin",
                                    release="", env={"SHELL": "/bin/zsh"}, version_info=(3, 12, 1), drive=str(given)))
        host = socket.gethostname()
        for results in cases:
            for text in (doctor.render(results), json.dumps(results, ensure_ascii=False)):
                self.assertNotIn("@", text)
                self.assertNotIn(user, text)
                self.assertNotIn(str(home), text)
                self.assertNotIn("/Users/", text)
                if len(host) > 3:
                    self.assertNotIn(host, text)

    def test_runner_error_text_is_not_echoed(self):
        def runner(argv, timeout=15):
            if argv[1:3] == ["auth", "status"]:
                return None, "[Errno 13] Permission denied: '/" + "Users/fakeuserzq/bin/gh'"
            return 0, "1.0.0"
        results = by_name(self.collect(runner=runner))
        self.assertEqual(results["GitHub 登入"]["state"], doctor.NOTE)
        self.assertNotIn("fakeuserzq", results["GitHub 登入"]["detail"])

    def test_report_does_not_show_the_home_path(self):
        self.ready_home()
        text = doctor.render(self.collect())
        self.assertNotIn(str(self.home), text)
        self.assertNotIn(str(self.home.resolve()), text)

    def test_nothing_is_created_in_the_home_folder(self):
        before = sorted(str(p) for p in self.home.rglob("*"))
        self.collect()
        self.assertEqual(before, sorted(str(p) for p in self.home.rglob("*")))

    def test_script_runs_and_always_exits_zero(self):
        result = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("環境健檢（唯讀", result.stdout)
        self.assertIn("小計：", result.stdout)
        as_json = subprocess.run([sys.executable, str(SCRIPT), "--json"], capture_output=True, text=True)
        self.assertEqual(as_json.returncode, 0)
        self.assertTrue(as_json.stdout.lstrip().startswith("["))

    def test_parse_version(self):
        self.assertEqual(doctor.parse_version("git version 2.50.1 (Apple Git-155)"), (2, 50, 1))
        self.assertEqual(doctor.parse_version("v22.3.0"), (22, 3, 0))
        self.assertIsNone(doctor.parse_version("no digits"))


if __name__ == "__main__":
    unittest.main()
