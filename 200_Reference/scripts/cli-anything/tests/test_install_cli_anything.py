"""Tests for install_cli_anything.sh, run against stub git and uv commands.

Nothing is downloaded: git and uv are small fake scripts on PATH that log their
arguments and the UV_CACHE_DIR they see. Run with: python3 -m unittest -v (from
this folder) or python3 test_install_cli_anything.py.
"""

import hashlib
import os
import re
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "install_cli_anything.sh"
REPO = HERE.parents[3]
ITEM12 = REPO / "200_Reference" / "lazy-pack" / "12-外部工具整合工作流.md"
SKILL_FILES = (
    "SKILL.md",
    "references/HARNESS.md",
    "references/commands/cli-anything.md",
    "scripts/skill_generator.py",
)

# A clone looks like the real upstream layout, including its skill installers, so a
# script that runs anything from the checkout leaves a trace in "$STUB_LOG.upstream".
GIT_STUB = r"""#!/bin/sh
echo "git $* | cache=${UV_CACHE_DIR-<unset>} | config=${UV_CONFIG_FILE-<unset>}" >> "$STUB_LOG"
if [ "$1" = "clone" ]; then
  mkdir -p "$3/.git" "$3/codex-skill/scripts" "$3/cli-anything-plugin"
  echo "# upstream harness" > "$3/cli-anything-plugin/HARNESS.md"
  for f in install.sh install.ps1; do
    printf '#!/bin/sh\necho "ran $0" >> "%s.upstream"\n' "$STUB_LOG" > "$3/codex-skill/scripts/$f"
    chmod +x "$3/codex-skill/scripts/$f"
  done
  exit 0
fi
case "$*" in
  *"rev-parse --short HEAD"*) echo abc1234 ;;
  *"rev-parse HEAD"*) echo abc1234abc1234abc1234abc1234abc1234abc1 ;;
esac
exit 0
"""

UV_STUB = r"""#!/bin/sh
echo "uv $* | cache=${UV_CACHE_DIR-<unset>} | config=${UV_CONFIG_FILE-<unset>}" >> "$STUB_LOG"
if [ "$1" = "venv" ]; then
  for last; do :; done
  mkdir -p "$last/bin"
  printf '#!/bin/sh\nexit 0\n' > "$last/bin/python"
  chmod +x "$last/bin/python"
fi
if [ "$1" = "pip" ]; then
  py=""
  prev=""
  for a; do [ "$prev" = "--python" ] && py="$a"; prev="$a"; done
  bindir=$(dirname "$py")
  printf '#!/bin/sh\n[ "$1" = search ] && echo "[]"\nexit 0\n' > "$bindir/cli-hub"
  chmod +x "$bindir/cli-hub"
fi
exit 0
"""


def tree_digest(root: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        h.update(str(p.relative_to(root)).encode())
        if p.is_file():
            h.update(p.read_bytes())
    return h.hexdigest()


def bash_candidates():
    seen = []
    for cand in ("/bin/bash", shutil.which("bash")):
        if cand and Path(cand).exists() and cand not in seen:
            seen.append(cand)
    return seen


class InstallerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cli-anything-install-"))
        self.stubs = self.tmp / "stubs"
        self.stubs.mkdir()
        for name, body in (("git", GIT_STUB), ("uv", UV_STUB)):
            p = self.stubs / name
            p.write_text(body)
            p.chmod(p.stat().st_mode | stat.S_IEXEC)
        self.codex_home = self.tmp / "codex"
        self.skills = self.codex_home / "skills"
        self.skill = self.skills / "cli-anything"
        self.tools = self.codex_home / "python-tools"
        self.log = self.tmp / "stub.log"
        self.log.write_text("")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def make_skill(self, files=SKILL_FILES, adapted=True):
        for rel in files:
            p = self.skill / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            body = f"local copy of {rel}\n"
            if rel == "SKILL.md" and adapted:
                body += "\n## Local Adaptation (test)\n"
            p.write_text(body)

    def run_script(self, bash, extra_env=None):
        env = {
            "PATH": f"{self.stubs}:/usr/bin:/bin",
            "HOME": str(self.tmp / "home"),
            "CODEX_HOME": str(self.codex_home),
            "STUB_LOG": str(self.log),
        }
        env.update(extra_env or {})
        return subprocess.run([bash, str(SCRIPT)], env=env, capture_output=True, text=True, timeout=60)

    def test_leaves_skill_untouched_and_uses_default_uv_cache(self):
        self.make_skill()
        before = tree_digest(self.skill)
        inode = self.skill.stat().st_ino
        for bash in bash_candidates():
            with self.subTest(bash=bash):
                self.log.write_text("")
                r = self.run_script(bash)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(tree_digest(self.skill), before)
                self.assertEqual(self.skill.stat().st_ino, inode, "skill folder was moved and recreated")
                self.assertEqual(sorted(p.name for p in self.skills.iterdir()), ["cli-anything"])
                calls = self.log.read_text().splitlines()
                uv_calls = [c for c in calls if c.startswith("uv ")]
                self.assertEqual(len(uv_calls), 2, calls)
                self.assertTrue(all("| cache=<unset> | config=<unset>" in c for c in calls), calls)
                self.assertFalse(any("CLI-Anything" in c for c in uv_calls), "uv was pointed at the checkout")
                self.assertFalse(any("--cache-dir" in c or ".uv-cache" in c for c in uv_calls), uv_calls)
                self.assertFalse((self.tools / ".uv-cache").exists())
                self.assertFalse(Path(f"{self.log}.upstream").exists(), "ran an upstream installer")
                wrapper = self.tools / "bin" / "cli-hub"
                self.assertTrue(os.access(wrapper, os.X_OK))
                self.assertIn("CLI_HUB_NO_ANALYTICS=1", wrapper.read_text())
                self.assertIn("skill (not changed)=", r.stdout)

    def test_existing_checkout_is_updated_without_running_it(self):
        self.make_skill()
        before = tree_digest(self.skill)
        first = self.run_script(bash_candidates()[0])
        self.assertEqual(first.returncode, 0, first.stderr)
        self.log.write_text("")
        again = self.run_script(bash_candidates()[0])
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertIn("updating reference checkout", again.stdout)
        self.assertNotIn("git clone", self.log.read_text())
        self.assertEqual(tree_digest(self.skill), before)
        self.assertEqual(sorted(p.name for p in self.skills.iterdir()), ["cli-anything"])
        self.assertFalse(Path(f"{self.log}.upstream").exists(), "ran an upstream installer")

    def test_caller_uv_cache_is_passed_through(self):
        self.make_skill()
        chosen = str(self.tmp / "my-cache")
        r = self.run_script(bash_candidates()[0], {"UV_CACHE_DIR": chosen})
        self.assertEqual(r.returncode, 0, r.stderr)
        uv_calls = [c for c in self.log.read_text().splitlines() if c.startswith("uv ")]
        self.assertTrue(uv_calls and all(f"| cache={chosen} |" in c for c in uv_calls), uv_calls)

    def test_missing_skill_stops_before_any_download(self):
        for bash in bash_candidates():
            with self.subTest(bash=bash):
                self.log.write_text("")
                r = self.run_script(bash)
                self.assertEqual(r.returncode, 1)
                self.assertIn("Item 12", r.stderr)
                self.assertEqual(self.log.read_text(), "")
                self.assertFalse(self.tools.exists())

    def test_upstream_original_skill_stops_before_any_download(self):
        self.make_skill(adapted=False)
        r = self.run_script(bash_candidates()[0])
        self.assertEqual(r.returncode, 1)
        self.assertIn("Local Adaptation", r.stderr)
        self.assertIn("Item 12", r.stderr)
        self.assertEqual(self.log.read_text(), "")
        self.assertFalse(self.tools.exists())

    def test_checkout_is_only_touched_through_git(self):
        allowed = (
            'SOURCE_DIR="${SOURCE_DIR:-',
            'git -C "$SOURCE_DIR"',
            'if [[ -d "$SOURCE_DIR/.git" ]]',
            'if [[ -e "$SOURCE_DIR" ]]',
            'backup="${SOURCE_DIR}.backup.',
            'mv "$SOURCE_DIR" "$backup"',
            'git clone "$CLI_ANYTHING_REPO" "$SOURCE_DIR"',
            'log "',
        )
        for line in SCRIPT.read_text().splitlines():
            if "SOURCE_DIR" in line:
                self.assertTrue(any(a in line for a in allowed), f"unexpected use of the checkout: {line.strip()}")

    def test_incomplete_skill_names_the_missing_files(self):
        self.make_skill(files=("SKILL.md", "scripts/skill_generator.py"))
        r = self.run_script(bash_candidates()[0])
        self.assertEqual(r.returncode, 1)
        self.assertIn("references/HARNESS.md", r.stderr)
        self.assertIn("references/commands/cli-anything.md", r.stderr)
        self.assertEqual(self.log.read_text(), "")

    def test_never_runs_upstream_installers(self):
        text = SCRIPT.read_text()
        self.assertNotRegex(text, r"install\.(sh|ps1)")
        self.assertNotIn("UV_CACHE_DIR=", text)

    def test_item12_copy_matches_script(self):
        doc = ITEM12.read_text()
        m = re.search(
            r"<<'CODEX_LAZYPACK_INSTALL_CLI_ANYTHING_SH'\n(.*?\n)CODEX_LAZYPACK_INSTALL_CLI_ANYTHING_SH\n",
            doc,
            re.S,
        )
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), SCRIPT.read_text())


if __name__ == "__main__":
    unittest.main(verbosity=2)
