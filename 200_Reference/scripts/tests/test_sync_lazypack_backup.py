"""Tests for the backup-before-overwrite part of the generated LazyPack install blocks.

Run: python3 -m unittest discover -s 200_Reference/scripts/tests

Each case renders a real install block from a throwaway skill, points {{SYNC_ROOT}} at a
temp folder, and runs the block with the system shells, the way a person pasting it would.
"""
from __future__ import annotations

import importlib.util
import os
import re
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

try:
    import fcntl
    import pty
    import struct
    import termios
except ImportError:  # no pseudo-terminals on this platform
    pty = None

SCRIPTS = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("sync_lazypack_embeds", SCRIPTS / "sync-lazypack-embeds.py")
gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gen)

SKILL = "demo-skill"
PNG = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A, 0x00, 0xFF, 0xFE, 0x80, 0x81])
BATCH = b"@echo off\r\nrem \xe4\xb8\xad\xe6\x96\x87\r\ngoto :eof\r\n"
SHELLS = [name for name in ("/bin/bash", "/bin/zsh") if Path(name).exists()] or ["bash"]

# Every block hands its script to `bash`, found on PATH. On a Mac with Homebrew that is a
# bash 5, which hid a line macOS's own bash 3.2 cannot parse (2027-01-01). The cases below
# therefore run with PATH cut down to the system folders, so that `bash` is /bin/bash, and
# the ...WithBashOnPath classes repeat them with whatever bash the full PATH finds.
SYSTEM_PATH = "/usr/bin:/bin"
FULL_PATH = os.environ.get("PATH", SYSTEM_PATH)
BASH_ON_PATH = shutil.which("bash")
OTHER_BASH = bool(BASH_ON_PATH) and os.path.realpath(BASH_ON_PATH) != os.path.realpath("/bin/bash")


def use_path(case: unittest.TestCase, value: str) -> None:
    """Set PATH for this test and everything it starts; put the old value back afterwards."""
    saved = os.environ.get("PATH")
    os.environ["PATH"] = value
    case.addCleanup(lambda: os.environ.__setitem__("PATH", saved) if saved is not None else os.environ.pop("PATH", None))


def make_source(root: Path, with_old_reference: bool = True) -> Path:
    skill = root / "skills" / SKILL
    (skill / "references").mkdir(parents=True)
    (skill / "scripts").mkdir()
    (skill / "assets").mkdir()
    # `!`, `!!`, a backquote and `$HOME` are what an interactive shell would expand if the text
    # reached it as commands instead of here-document text.
    (skill / "SKILL.md").write_text("---\nname: demo-skill\n---\n\n# 示範技能 v2\n\n注意！這行有 ! 與 !! 還有 `$HOME`\n", encoding="utf-8")
    (skill / "references" / "style guide.md").write_text("新版風格說明\n$HOME 與 `反引號` 原樣保留\n", encoding="utf-8")
    tool = skill / "scripts" / "tool.py"
    tool.write_text("#!/usr/bin/env python3\n# comment\nprint('v2')\n", encoding="utf-8")
    tool.chmod(0o755)
    (skill / "scripts" / "run.bat").write_bytes(BATCH)
    (skill / "assets" / "logo.png").write_bytes(PNG)
    return skill


@unittest.skipUnless(Path("/bin/bash").exists(), "needs /bin/bash")
class InstallBlock(unittest.TestCase):
    inner_path = SYSTEM_PATH

    def setUp(self):
        use_path(self, self.inner_path)
        self.tmp = Path(tempfile.mkdtemp(prefix="lazypack-backup-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.source_root = self.tmp / "master"
        self.source = make_source(self.source_root)
        self.saved = gen.SYNC_SKILLS
        gen.SYNC_SKILLS = self.source_root / "skills"
        self.addCleanup(setattr, gen, "SYNC_SKILLS", self.saved)

    def install(self, shell: str, name: str):
        """Render the block and run it against a fresh install root named `name`."""
        root = self.tmp / name / "同步 根目錄"  # a space and non-ASCII, like a cloud drive path
        root.mkdir(parents=True, exist_ok=True)
        return root, self.run_block(shell, name, str(root))

    def run_block(self, shell: str, name: str, root_text: str, env: dict | None = None):
        """Fill {{SYNC_ROOT}} with `root_text` exactly as a person would type it, and run the block.
        The time limit turns a block that waits for ever (reading a FIFO) into a failed test."""
        block = gen.wrap_install_script("set -e\n\n" + gen.render_skill(SKILL)).replace("{{SYNC_ROOT}}", root_text) + "\n"
        script = self.tmp / f"{name}.sh"
        script.write_text(block, encoding="utf-8")
        return subprocess.run([shell, str(script)], capture_output=True, text=True, encoding="utf-8",
                              env=env, cwd=str(self.tmp), timeout=120)

    def all_files(self, folder: Path) -> dict:
        return {p.relative_to(folder).as_posix(): (os.readlink(p) if p.is_symlink() else p.read_bytes())
                for p in sorted(folder.rglob("*")) if p.is_symlink() or p.is_file()}

    # --- symbolic links inside the installed skill ---------------------------

    def test_file_link_leading_outside_stops_the_install_and_touches_nothing(self):
        for shell in SHELLS:
            with self.subTest(shell=shell):
                name = "link-file-" + Path(shell).name
                root, _ = self.install(shell, name)
                target = root / "skills" / SKILL
                precious = self.tmp / name / "precious.md"
                precious.write_text("只放在別處的內容\n", encoding="utf-8")
                (target / "SKILL.md").unlink()
                (target / "SKILL.md").symlink_to(precious)
                (target / "references" / "style guide.md").write_text("我改過\n", encoding="utf-8")
                before = self.all_files(target)
                root, done = self.install(shell, name)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn(f"{SKILL}：下列要安裝的位置是符號連結", done.stderr)
                self.assertIn(f"  SKILL.md -> {precious}\n", done.stderr)
                self.assertNotIn("installed for", done.stdout)
                self.assertEqual(precious.read_text(encoding="utf-8"), "只放在別處的內容\n")
                self.assertEqual(self.all_files(target), before)
                self.assertFalse((root / "backups").exists())

    def test_folder_link_leading_outside_stops_the_install(self):
        shell = SHELLS[0]
        root, _ = self.install(shell, "link-dir")
        target = root / "skills" / SKILL
        outside = self.tmp / "link-dir" / "my-refs"
        outside.mkdir()
        (outside / "style guide.md").write_text("別處的筆記\n", encoding="utf-8")
        shutil.rmtree(target / "references")
        (target / "references").symlink_to(outside)
        root, done = self.install(shell, "link-dir")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(f"  references -> {outside}\n", done.stderr)
        self.assertEqual((outside / "style guide.md").read_text(encoding="utf-8"), "別處的筆記\n")
        self.assertEqual(sorted(p.name for p in outside.iterdir()), ["style guide.md"])
        self.assertEqual((target / "SKILL.md").read_bytes(), (self.source / "SKILL.md").read_bytes())  # untouched: same as first install

    def test_link_that_dangles_loops_or_lands_in_an_unbacked_folder_stops_the_install(self):
        shell = SHELLS[0]
        for kind in ("dangling", "loop", "venv", "relative-outside"):
            with self.subTest(kind=kind):
                name = "link-" + kind
                root, _ = self.install(shell, name)
                target = root / "skills" / SKILL
                (target / "SKILL.md").write_text("舊版\n", encoding="utf-8")
                tool = target / "scripts" / "tool.py"
                tool.unlink()
                if kind == "dangling":
                    tool.symlink_to(self.tmp / name / "nowhere" / "tool.py")
                elif kind == "loop":
                    tool.symlink_to("tool.py")
                elif kind == "venv":
                    (target / ".venv").mkdir()
                    (target / ".venv" / "tool.py").write_text("old\n", encoding="utf-8")
                    tool.symlink_to("../.venv/tool.py")
                else:
                    (root / "skills" / "other.py").write_text("old\n", encoding="utf-8")
                    tool.symlink_to("../../other.py")
                root, done = self.install(shell, name)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn("  scripts/tool.py -> ", done.stderr)
                self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "舊版\n")
                self.assertTrue(tool.is_symlink())

    def test_link_staying_inside_the_skill_is_installed_and_its_content_is_in_the_backup(self):
        for shell in SHELLS:
            with self.subTest(shell=shell):
                name = "link-inside-" + Path(shell).name
                root, _ = self.install(shell, name)
                target = root / "skills" / SKILL
                (target / "kept").mkdir()
                (target / "kept" / "real skill.md").write_text("連結指向的舊內容\n", encoding="utf-8")
                (target / "SKILL.md").unlink()
                (target / "SKILL.md").symlink_to("kept/real skill.md")
                (target / "kept" / "refs").mkdir()
                (target / "kept" / "refs" / "style guide.md").write_text("舊風格\n", encoding="utf-8")
                shutil.rmtree(target / "references")
                (target / "references").symlink_to(target / "kept" / "refs")   # absolute, still inside
                root, done = self.install(shell, name)
                self.assertEqual(done.returncode, 0, done.stderr)
                backup = next((root / "backups").iterdir())
                self.assertEqual((backup / "kept" / "real skill.md").read_text(encoding="utf-8"), "連結指向的舊內容\n")
                self.assertFalse((backup / "kept" / "real skill.md").is_symlink())
                self.assertEqual((backup / "kept" / "refs" / "style guide.md").read_text(encoding="utf-8"), "舊風格\n")
                self.assertEqual(os.readlink(backup / "SKILL.md"), "kept/real skill.md")
                self.assertTrue((target / "SKILL.md").is_symlink())
                self.assertEqual((target / "kept" / "real skill.md").read_bytes(), (self.source / "SKILL.md").read_bytes())
                self.assertIn("  kept/real skill.md\n", done.stdout)

    def test_link_on_a_path_this_version_does_not_write_is_left_alone(self):
        shell = SHELLS[0]
        root, _ = self.install(shell, "link-own")
        target = root / "skills" / SKILL
        outside = self.tmp / "link-own" / "big media"
        outside.mkdir()
        (outside / "clip.txt").write_text("mine\n", encoding="utf-8")
        (target / "my media").symlink_to(outside)
        (target / "SKILL.md").write_text("舊版\n", encoding="utf-8")
        root, done = self.install(shell, "link-own")
        self.assertEqual(done.returncode, 0, done.stderr)
        backup = next((root / "backups").iterdir())
        self.assertEqual(os.readlink(backup / "my media"), str(outside))
        self.assertEqual((outside / "clip.txt").read_text(encoding="utf-8"), "mine\n")
        self.assert_new_version(root)

    # --- install roots the shell would rewrite -------------------------------

    def test_root_with_characters_the_shell_rewrites_is_refused_before_anything_is_written(self):
        shell = SHELLS[0]
        for number, piece in enumerate(("pa$x th", "pa`echo hi`th", 'pa"th', "pa\\th", "pa$(echo hi)th")):
            with self.subTest(piece=piece):
                base = self.tmp / f"odd-{number}"
                base.mkdir()
                done = self.run_block(shell, f"odd-{number}", str(base / piece / "sync"))
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn(f"{SKILL}：安裝根目錄含有錢字號", done.stderr)
                self.assertEqual(list(base.iterdir()), [])            # neither the path asked for nor a rewritten one
                self.assertNotIn("installed for", done.stdout)
        base = self.tmp / "odd-tilde"
        base.mkdir()
        done = subprocess.run([shell, "-c", 'cd "$1" && sh "$2"', "sh", str(base), str(self.write_block("tilde", "~/sync"))],
                              capture_output=True, text=True, encoding="utf-8", timeout=120)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(list(base.iterdir()), [])

    def test_root_left_unfilled_or_not_a_full_path_is_refused_before_anything_is_written(self):
        # Second re-check, 2026-12-30: these used to install under the current folder and print "installed".
        block = gen.wrap_install_script("set -e\n\n" + gen.render_skill(SKILL)) + "\n"
        pieces = {"unfilled": None, "blank-first": " " + str(self.tmp / "blank" / "sync"), "relative": "sync/here",
                  "dash": "-dash/sync", "dot": "./sync", "empty": "", "braces-inside": str(self.tmp / "{{OTHER}}" / "sync"),
                  "home-word": "$HOMEsync"}
        for shell in SHELLS:
            for label, text in pieces.items():
                with self.subTest(shell=shell, label=label):
                    base = self.tmp / f"cwd-{Path(shell).name}-{label}"
                    base.mkdir()
                    script = self.tmp / f"cwd-{Path(shell).name}-{label}.sh"
                    script.write_text(block if text is None else block.replace("{{SYNC_ROOT}}", text), encoding="utf-8")
                    done = subprocess.run([shell, str(script)], capture_output=True, text=True, encoding="utf-8",
                                          cwd=str(base), timeout=120)
                    self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                    self.assertIn(f"{SKILL}：安裝根目錄", done.stderr)
                    self.assertEqual(list(base.iterdir()), [])            # nothing under the current folder
                    self.assertNotIn("installed for", done.stdout)
        self.assertFalse((self.tmp / "blank").exists())
        self.assertFalse((self.tmp / "{{OTHER}}").exists())
        unfilled = subprocess.run([SHELLS[0], "-c", block], capture_output=True, text=True, encoding="utf-8",
                                  cwd=str(self.tmp / f"cwd-{Path(SHELLS[0]).name}-unfilled"), timeout=120)
        self.assertIn("安裝根目錄還沒填，或不是從 / 開頭的完整路徑", unfilled.stderr)
        # The guard holds no placeholder mark of its own: filling the root in must not change it.
        guard = "\n".join(gen.root_guard(SKILL))
        self.assertEqual(guard.count("{{"), 1)
        self.assertEqual(guard.count("}}"), 1)

    def test_backup_keeps_a_file_whose_name_has_a_line_break(self):
        for shell in SHELLS:
            with self.subTest(shell=shell):
                name = "newline-" + Path(shell).name
                root, _ = self.install(shell, name)
                target = root / "skills" / SKILL
                odd = target / "references" / "first line\nsecond line.md"
                try:
                    odd.write_text("名字裡有換行的筆記\n", encoding="utf-8")
                except OSError:
                    self.skipTest("this file system refuses a line break in a file name")
                (target / "SKILL.md").write_text("舊版\n", encoding="utf-8")
                root, done = self.install(shell, name)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertNotIn("略過不是一般檔案的項目", done.stderr)
                backup = next((root / "backups").iterdir())
                self.assertEqual((backup / "references" / "first line\nsecond line.md").read_text(encoding="utf-8"),
                                 "名字裡有換行的筆記\n")
                self.assertEqual(odd.read_text(encoding="utf-8"), "名字裡有換行的筆記\n")
                self.assert_new_version(root)

    def write_block(self, name: str, root_text: str) -> Path:
        script = self.tmp / f"{name}.sh"
        script.write_text(gen.wrap_install_script("set -e\n\n" + gen.render_skill(SKILL)).replace("{{SYNC_ROOT}}", root_text) + "\n",
                          encoding="utf-8")
        return script

    def test_root_written_with_home_variable_still_installs_there(self):
        home = self.tmp / "home dir"
        home.mkdir()
        env = dict(os.environ, HOME=str(home))
        for number, text in enumerate(("$HOME/sync one", "${HOME}/sync two")):
            done = self.run_block(SHELLS[0], f"home-{number}", text, env=env)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assert_new_version(home / text.split("/", 1)[1])
        done = self.run_block(SHELLS[0], "home-bad", "$HOME/a$b/sync", env=env)
        self.assertEqual(done.returncode, 1)
        self.assertEqual(sorted(p.name for p in home.iterdir()), ["sync one", "sync two"])

    # --- what the backup copies ---------------------------------------------

    def test_backup_copies_content_only_and_skips_special_files(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("no FIFOs on this platform")
        self.assertNotIn("cp -p", "\n".join(gen.backup_preamble(SKILL)))    # keeping attributes fails on some cloud folders
        for shell in SHELLS:
            with self.subTest(shell=shell):
                name = "fifo-" + Path(shell).name
                root, _ = self.install(shell, name)
                target = root / "skills" / SKILL
                (target / "SKILL.md").write_text("舊版\n", encoding="utf-8")
                os.mkfifo(target / "references" / "pipe")
                root, done = self.install(shell, name)                    # would wait for ever if the FIFO were read
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIn(f"{SKILL}：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：references/pipe", done.stderr)
                backup = next((root / "backups").iterdir())
                self.assertFalse((backup / "references" / "pipe").exists())
                self.assertEqual((backup / "SKILL.md").read_text(encoding="utf-8"), "舊版\n")
                self.assertTrue((backup / "scripts" / "tool.py").stat().st_mode & 0o100)
                root, done = self.install(shell, name)                    # the compare with the last backup must not wait either
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assert_new_version(root)

    def test_backups_path_taken_by_a_file_says_that_no_backup_was_made(self):
        shell = SHELLS[0]
        root, _ = self.install(shell, "backups-file")
        target = root / "skills" / SKILL
        (target / "SKILL.md").write_text("舊版\n", encoding="utf-8")
        (root / "backups").write_text("a file, not a folder\n", encoding="utf-8")
        root, done = self.install(shell, "backups-file")
        self.assertEqual(done.returncode, 1)
        self.assertIn("建不起來", done.stderr)
        self.assertNotIn("不完整的備份留在", done.stderr)
        self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "舊版\n")
        self.assertEqual((root / "backups").read_text(encoding="utf-8"), "a file, not a folder\n")

    def assert_new_version(self, root: Path):
        target = root / "skills" / SKILL
        self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"),
                         (self.source / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual((target / "references" / "style guide.md").read_text(encoding="utf-8"),
                         (self.source / "references" / "style guide.md").read_text(encoding="utf-8"))
        self.assertEqual((target / "assets" / "logo.png").read_bytes(), PNG)
        self.assertEqual((target / "scripts" / "run.bat").read_bytes(), BATCH)
        self.assertTrue((target / "scripts" / "tool.py").stat().st_mode & 0o100)

    def test_first_install_makes_no_backup_and_prints_nothing_extra(self):
        for shell in SHELLS:
            with self.subTest(shell=shell):
                root, done = self.install(shell, "first-" + Path(shell).name)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.strip(), f"{SKILL} installed for Codex, Claude, and AntiGravity")
                self.assertEqual(done.stderr, "")
                self.assertFalse((root / "backups").exists())
                self.assert_new_version(root)

    def test_rerun_backs_up_edits_and_lists_changed_and_leftover_files(self):
        for shell in SHELLS:
            with self.subTest(shell=shell):
                name = "rerun-" + Path(shell).name
                root, done = self.install(shell, name)
                self.assertEqual(done.returncode, 0, done.stderr)
                target = root / "skills" / SKILL
                # The person edits a shipped file, a CRLF batch file and a binary, adds a file
                # of their own, and Python leaves a cache folder behind.
                (target / "references" / "style guide.md").write_text("我自己調過的風格\n", encoding="utf-8")
                (target / "scripts" / "run.bat").write_bytes(b"@echo mine\r\n")
                (target / "assets" / "logo.png").write_bytes(b"\x00mine\xff")
                (target / "references" / "我的 筆記.md").write_text("只有我有\n", encoding="utf-8")
                (target / "scripts" / "__pycache__").mkdir()
                (target / "scripts" / "__pycache__" / "tool.cpython-39.pyc").write_bytes(b"\x00")

                root, done = self.install(shell, name)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stderr, "")
                backups = sorted((root / "backups").iterdir())
                self.assertEqual(len(backups), 1, backups)
                backup = backups[0]
                self.assertRegex(backup.name, rf"^{SKILL}\.bak\.\d{{8}}-\d{{6}}$")
                self.assertEqual((backup / "references" / "style guide.md").read_text(encoding="utf-8"),
                                 "我自己調過的風格\n")
                self.assertEqual((backup / "references" / "我的 筆記.md").read_text(encoding="utf-8"), "只有我有\n")
                self.assertEqual((backup / "assets" / "logo.png").read_bytes(), b"\x00mine\xff")
                self.assertEqual((backup / "scripts" / "run.bat").read_bytes(), b"@echo mine\r\n")
                self.assertTrue((backup / "SKILL.md").is_file())

                out = done.stdout
                self.assertIn(str(backup), out)
                changed = out.split("和舊版內容不同", 1)[1].split("舊版有、新版沒有", 1)[0]
                leftover = out.split("舊版有、新版沒有", 1)[1]
                for rel in ("references/style guide.md", "scripts/run.bat", "assets/logo.png"):
                    self.assertIn(f"  {rel}\n", changed)
                self.assertNotIn("SKILL.md", changed)  # untouched files are not listed
                self.assertNotIn("我的 筆記.md", changed)
                self.assertIn("  references/我的 筆記.md\n", leftover)
                self.assertNotIn("__pycache__", out)
                # Listed only: the person's own file is still in the skill folder.
                self.assertEqual((target / "references" / "我的 筆記.md").read_text(encoding="utf-8"), "只有我有\n")
                self.assert_new_version(root)

    def test_rerun_without_edits_reuses_the_backup_instead_of_copying_again(self):
        shell = SHELLS[0]
        root, _ = self.install(shell, "same")
        root, second = self.install(shell, "same")
        root, third = self.install(shell, "same")
        for done in (second, third):
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("沒有內容不同或多出來的檔", done.stdout)
            self.assertNotIn("下列檔案", done.stdout)
        backups = sorted(p.name for p in (root / "backups").iterdir())
        self.assertEqual(len(backups), 1, backups)  # the third run found its content already backed up
        self.assertNotIn("沿用", second.stdout)
        self.assertIn(f"沿用 {root / 'backups' / backups[0]}", third.stdout)
        self.assertTrue((root / "backups" / backups[0] / "SKILL.md").is_file())
        self.assertFalse((root / "backups" / backups[0] / SKILL).exists())  # no nested copy

    def test_two_runs_with_different_content_keep_two_backups_even_in_the_same_second(self):
        shell = SHELLS[0]
        root, _ = self.install(shell, "twice")
        note = root / "skills" / SKILL / "references" / "mine.md"
        note.write_text("第一次\n", encoding="utf-8")
        root, second = self.install(shell, "twice")
        note.write_text("第二次\n", encoding="utf-8")
        root, third = self.install(shell, "twice")  # may land in the same second as the second run
        self.assertEqual((second.returncode, third.returncode), (0, 0), second.stderr + third.stderr)
        backups = sorted((root / "backups").iterdir())
        self.assertEqual(len(backups), 2, backups)
        self.assertEqual(sorted((b / "references" / "mine.md").read_text(encoding="utf-8") for b in backups),
                         ["第一次\n", "第二次\n"])

    def test_backup_leaves_out_rebuildable_folders_but_keeps_local_examples(self):
        shell = SHELLS[0]
        root, _ = self.install(shell, "skips")
        target = root / "skills" / SKILL
        for folder in (".venv/lib", "node_modules/pkg", ".git/objects", "scripts/__pycache__", ".pytest_cache", "local-examples"):
            (target / folder).mkdir(parents=True)
            (target / folder / "big.bin").write_bytes(b"\x00" * 64)
        (target / ".gitignore").write_text("*.pyc\n", encoding="utf-8")
        (target / "link-to-skill").symlink_to("SKILL.md")
        root, done = self.install(shell, "skips")
        self.assertEqual(done.returncode, 0, done.stderr)
        backup = next((root / "backups").iterdir())
        for folder in (".venv", "node_modules", ".git", "scripts/__pycache__", ".pytest_cache"):
            self.assertFalse((backup / folder).exists(), folder)
        self.assertEqual((backup / "local-examples" / "big.bin").read_bytes(), b"\x00" * 64)
        self.assertEqual((backup / ".gitignore").read_text(encoding="utf-8"), "*.pyc\n")
        self.assertTrue((backup / "link-to-skill").is_symlink())
        leftover = done.stdout.split("舊版有、新版沒有", 1)[1]
        self.assertIn("  .gitignore\n", leftover)
        self.assertNotIn("local-examples", done.stdout)  # the person's own media is not "dropped by the new version"
        self.assertNotIn("big.bin", done.stdout)
        # A third run sees the same content (the skipped folders do not count) and copies nothing.
        root, again = self.install(shell, "skips")
        self.assertIn("沿用", again.stdout)
        self.assertEqual(len(list((root / "backups").iterdir())), 1)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root can read every file")
    def test_failed_backup_installs_nothing_and_keeps_the_partial_copy(self):
        for shell in SHELLS:
            with self.subTest(shell=shell):
                name = "unreadable-" + Path(shell).name
                root, _ = self.install(shell, name)
                target = root / "skills" / SKILL
                (target / "SKILL.md").write_text("我改過的舊版\n", encoding="utf-8")
                locked = target / "references" / "locked.md"
                locked.write_text("讀不到\n", encoding="utf-8")
                locked.chmod(0)
                self.addCleanup(locked.chmod, 0o600)
                root, done = self.install(shell, name)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn(f"{SKILL}：備份失敗，沒有安裝，原本的技能沒動", done.stderr)
                self.assertNotIn("installed for", done.stdout)
                self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "我改過的舊版\n")
                backups = sorted(p.name for p in (root / "backups").iterdir())
                self.assertEqual(len(backups), 1, backups)
                self.assertTrue(backups[0].endswith(".incomplete"), backups)
                self.assertIn(str(root / "backups" / backups[0]), done.stderr)
                # What could be read is in the partial copy.
                self.assertEqual((root / "backups" / backups[0] / "SKILL.md").read_text(encoding="utf-8"), "我改過的舊版\n")
                # Once the file is readable again the next run backs up and installs; the partial copy stays.
                locked.chmod(0o600)
                root, done = self.install(shell, name)
                self.assertEqual(done.returncode, 0, done.stderr)
                backups = sorted(p.name for p in (root / "backups").iterdir())
                self.assertEqual(len(backups), 2, backups)
                self.assertEqual(sum(name.endswith(".incomplete") for name in backups), 1)
                self.assert_new_version(root)

    def test_wrapper_word_is_changed_when_a_shipped_file_contains_it(self):
        (self.source / "references" / "notes.md").write_text(
            f"上一行\n{gen.INSTALL_WRAPPER}\n{gen.INSTALL_WRAPPER}_2\n下一行\n", encoding="utf-8")
        script = gen.wrap_install_script("set -e\n\n" + gen.render_skill(SKILL))
        self.assertEqual(script.split("\n", 1)[0], f"bash <<'{gen.INSTALL_WRAPPER}_3'")
        self.assertEqual(gen.wrap_install_script(script), script)  # wrapping twice changes nothing
        for shell in SHELLS:
            with self.subTest(shell=shell):
                root, done = self.install(shell, "word-" + Path(shell).name)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual((root / "skills" / SKILL / "references" / "notes.md").read_bytes(),
                                 (self.source / "references" / "notes.md").read_bytes())

    def test_file_dropped_from_new_version_is_listed_not_deleted(self):
        shell = SHELLS[0]
        root, _ = self.install(shell, "dropped")
        (self.source / "references" / "style guide.md").unlink()
        (self.source / "SKILL.md").write_text("---\nname: demo-skill\n---\n\n# 示範技能 v3\n", encoding="utf-8")
        root, done = self.install(shell, "dropped")
        self.assertEqual(done.returncode, 0, done.stderr)
        changed = done.stdout.split("和舊版內容不同", 1)[1].split("舊版有、新版沒有", 1)[0]
        leftover = done.stdout.split("舊版有、新版沒有", 1)[1]
        self.assertIn("  SKILL.md\n", changed)
        self.assertIn("  references/style guide.md\n", leftover)
        self.assertTrue((root / "skills" / SKILL / "references" / "style guide.md").is_file())


    # --- macOS's own bash ---------------------------------------------------

    def test_bash_the_block_runs_in_is_the_one_this_class_names(self):
        done = subprocess.run(["/bin/sh", "-c", "bash <<'E'\necho \"$BASH_VERSION\"\nE"], capture_output=True, text=True)
        system = subprocess.run(["/bin/bash", "-c", 'echo "$BASH_VERSION"'], capture_output=True, text=True)
        if self.inner_path == SYSTEM_PATH:
            self.assertEqual(done.stdout, system.stdout)
        else:
            self.assertNotEqual(done.stdout.strip(), "")

    def test_rerun_with_nothing_changed_succeeds_and_reuses_nothing_wrongly(self):
        for shell in SHELLS:
            with self.subTest(shell=shell):
                name = "same-" + Path(shell).name
                root, done = self.install(shell, name)
                self.assertEqual(done.returncode, 0, done.stderr)
                root, done = self.install(shell, name)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertEqual(done.stderr, "")
                self.assertNotIn("符號連結", done.stdout + done.stderr)
                self.assertIn(f"{SKILL}：和舊版相比沒有內容不同或多出來的檔", done.stdout)
                self.assertIn(f"{SKILL} installed for", done.stdout)
                self.assertEqual(len(list((root / "backups").iterdir())), 1)
                self.assert_new_version(root)

    def test_skill_shared_by_two_documents_installs_from_both_one_after_the_other(self):
        # 2027-01-01: after one Item had installed a shared skill, every other Item carrying it
        # failed as a whole under /bin/bash, so its own skill was never installed.
        other = self.source_root / "skills" / "second-skill"
        other.mkdir()
        (other / "SKILL.md").write_text("---\nname: second-skill\n---\n\n# 第二個\n", encoding="utf-8")
        docs = {}
        for label, skills in (("first", [SKILL]), ("second", [SKILL, "second-skill"])):
            doc = self.tmp / f"{label}.md"
            doc.write_text("<!-- BEGIN EMBEDDED_SKILLS -->\n<!-- END EMBEDDED_SKILLS -->\n", encoding="utf-8")
            docs[label] = fenced_script(gen.build_embedded_section(doc, skills))
        for shell in SHELLS:
            with self.subTest(shell=shell):
                root = self.tmp / ("shared-" + Path(shell).name) / "同步 根目錄"
                root.mkdir(parents=True)
                for label in ("first", "second", "second"):
                    script = self.tmp / f"shared-{Path(shell).name}-{label}.sh"
                    script.write_text(docs[label].replace("{{SYNC_ROOT}}", str(root)) + "\n", encoding="utf-8")
                    done = subprocess.run([shell, str(script)], capture_output=True, text=True, encoding="utf-8",
                                          cwd=str(self.tmp), timeout=120)
                    self.assertEqual(done.returncode, 0, label + done.stdout + done.stderr)
                    self.assertEqual(done.stderr, "", label)
                self.assertTrue((root / "skills" / "second-skill" / "SKILL.md").is_file())
                self.assert_new_version(root)

    def test_block_passes_the_system_bash_syntax_check(self):
        block = gen.wrap_install_script("set -e\n\n" + gen.render_skill(SKILL))
        for text in (block, gen.unwrap_install_script(block)):
            done = subprocess.run(["/bin/bash", "-n"], input=text + "\n", capture_output=True, text=True, encoding="utf-8")
            self.assertEqual((done.returncode, done.stderr), (0, ""))

    def test_case_patterns_inside_command_substitutions_open_with_a_parenthesis(self):
        # bash 3.2 reads the `)` of a bare pattern as the end of `$( )`. It only finds out when
        # the substitution runs, so `bash -n` passes; this looks at the generator's own lines.
        lines = gen.link_guard(SKILL) + gen.backup_report(SKILL)
        for number, line in enumerate(lines):
            for found in re.finditer(r"\bcase\b.*?\bin\b(.*)", line):
                rest = found.group(1).strip()
                starts = [rest] if rest else [lines[number + 1].strip()]
                starts += [part.strip() for part in re.split(r";;", rest)[1:]]
                for start in starts:
                    if start and not start.startswith("esac"):
                        self.assertTrue(start.startswith("("), f"樣式沒有用左括號開頭：{line}")
        text = "\n".join(gen.backup_preamble(SKILL) + gen.backup_report(SKILL))
        # bash 3.2 without a UTF-8 locale takes the first byte of a following non-ASCII
        # character into the variable name, so `$name，` expands to nothing plus stray bytes.
        self.assertEqual(re.findall(r"\$[A-Za-z_][A-Za-z_0-9]*(?=[^\x00-\x7f])", text), [])
        for word in ("declare -A", "mapfile", "readarray", "&>>", "|&", "[[ -v", "${!", ",,}", "^^}", "coproc", "wait -n"):
            self.assertNotIn(word, text)


@unittest.skipUnless(OTHER_BASH, "the bash on PATH is /bin/bash itself")
class InstallBlockWithBashOnPath(InstallBlock):
    """The same cases with the `bash` the full PATH finds (for example Homebrew's)."""
    inner_path = FULL_PATH


class DocumentRebuild(unittest.TestCase):
    """The generator must reach a fixed point: a second run changes nothing."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="lazypack-backup-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        make_source(self.tmp)
        self.saved = gen.SYNC_SKILLS
        gen.SYNC_SKILLS = self.tmp / "skills"
        self.addCleanup(setattr, gen, "SYNC_SKILLS", self.saved)

    def test_embedded_section_is_stable_and_explains_the_backup(self):
        doc = self.tmp / "item.md"
        doc.write_text("# 手寫\n\n<!-- BEGIN EMBEDDED_SKILLS -->\n舊\n<!-- END EMBEDDED_SKILLS -->\n\n結尾\n", encoding="utf-8")
        first = gen.build_embedded_section(doc, [SKILL])
        doc.write_text(first, encoding="utf-8")
        self.assertEqual(gen.build_embedded_section(doc, [SKILL]), first)
        self.assertIn("{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>", first)
        self.assertTrue(first.startswith("# 手寫\n") and first.endswith("\n結尾\n"))

    def test_fence_is_longer_than_any_backquote_line_in_an_embedded_file(self):
        # Item 26, 2027-01-01: a shipped Markdown file with a four-backquote sample closed the
        # fence early in a rendered page, so the copied script stopped in the middle of a file.
        (self.tmp / "skills" / SKILL / "references" / "sample.md").write_text("範例\n\n````markdown\n```bash\nls\n```\n````\n", encoding="utf-8")
        doc = self.tmp / "item.md"
        doc.write_text("<!-- BEGIN EMBEDDED_SKILLS -->\n<!-- END EMBEDDED_SKILLS -->\n", encoding="utf-8")
        first = gen.build_embedded_section(doc, [SKILL])
        self.assertIn(f"\n`````bash\nbash <<'{gen.INSTALL_WRAPPER}'\n", first)
        self.assertIn(f"\n{gen.INSTALL_WRAPPER}\n`````\n", first)
        self.assertEqual(len(re.findall(r"(?m)^`{5,}", first)), 2)
        doc.write_text(first, encoding="utf-8")
        self.assertEqual(gen.build_embedded_section(doc, [SKILL]), first)

    def test_single_block_upgrades_an_old_format_block_and_is_then_stable(self):
        old = (f"前文\n\n```bash\n# ---- {SKILL} ----\nmkdir -p \"{{{{SYNC_ROOT}}}}/skills/{SKILL}\"\n"
               f"test -f \"{{{{SYNC_ROOT}}}}/skills/{SKILL}/SKILL.md\" && echo \"{SKILL} installed for Codex, Claude, and AntiGravity\"\n```\n\n後文\n")
        doc = self.tmp / "single.md"
        doc.write_text(old, encoding="utf-8")
        first = gen.build_one_skill_block(doc, SKILL)
        doc.write_text(first, encoding="utf-8")
        self.assertEqual(gen.build_one_skill_block(doc, SKILL), first)
        self.assertEqual(first.count("lazypack_backup=\"\""), 1)
        self.assertTrue(first.startswith("前文\n") and first.endswith("\n後文\n"))
        self.assertIn(f"```bash\nbash <<'{gen.INSTALL_WRAPPER}'\n# ---- {SKILL} ----\n", first)
        self.assertIn(f"\n{gen.INSTALL_WRAPPER}\n```\n\n後文\n", first)

    def test_verifier_requires_the_backup_guard(self):
        doc = self.tmp / "item.md"
        doc.write_text("<!-- BEGIN EMBEDDED_SKILLS -->\n<!-- END EMBEDDED_SKILLS -->\n", encoding="utf-8")
        doc.write_text(gen.build_embedded_section(doc, [SKILL]), encoding="utf-8")
        verify = [sys.executable, str(SCRIPTS / "verify-lazypack-embeds.py"), "--skill", SKILL,
                  "--item", str(doc), "--skills-root", str(self.tmp / "skills")]
        good = subprocess.run(verify, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        self.assertIn("IDENTICAL=5  DIFFERS=0  MISSING=0  BACKUP_GUARD=ok", good.stdout)
        text = doc.read_text(encoding="utf-8")
        copy_line = next(line for line in text.split("\n") if line.lstrip().startswith('cat "$lazypack_skill_dir/'))
        doc.write_text(text.replace(copy_line + "\n", ""), encoding="utf-8")
        bad = subprocess.run(verify, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(bad.returncode, 1, bad.stdout)
        self.assertIn("BACKUP_GUARD=missing", bad.stdout)
        self.assertIn("備份前段", bad.stdout)
        self.assertNotIn("外層 bash 包裝", bad.stdout)

    def test_verifier_requires_the_bash_wrapper(self):
        doc = self.tmp / "item.md"
        doc.write_text("<!-- BEGIN EMBEDDED_SKILLS -->\n<!-- END EMBEDDED_SKILLS -->\n", encoding="utf-8")
        text = gen.build_embedded_section(doc, [SKILL])
        verify = [sys.executable, str(SCRIPTS / "verify-lazypack-embeds.py"), "--skill", SKILL,
                  "--item", str(doc), "--skills-root", str(self.tmp / "skills")]
        # The format before the wrapper: the fence opens straight with `set -e`.
        doc.write_text(text.replace(f"bash <<'{gen.INSTALL_WRAPPER}'\n", "", 1).replace(f"\n{gen.INSTALL_WRAPPER}\n````", "\n````", 1),
                       encoding="utf-8")
        self.assertIn("````bash\nset -e\n", doc.read_text(encoding="utf-8"))
        bad = subprocess.run(verify, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(bad.returncode, 1, bad.stdout)
        self.assertIn("外層 bash 包裝", bad.stdout)
        self.assertIn("DIFFERS=0  MISSING=0  BACKUP_GUARD=missing", bad.stdout)

    def test_single_block_wraps_the_hand_written_fence_around_it(self):
        """Item 09's shape: a hand-written fence with its own heredoc before the skill block."""
        old = ("前文\n\n````bash\nset -e\n\n# ---- 手寫的前段 ----\n"
               "cat > \"{{SYNC_ROOT}}/hand.md\" <<'HAND'\n```bash\n# 內層範例\n```\nHAND\n\n"
               f"# ---- {SKILL} ----\nmkdir -p \"{{{{SYNC_ROOT}}}}/skills/{SKILL}\"\n"
               f"test -f \"{{{{SYNC_ROOT}}}}/skills/{SKILL}/SKILL.md\" && echo \"{SKILL} installed for Codex, Claude, and AntiGravity\"\n\n"
               "echo \"embedded skills installed\"\n````\n\n後文\n\n```bash\n# 另一段不相干的範例\n```\n")
        doc = self.tmp / "nine.md"
        doc.write_text(old, encoding="utf-8")
        first = gen.build_one_skill_block(doc, SKILL)
        doc.write_text(first, encoding="utf-8")
        self.assertEqual(gen.build_one_skill_block(doc, SKILL), first)
        self.assertIn(f"````bash\nbash <<'{gen.INSTALL_WRAPPER}'\nset -e\n\n# ---- 手寫的前段 ----\n", first)
        self.assertIn(f"echo \"embedded skills installed\"\n{gen.INSTALL_WRAPPER}\n````\n\n後文\n", first)
        self.assertTrue(first.endswith("```bash\n# 另一段不相干的範例\n```\n"))  # other fences are left alone
        verify = [sys.executable, str(SCRIPTS / "verify-lazypack-embeds.py"), "--skill", SKILL,
                  "--item", str(doc), "--skills-root", str(self.tmp / "skills")]
        good = subprocess.run(verify, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        self.assertIn("IDENTICAL=5  DIFFERS=0  MISSING=0  BACKUP_GUARD=ok", good.stdout)

    def test_block_outside_a_backtick_fence_is_an_error_not_a_silent_skip(self):
        block = (f"# ---- {SKILL} ----\nmkdir -p \"{{{{SYNC_ROOT}}}}/skills/{SKILL}\"\n"
                 f"test -f \"{{{{SYNC_ROOT}}}}/skills/{SKILL}/SKILL.md\" && echo \"{SKILL} installed for Codex, Claude, and AntiGravity\"\n")
        for label, old in (("tilde fence", f"前文\n\n~~~bash\n{block}~~~\n"),
                           ("no fence", f"前文\n\n{block}\n後文\n"),
                           ("fence never closed", f"前文\n\n```bash\n{block}"),
                           ("four backticks inside a here-document close a three-backtick fence early",
                            f"```bash\ncat > x <<'HAND'\n````\nHAND\n{block}```\n")):
            with self.subTest(label=label):
                doc = self.tmp / "bad.md"
                doc.write_text(old, encoding="utf-8")
                with self.assertRaises(ValueError) as caught:
                    gen.build_one_skill_block(doc, SKILL)
                self.assertIn("not inside a closed backtick code fence", str(caught.exception))

    def test_verifier_warns_about_commands_that_would_eat_the_script(self):
        old = ("````bash\nset -e\n\nread -r answer\nssh host true\nssh -n host true\nffmpeg -i a.mp4 b.mp4\n"
               "ffmpeg -nostdin -i a.mp4 b.mp4\nread -r fine </dev/tty\n"
               "cat > \"{{SYNC_ROOT}}/hand.md\" <<'HAND'\nread this file first\nssh is mentioned here\nHAND\n\n"
               f"# ---- {SKILL} ----\nmkdir -p \"{{{{SYNC_ROOT}}}}/skills/{SKILL}\"\n"
               f"test -f \"{{{{SYNC_ROOT}}}}/skills/{SKILL}/SKILL.md\" && echo \"{SKILL} installed for Codex, Claude, and AntiGravity\"\n````\n")
        doc = self.tmp / "stdin.md"
        doc.write_text(old, encoding="utf-8")
        doc.write_text(gen.build_one_skill_block(doc, SKILL), encoding="utf-8")
        verify = [sys.executable, str(SCRIPTS / "verify-lazypack-embeds.py"), "--skill", SKILL,
                  "--item", str(doc), "--skills-root", str(self.tmp / "skills")]
        done = subprocess.run(verify, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)     # a reminder, not a failure
        warned = [line for line in done.stdout.split("\n") if line.startswith("  WARN")]
        self.assertEqual([line.split(" 行的 ")[1].split(" ")[0] for line in warned], ["read", "ssh", "ffmpeg"], done.stdout)
        self.assertIn("第 5 行的 read", warned[0])

    def test_shipped_list_survives_a_quote_in_a_file_name(self):
        self.assertIn(gen.shipped_list_line(SKILL, ["a.md", "it's here.md"]), gen.backup_preamble(SKILL, ["a.md", "it's here.md"]))
        script = self.tmp / "quote.sh"
        script.write_text("set -e\nlazypack_backup=x\n" + gen.shipped_list_line(SKILL, ["a.md", "it's here.md"]) + "\nprintf '%s\\n' \"$lazypack_shipped\"\n", encoding="utf-8")
        for shell in SHELLS:
            done = subprocess.run([shell, str(script)], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(done.stdout, "a.md\nit's here.md\n", done.stderr)


def fenced_script(document: str) -> str:
    """The body of the first four-backquote bash fence: what a person copies out of an Item."""
    return document.split("````bash\n", 1)[1].split("\n````", 1)[0]


def foreground_group(fd: int):
    """The terminal's foreground process group, or None when there is none to signal. A
    terminal whose shell has gone reports 0, and signalling group 0 would hit this test run."""
    try:
        group = os.tcgetpgrp(fd)
    except OSError:
        return None
    return group if group > 1 and group != os.getpgrp() else None


def paste_into_terminal(shell: list[str], text: str, home: Path, bracketed: bool = False, timeout: float = 40.0):
    """Start an interactive shell on a pseudo-terminal, send `text` the way a terminal's paste
    does (carriage returns for line ends; inside paste brackets when `bracketed`), then type one
    more command. Returns (everything the terminal showed, whether that last command ran)."""
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(home), "TERM": "xterm-256color",
           "LANG": "en_US.UTF-8", "LC_ALL": "en_US.UTF-8", "PS1": "P> "}
    pid, fd = pty.fork()
    if pid == 0:
        try:
            os.execvpe(shell[0], shell, env)
        finally:
            os._exit(127)
    try:  # a wide window, so the line editor does not re-wrap long lines into the log
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 1000, 0, 0))
    except OSError:
        pass
    os.set_blocking(fd, False)
    shown = bytearray()
    state = {"exited": False}

    def gone() -> bool:
        if not state["exited"]:
            try:
                state["exited"] = os.waitpid(pid, os.WNOHANG)[0] == pid
            except OSError:
                state["exited"] = True
        return state["exited"]

    def read_for(seconds: float, until: bytes = b"") -> None:
        end = time.time() + seconds
        while time.time() < end and not (until and until in shown):
            ready, _, _ = select.select([fd], [], [], 0.05)
            if not ready:
                if gone() or (not until and shown):
                    return
                continue
            try:
                chunk = os.read(fd, 65536)
            except BlockingIOError:
                continue
            except OSError:
                return
            if not chunk:
                return
            shown.extend(chunk)

    def send(data: bytes) -> None:
        """Write without ever blocking: a shell that ended no longer reads its terminal."""
        end = time.time() + timeout
        while data and time.time() < end and not gone():
            _, ready, _ = select.select([], [fd], [], 0.05)
            if ready:
                try:
                    data = data[os.write(fd, data[:256]):]
                except BlockingIOError:
                    pass
                except OSError:
                    return
            read_for(0.02)

    try:
        read_for(3.0)  # the first prompt
        data = text.rstrip("\n").replace("\n", "\r").encode("utf-8")
        send(b"\x1b[200~" + data + b"\x1b[201~\r" if bracketed else data + b"\r")
        # $((40+2)) keeps the typed command's own echo from looking like its output.
        send(b"echo PASTE_$((40+2))_SHELL_ALIVE\r")
        read_for(timeout, until=b"PASTE_42_SHELL_ALIVE")
    finally:
        for group in {foreground_group(fd), pid}:  # the shell and whatever it still runs in front
            if group is not None and not (group == pid and gone()):
                try:
                    os.killpg(group, signal.SIGKILL)
                except OSError:
                    pass
        # Close our end before waiting: a process that exits with unread terminal output is
        # held until that output is read or the terminal goes away (seen on macOS).
        os.close(fd)
        if not gone():
            os.waitpid(pid, 0)
    # Carriage returns dropped, so "\n<text>" matches a line a program printed; the pasted
    # script is echoed too, but always behind a prompt, never at the start of a line.
    return shown.decode("utf-8", "replace").replace("\r", ""), b"PASTE_42_SHELL_ALIVE" in shown


TERMINALS = [(label, argv, bracketed) for label, argv, bracketed in (
    ("zsh typed", ["/bin/zsh", "-f", "-i"], False),      # -f: no startup files, so interactivecomments is off
    ("zsh bracketed paste", ["/bin/zsh", "-f", "-i"], True),
    ("bash typed", ["/bin/bash", "--norc", "--noprofile", "-i"], False),
) if Path(argv[0]).exists()]


@unittest.skipUnless(pty is not None and TERMINALS, "needs a pseudo-terminal and /bin/zsh or /bin/bash")
class PastedIntoATerminal(unittest.TestCase):
    """The block is copied out of the Item and pasted at an interactive prompt, not run as a file."""

    inner_path = SYSTEM_PATH

    def setUp(self):
        use_path(self, self.inner_path)
        self.tmp = Path(tempfile.mkdtemp(prefix="lazypack-paste-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.source = make_source(self.tmp / "master")
        self.saved = gen.SYNC_SKILLS
        gen.SYNC_SKILLS = self.tmp / "master" / "skills"
        self.addCleanup(setattr, gen, "SYNC_SKILLS", self.saved)
        (self.tmp / "home").mkdir()

    def document(self) -> str:
        doc = self.tmp / "item.md"
        doc.write_text("<!-- BEGIN EMBEDDED_SKILLS -->\n<!-- END EMBEDDED_SKILLS -->\n", encoding="utf-8")
        return gen.build_embedded_section(doc, [SKILL])

    def assert_installed_byte_for_byte(self, root: Path):
        for path in gen.source_files(self.source):
            rel = path.relative_to(self.source)
            self.assertEqual((root / "skills" / SKILL / rel).read_bytes(), path.read_bytes(), str(rel))

    def test_pasted_block_installs_every_file_and_leaves_the_shell_running(self):
        for label, argv, bracketed in TERMINALS:
            with self.subTest(terminal=label):
                root = self.tmp / label.replace(" ", "-") / "同步 根目錄"
                root.mkdir(parents=True)
                shown, alive = paste_into_terminal(argv, fenced_script(self.document()).replace("{{SYNC_ROOT}}", str(root)),
                                                   self.tmp / "home", bracketed)
                self.assertTrue(alive, "the shell ended during the paste:\n" + shown[-1500:])
                self.assertNotIn("command not found", shown)
                self.assertNotIn("event not found", shown)
                self.assertIn(f"\n{SKILL} installed for Codex, Claude, and AntiGravity\n", shown)
                self.assert_installed_byte_for_byte(root)

    def test_pasted_single_block_fence_installs_and_leaves_the_shell_running(self):
        hand = ("````bash\nset -e\n\n# ---- 手寫的前段 ----\nmkdir -p \"{{SYNC_ROOT}}/knowledge\"\n"
                "cat > \"{{SYNC_ROOT}}/knowledge/hand.md\" <<'HAND'\n# 手寫內容！\nHAND\n\n"
                f"# ---- {SKILL} ----\n"
                f"test -f \"{{{{SYNC_ROOT}}}}/skills/{SKILL}/SKILL.md\" && echo \"{SKILL} installed\"\n````\n")
        doc = self.tmp / "nine.md"
        doc.write_text(hand, encoding="utf-8")
        text = gen.build_one_skill_block(doc, SKILL)
        for label, argv, bracketed in TERMINALS:
            with self.subTest(terminal=label):
                root = self.tmp / ("nine-" + label.replace(" ", "-"))
                root.mkdir()
                shown, alive = paste_into_terminal(argv, fenced_script(text).replace("{{SYNC_ROOT}}", str(root)),
                                                   self.tmp / "home", bracketed)
                self.assertTrue(alive, "the shell ended during the paste:\n" + shown[-1500:])
                self.assertNotIn("command not found", shown)
                self.assertEqual((root / "knowledge" / "hand.md").read_text(encoding="utf-8"), "# 手寫內容！\n")
                self.assert_installed_byte_for_byte(root)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root can read every file")
    def test_failed_backup_does_not_close_the_terminal(self):
        script = fenced_script(self.document())
        for label, argv, bracketed in TERMINALS:
            with self.subTest(terminal=label):
                root = self.tmp / ("locked-" + label.replace(" ", "-"))
                target = root / "skills" / SKILL
                target.mkdir(parents=True)
                (target / "SKILL.md").write_text("我改過的舊版\n", encoding="utf-8")
                locked = target / "locked.md"
                locked.write_text("讀不到\n", encoding="utf-8")
                locked.chmod(0)
                self.addCleanup(locked.chmod, 0o600)
                shown, alive = paste_into_terminal(argv, script.replace("{{SYNC_ROOT}}", str(root)), self.tmp / "home", bracketed)
                self.assertTrue(alive, "the shell ended during the paste:\n" + shown[-1500:])
                self.assertIn(f"\n{SKILL}：備份失敗，沒有安裝，原本的技能沒動", shown)
                self.assertNotIn(f"\n{SKILL} installed for", shown)
                self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "我改過的舊版\n")
                self.assertEqual([p.name.endswith(".incomplete") for p in (root / "backups").iterdir()], [True])



@unittest.skipUnless(pty is not None and TERMINALS and OTHER_BASH, "needs a pseudo-terminal and a second bash on PATH")
class PastedIntoATerminalWithBashOnPath(PastedIntoATerminal):
    inner_path = FULL_PATH


if __name__ == "__main__":
    unittest.main()
