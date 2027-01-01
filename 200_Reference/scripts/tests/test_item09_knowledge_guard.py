#!/usr/bin/env python3
"""Item 09's install block writes knowledge files before the skill block's own root guard.

That opening part is written by hand in the document (the generators only swap the bodies),
so these tests run the document's real block under the system bash and look at what lands
on disk: nothing while either root is unfilled, and a kept copy before anything is overwritten.
"""
from __future__ import annotations

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

PACK = Path(__file__).resolve().parents[2] / "lazy-pack"
DOC = next(PACK.glob("09-*.md"))
OPEN = re.compile(r"^bash <<'(LAZYPACK_INSTALL_EOF(?:_\d+)?)'$")
WRITE = re.compile(r'^cat > "\{\{ASSISTANT_ROOT\}\}/knowledge/([^"]+)" <<')


def install_block() -> str:
    lines, mark, out = DOC.read_text(encoding="utf-8").split("\n"), None, []
    for line in lines:
        if mark is None:
            found = OPEN.match(line)
            if found and not out:
                mark, out = found.group(1), [line]
        else:
            out.append(line)
            if line == mark:
                break
    return "\n".join(out) + "\n"


class KnowledgePartOfItem09(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name).resolve()
        self.cwd = self.tmp / "cwd"
        self.cwd.mkdir()
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.block = install_block()

    def tearDown(self):
        self._tmp.cleanup()

    def run_block(self, text: str):
        script = self.tmp / "block.sh"
        script.write_text(text, encoding="utf-8")
        env = {"PATH": "/usr/bin:/bin", "HOME": str(self.home), "LANG": "en_US.UTF-8", "TMPDIR": str(self.tmp)}
        return subprocess.run(["/bin/bash", str(script)], cwd=str(self.cwd), env=env, capture_output=True,
                              text=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=300)

    def filled(self, assistant: str, sync: str) -> str:
        return (self.block.replace("{{ASSISTANT_ROOT}}", assistant).replace("{{SYNC_ROOT}}", sync)
                .replace("{{CODEX_HOME}}", str(self.home / ".codex")))

    def test_the_guard_comes_before_the_first_write_and_every_write_keeps_the_old_file(self):
        lines = self.block.split("\n")
        first_write = next(i for i, line in enumerate(lines) if WRITE.match(line) or line.startswith("mkdir -p "))
        checks = [i for i, line in enumerate(lines) if line.startswith("lazypack_check_root ")]
        self.assertEqual(len(checks), 2)
        self.assertLess(max(checks), first_write)
        writes = [(i, WRITE.match(line).group(1)) for i, line in enumerate(lines) if WRITE.match(line)]
        self.assertGreaterEqual(len(writes), 10)
        for i, name in writes:
            self.assertEqual(lines[i - 1], f'lazypack_keep_knowledge "{name}"', name)

    def test_nothing_is_written_while_a_root_is_unfilled(self):
        root = str(self.tmp / "我的 根")
        cases = {
            "both left as placeholders": self.block,
            "assistant root empty": self.filled("", root),
            "assistant root relative": self.filled("assistant", root),
            "assistant root with a leading blank": self.filled(" " + root, root),
            "assistant root with a dollar sign": self.filled(root + "/a$b", root),
            "assistant root starting with a tilde": self.filled("~/assistant", root),
            "sync root left as a placeholder": self.block.replace("{{ASSISTANT_ROOT}}", root),
            "sync root empty": self.filled(root, ""),
        }
        for label, text in cases.items():
            with self.subTest(label):
                done = self.run_block(text)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn("沒有寫入任何檔", done.stderr)
                self.assertEqual(len(done.stderr.strip().splitlines()), 1, done.stderr)
                self.assertEqual(sorted(p.name for p in self.cwd.iterdir()), [])
                self.assertFalse((self.tmp / "我的 根").exists())
                self.assertEqual(sorted(p.name for p in self.home.iterdir()), [])

    def test_a_second_run_keeps_what_it_overwrites(self):
        # Only the hand-written knowledge part: the skill block after it is generated and has its own tests.
        head, mark = self.block.split("\n# ---- arry-assistant ----\n", 1)[0], self.block.rstrip("\n").rsplit("\n", 1)[1]
        self.block = head + "\n" + mark + "\n"
        root = self.tmp / "我的 根"
        text = self.filled(str(root), str(root))
        first = self.run_block(text)
        self.assertEqual(first.returncode, 0, first.stdout[-2000:] + first.stderr[-2000:])
        names = sorted(p.name for p in (root / "knowledge").iterdir())
        self.assertGreaterEqual(len(names), 10)
        self.assertFalse(list((root / "backups").glob("knowledge.bak.*")) if (root / "backups").exists() else [])
        self.assertNotIn("knowledge 裡原有的策略檔", first.stdout)
        mine = root / "knowledge" / "coding-standards.md"
        shipped = mine.read_text(encoding="utf-8")
        mine.write_text("我自己改過的版本\n", encoding="utf-8")
        second = self.run_block(text)
        self.assertEqual(second.returncode, 0, second.stdout[-2000:] + second.stderr[-2000:])
        kept = list((root / "backups").glob("knowledge.bak.*"))
        self.assertEqual(len(kept), 1)
        self.assertEqual((kept[0] / "coding-standards.md").read_text(encoding="utf-8"), "我自己改過的版本\n")
        self.assertEqual(sorted(p.name for p in kept[0].iterdir()), names)
        self.assertEqual(mine.read_text(encoding="utf-8"), shipped)
        self.assertIn(str(kept[0]), second.stdout)
        self.assertEqual(sorted(p.name for p in self.cwd.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
