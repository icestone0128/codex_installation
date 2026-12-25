"""sync-health.sh reports files that look like they hold a key by name and line, never the key itself.

Run: python3 -B -m unittest discover -s 200_Reference/scripts/tests   (from the repo root)
The fake keys are assembled at run time, so this file never holds anything that looks like a key.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "sync-health.sh"
RUN = "x1Y2" * 10
AUTH_KEY, OLD_KEY = "A" + "Q." + RUN, "AI" + "za" + RUN[:35]
TOML_OK, TOML_BAD = "config.toml has no obvious literal token", "config.toml appears to contain a literal token"
REPO_OK, REPO_BAD = "repo tracked files have no obvious", "repo tracked files may contain secret-like values"


class SecretLines(unittest.TestCase):
    def check(self, files: dict[str, str], toml: str) -> str:
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder).resolve()   # every path the script looks at sits in here
            repo = home / "設定 repo"
            repo.mkdir()
            (home / ".codex").mkdir()
            (home / ".codex" / "config.toml").write_text(toml, encoding="utf-8")
            for name, text in files.items():
                (repo / name).write_text(text, encoding="utf-8")
            env = {"PATH": os.environ["PATH"], "HOME": str(home), "TMPDIR": str(home), "SYNC_ROOT": str(home), "SETUP_REPO": str(repo),
                   "OBSIDIAN_LAZYPACK": str(home), "GIT_CONFIG_GLOBAL": os.devnull, "LANG": "en_US.UTF-8"}
            for command in (["git", "init", "-q", "."], ["git", "add", "."]):
                subprocess.run(command, cwd=repo, env=env, check=True, stdin=subprocess.DEVNULL)
            done = subprocess.run(["/bin/bash", str(SCRIPT)], env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                  encoding="utf-8")
        return done.stdout + done.stderr

    def test_only_file_and_line_are_printed(self):
        out = self.check({"note.md": f"a\nkey: {AUTH_KEY}\n", "a b.js": f"const k = '{OLD_KEY}', j = '{AUTH_KEY}';\n",
                          "call.json": '{"cmd": "cat' + "\\n" + AUTH_KEY + '"}\n'}, f'key = "{AUTH_KEY}"\n')
        self.assertIn(REPO_BAD, out)
        self.assertIn(TOML_BAD, out)
        lines = out.splitlines()
        for where in ("note.md:2", "a b.js:1", "call.json:1"):
            self.assertEqual(lines.count(where), 1, out)
        self.assertNotIn(RUN[:12], out)

    def test_names_and_words_that_only_start_like_a_key_pass(self):
        text = (f"F{AUTH_KEY} Zm9v_{AUTH_KEY}.sig AQ.md\n" + "AQ." + "UNSAFE_componentWillReceiveProps(e)\n" + "AQ." + "-" * 40
                + "\na=AQ." + "__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED\n")
        out = self.check({"faq.md": text}, "# AQ." + "UNSAFE_componentWillReceiveProps\n")
        self.assertIn(REPO_OK, out)
        self.assertIn(TOML_OK, out)


if __name__ == "__main__":
    unittest.main()
