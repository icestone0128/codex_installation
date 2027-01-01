"""Tests that every LazyPack item with generated content is registered with the generator.

Run: python3 -m unittest discover -s 200_Reference/scripts/tests

An item that carries EMBEDDED_SKILLS or EMBEDDED_SCRIPT markers but is missing from the
generator's tables is never refreshed, and `--dry-run` says nothing about it. These cases
read the real lazy-pack folder and the real tables, so a new item fails here until it is
registered.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
LAZYPACK = SCRIPTS.parent / "lazy-pack"
_spec = importlib.util.spec_from_file_location("sync_lazypack_embeds_registry", SCRIPTS / "sync-lazypack-embeds.py")
gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gen)

SCRIPT_MARKER = re.compile(r"^<!-- BEGIN EMBEDDED_SCRIPT:(\S+) -->$", re.MULTILINE)
SKILLS_MARKER = re.compile(r"^<!-- BEGIN EMBEDDED_SKILLS -->$", re.MULTILINE)


def numbered_items() -> list[Path]:
    return sorted(path for path in LAZYPACK.glob("[0-9][0-9]-*.md"))


class Registry(unittest.TestCase):
    def test_every_embedded_script_marker_is_registered_and_its_source_exists(self):
        seen = 0
        for item in numbered_items():
            names = SCRIPT_MARKER.findall(item.read_text(encoding="utf-8"))
            if not names:
                continue
            seen += 1
            self.assertIn(item.name, gen.SCRIPT_ITEMS, f"{item.name} 有內嵌腳本標記，卻沒登記在 SCRIPT_ITEMS")
            registered = gen.SCRIPT_ITEMS[item.name]
            self.assertEqual(sorted(set(names)), sorted(registered), item.name)
            for relative in registered.values():
                self.assertTrue((SCRIPTS / relative).is_file(), f"{item.name} 的來源不存在：{relative}")
        self.assertGreater(seen, 0)

    def test_every_registered_script_item_has_its_markers(self):
        for filename, scripts in gen.SCRIPT_ITEMS.items():
            text = (LAZYPACK / filename).read_text(encoding="utf-8")
            for name in scripts:
                self.assertIn(f"<!-- BEGIN EMBEDDED_SCRIPT:{name} -->", text, filename)
                self.assertIn(f"<!-- END EMBEDDED_SCRIPT:{name} -->", text, filename)

    def test_every_embedded_skills_marker_is_registered(self):
        for item in numbered_items():
            if SKILLS_MARKER.search(item.read_text(encoding="utf-8")):
                registered = set(gen.SECTIONS) | set(gen.SINGLE_BLOCKS)
                self.assertIn(item.name, registered, f"{item.name} 有內嵌技能標記，卻沒登記在 SECTIONS 或 SINGLE_BLOCKS")

    def test_every_registered_section_file_exists_with_markers(self):
        for filename in gen.SECTIONS:
            path = LAZYPACK / filename
            self.assertTrue(path.is_file(), f"SECTIONS 登記了不存在的檔：{filename}")
            text = path.read_text(encoding="utf-8")
            self.assertIn("<!-- BEGIN EMBEDDED_SKILLS -->", text, filename)
            self.assertIn("<!-- END EMBEDDED_SKILLS -->", text, filename)

    def test_item_numbers_are_not_reused(self):
        numbers = [item.name[:2] for item in numbered_items()]
        self.assertEqual(len(numbers), len(set(numbers)), "兩份文件用了同一個序號")


class ScriptItemsAreRefreshed(unittest.TestCase):
    def test_main_refreshes_a_script_item_from_the_table(self):
        with tempfile.TemporaryDirectory(prefix="lazypack-registry-test-") as tmp:
            repo = Path(tmp)
            pack = repo / "200_Reference" / "lazy-pack"
            source = repo / "200_Reference" / "scripts" / "demo_check.py"
            pack.mkdir(parents=True)
            source.parent.mkdir(parents=True)
            (repo / "skills").mkdir()
            source.write_text("print('new')\n", encoding="utf-8")
            item = pack / "99-demo.md"
            item.write_text(
                "# demo\n\n<!-- BEGIN EMBEDDED_SCRIPT:demo_check.py -->\n\n```python\nprint('old')\n```\n\n"
                "<!-- END EMBEDDED_SCRIPT:demo_check.py -->\n\ntail\n",
                encoding="utf-8",
            )
            saved = (gen.REPO, gen.LAZYPACK, gen.SECTIONS, gen.SINGLE_BLOCKS, gen.SCRIPT_ITEMS,
                     gen.ANTIGRAVITY_LAZYPACK, gen.SYNC_SKILLS)
            gen.REPO, gen.LAZYPACK = repo, pack
            gen.SECTIONS, gen.SINGLE_BLOCKS = {}, {}
            gen.SCRIPT_ITEMS = {"99-demo.md": {"demo_check.py": "demo_check.py"}}
            gen.ANTIGRAVITY_LAZYPACK = repo / "none"
            try:
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    gen.main(["--dry-run", "--skills-root", str(repo / "skills")])
                self.assertIn("WOULD WRITE 99-demo.md: demo_check.py", out.getvalue())
                self.assertIn("print('old')", item.read_text(encoding="utf-8"))
                with contextlib.redirect_stdout(io.StringIO()):
                    gen.main(["--skills-root", str(repo / "skills")])
                text = item.read_text(encoding="utf-8")
                self.assertIn("```python\nprint('new')\n```", text)
                self.assertNotIn("print('old')", text)
                self.assertTrue(text.endswith("\n\ntail\n"))
            finally:
                (gen.REPO, gen.LAZYPACK, gen.SECTIONS, gen.SINGLE_BLOCKS, gen.SCRIPT_ITEMS,
                 gen.ANTIGRAVITY_LAZYPACK, gen.SYNC_SKILLS) = saved


class EnvDoctorItem(unittest.TestCase):
    """Item 72 prints what env_doctor.py prints, so an embedded copy that lags behind the
    script must show up in --dry-run as something to write."""
    ITEM = "72-新手第零步-環境健檢.md"

    def dry_run(self, repo: Path) -> str:
        saved = (gen.REPO, gen.LAZYPACK, gen.SECTIONS, gen.SINGLE_BLOCKS, gen.ANTIGRAVITY_LAZYPACK, gen.SYNC_SKILLS)
        gen.REPO, gen.LAZYPACK = repo, repo / "200_Reference" / "lazy-pack"
        gen.SECTIONS, gen.SINGLE_BLOCKS, gen.ANTIGRAVITY_LAZYPACK = {}, {}, repo / "none"
        saved_items = gen.SCRIPT_ITEMS
        gen.SCRIPT_ITEMS = {self.ITEM: saved_items[self.ITEM]}
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                gen.main(["--dry-run", "--skills-root", str(repo / "skills")])
            return out.getvalue()
        finally:
            (gen.REPO, gen.LAZYPACK, gen.SECTIONS, gen.SINGLE_BLOCKS, gen.ANTIGRAVITY_LAZYPACK, gen.SYNC_SKILLS) = saved
            gen.SCRIPT_ITEMS = saved_items

    def test_dry_run_reports_item_72_when_its_embedded_program_differs_from_the_script(self):
        with tempfile.TemporaryDirectory(prefix="lazypack-registry-test-") as tmp:
            repo = Path(tmp)
            (repo / "200_Reference" / "lazy-pack").mkdir(parents=True)
            (repo / "200_Reference" / "scripts").mkdir()
            (repo / "skills").mkdir()
            item = repo / "200_Reference" / "lazy-pack" / self.ITEM
            script = repo / "200_Reference" / "scripts" / "env_doctor.py"
            item.write_text((LAZYPACK / self.ITEM).read_text(encoding="utf-8"), encoding="utf-8")
            source = (SCRIPTS / "env_doctor.py").read_text(encoding="utf-8")
            script.write_text(source, encoding="utf-8")
            embedded = item.read_text(encoding="utf-8").split("<!-- BEGIN EMBEDDED_SCRIPT:env_doctor.py -->\n\n```python\n", 1)[1]
            embedded = embedded.split("\n```\n\n<!-- END EMBEDDED_SCRIPT:env_doctor.py -->", 1)[0]
            label = f"{self.ITEM}: env_doctor.py"
            # Whatever the repo holds right now, --dry-run must say the same thing a comparison says.
            expected = "IDENTICAL" if embedded == source.rstrip("\n") else "WOULD WRITE"
            self.assertIn(f"{expected} {label}".replace("IDENTICAL ", "IDENTICAL  "), self.dry_run(repo))
            # And a script that moved on is always reported.
            script.write_text(source + "# a later change\n", encoding="utf-8")
            self.assertIn(f"WOULD WRITE {label}", self.dry_run(repo))
            self.assertIn("summary: 0 identical, 1 to change", self.dry_run(repo))


FENCE = re.compile(r"^(\s*)(`{3,}|~{3,})\s*([\w+-]*)\s*$")
EMBEDDED = re.compile(r"<!-- BEGIN EMBEDDED_(SKILLS|SCRIPT:[^ ]+) -->.*?<!-- END EMBEDDED_\1 -->", re.DOTALL)
HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
ENDS_THE_SHELL = re.compile(
    r"(^|[;&|({]\s*|\bthen\s+|\bdo\s+|\belse\s+)"
    r"(set\s+-[a-zA-Z]*e[a-zA-Z]*\b|set\s+-o\s+errexit|exit(\s+\d+)?\s*(;|$|\)|\})|return(\s+\d+)?\s*(;|$))")
HANDED_TO_A_SHELL = re.compile(r"^(bash|sh|zsh)\s+(-\w+\s+)*<<-?\s*'(\w+)'$")


def shell_fences(text: str):
    """(line number, language, body lines) of every fenced block."""
    lines = text.split("\n")
    index = 0
    while index < len(lines):
        found = FENCE.match(lines[index])
        if not found:
            index += 1
            continue
        mark, language = found.group(2), found.group(3)
        close = re.compile(r"^\s*" + re.escape(mark[0]) + "{" + str(len(mark)) + r",}\s*$")
        end = index + 1
        while end < len(lines) and not close.match(lines[end]):
            end += 1
        yield index + 1, language, lines[index + 1:end]
        index = end + 1


class HandWrittenShellFences(unittest.TestCase):
    """A fence a person pastes into an interactive zsh must not be able to end that shell."""

    def hand_written(self):
        for item in sorted(LAZYPACK.glob("*.md")):
            text = EMBEDDED.sub(lambda found: "\n" * found.group(0).count("\n"), item.read_text(encoding="utf-8"))
            for line, language, body in shell_fences(text):
                if language in ("bash", "sh", "zsh", "shell", "console"):
                    yield item.name, line, body

    def test_a_fence_that_can_exit_is_handed_to_its_own_shell(self):
        seen = 0
        for name, line, body in self.hand_written():
            first = next((row.strip() for row in body if row.strip()), "")
            if HANDED_TO_A_SHELL.match(first) or first.startswith("#!"):  # `#!`: a file's content, run as a file
                continue
            closing = None
            for offset, row in enumerate(body):
                if closing is not None:
                    if row.strip() == closing:
                        closing = None
                    continue
                stripped = row.strip()
                if not stripped.startswith("#"):
                    self.assertIsNone(ENDS_THE_SHELL.search(stripped),
                                      f"{name} 第 {line + 1 + offset} 行會結束貼上的終端機，請把這一段包在 bash <<'…' 裡：{stripped}")
                opened = HEREDOC.search(row)
                if opened:
                    closing = opened.group(2)
            seen += 1
        self.assertGreater(seen, 100)

    def test_a_fence_handed_to_a_shell_is_closed_and_parses_in_the_system_bash(self):
        if not Path("/bin/bash").exists():
            self.skipTest("needs /bin/bash")
        checked = 0
        for name, line, body in self.hand_written():
            rows = [row.strip() if index == 0 else row for index, row in enumerate(body)]
            first = next((row.strip() for row in body if row.strip()), "")
            opened = HANDED_TO_A_SHELL.match(first)
            if not opened:
                continue
            self.assertIn(opened.group(3), [row.strip() for row in body[1:]], f"{name} 第 {line} 行的包裝沒有結尾")
            inner = "\n".join(body).split("\n", 1)[1].rsplit(opened.group(3), 1)[0]
            done = subprocess.run(["/bin/bash", "-n"], input=inner, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual((done.returncode, done.stderr), (0, ""), f"{name} 第 {line} 行")
            checked += 1
        self.assertGreaterEqual(checked, 3)


@unittest.skipUnless(Path("/bin/bash").exists(), "needs /bin/bash")
class PublishedInstallBlocks(unittest.TestCase):
    """Every install block in the lazy-pack folder, as it is on disk, through `/bin/bash -n`.
    This catches plain syntax errors only: bash 3.2 parses `$( )` when it runs, so the
    behaviour cases in test_sync_lazypack_backup.py are what guard a re-run."""

    def test_every_install_block_on_disk_passes_the_system_bash_syntax_check(self):
        checked = 0
        for item in numbered_items():
            text = item.read_text(encoding="utf-8")
            for found in re.finditer(r"^bash <<'(LAZYPACK_INSTALL_EOF(?:_\d+)?)'\n(.*?)\n\1$", text, re.DOTALL | re.MULTILINE):
                for script in (found.group(0), found.group(2)):
                    done = subprocess.run(["/bin/bash", "-n"], input=script + "\n", capture_output=True,
                                          text=True, encoding="utf-8")
                    self.assertEqual((done.returncode, done.stderr), (0, ""), item.name)
                checked += 1
        self.assertGreater(checked, 50)


if __name__ == "__main__":
    unittest.main()
