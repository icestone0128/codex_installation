"""Tests that a generated install block writes every file byte for byte as the source has it.

Run: python3 -m unittest discover -s 200_Reference/scripts/tests

A here-document always ends what it writes with exactly one line break, so a source file that
ends with none, with two, or is empty used to be installed one byte off, and a CRLF text file
was installed with LF. Each case here renders the real block from a throwaway skill, runs it
with macOS's own bash (PATH cut down to the system folders) in a temp root whose name has a
space and non-ASCII characters, twice, and compares the bytes on disk with the source.
The verifier is then held to the same standard: what it reads out of the document must be
what bash wrote.
"""
from __future__ import annotations

import hashlib
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("sync_lazypack_embeds_bytes", SCRIPTS / "sync-lazypack-embeds.py")
gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gen)

SKILL = "bytes-skill"
SYSTEM_PATH = "/usr/bin:/bin"
VERIFY = SCRIPTS / "verify-lazypack-embeds.py"

HEREDOC_WORDS = (
    "#!/bin/sh\ncat > x <<'EOF'\nbody\nEOF\nLAZYPACK_INSTALL_EOF\nLAZYPACK_ROOT_EOF\n"
    + gen.delimiter(SKILL, Path("one.txt")) + "\n<<'M'\nM\n"
)
SHELL_TEXT = "back\\slash \\n \\\\ $HOME ${X:-y} $(id) `id` $'x' !! \"q\" 'q' 100% \\\nlast $ \\"

# name -> bytes. The names say what is special about each file.
CASES: dict[str, bytes] = {
    "SKILL.md": "---\nname: bytes-skill\n---\n\n# 逐位元組測試\n".encode("utf-8"),
    "end-0.json": b'{"a": 1}',
    "end-1.txt": b"line\n",
    "end-2.md": "第一行\n\n".encode("utf-8"),
    "end-3.md": b"a\n\n\n",
    "pkg/__init__.py": b"",
    "only-one-newline.txt": b"\n",
    "only-two-newlines.txt": b"\n\n",
    "crlf.txt": b"first\r\nsecond\r\n",
    "crlf-end-0.txt": b"a\r\nb",
    "lone-cr.txt": b"a\rb\n",
    "mixed-endings.txt": b"a\r\nb\nc\n",
    "heredoc-words.sh": HEREDOC_WORDS.encode("utf-8"),
    "heredoc-words-end-0.sh": HEREDOC_WORDS.rstrip("\n").encode("utf-8"),
    "heredoc-words-end-2.sh": (HEREDOC_WORDS + "\n").encode("utf-8"),
    "shell-text.txt": (SHELL_TEXT + "\n").encode("utf-8"),
    "shell-text-end-0.txt": SHELL_TEXT.encode("utf-8"),
    "shell-text-end-2.txt": (SHELL_TEXT + "\n\n").encode("utf-8"),
    "nul-in-text.txt": b"a\x00b\n",
    "control-end-0.txt": b"a\x01b\x7fc\x0c\x1b[0m",
    "blanks-end-0.txt": b"  \n \t",
    "scripts/run-end-0.sh": b"#!/bin/sh\necho hi",
    "assets/logo.bin": bytes([0x89, 0x50, 0x0D, 0x0A, 0x1A, 0x0A, 0x00, 0xFF, 0xFE]),
}
EXECUTABLE = {"scripts/run-end-0.sh"}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def make_source(root: Path, cases: dict[str, bytes]) -> Path:
    skill = root / "skills" / SKILL
    for name, data in cases.items():
        path = skill / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        if name in EXECUTABLE:
            path.chmod(0o755)
    return skill


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="lazypack-bytes-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.source = make_source(self.tmp / "master", CASES)
        saved = gen.SYNC_SKILLS
        gen.SYNC_SKILLS = self.tmp / "master" / "skills"
        self.addCleanup(setattr, gen, "SYNC_SKILLS", saved)
        home = self.tmp / "home"
        home.mkdir()
        self.env = {"PATH": SYSTEM_PATH, "HOME": str(home), "AGENT_DATA_HOME": str(home / "data"), "LC_ALL": "C"}

    def run_script(self, script_text: str, name: str, root: Path):
        script = self.tmp / f"{name}.sh"
        script.write_text(script_text.replace("{{SYNC_ROOT}}", str(root)) + "\n", encoding="utf-8")
        return subprocess.run(["/bin/bash", str(script)], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", env=self.env, cwd=str(self.tmp), timeout=120)

    def assert_installed_exactly(self, root: Path, cases: dict[str, bytes], note: str):
        target = root / "skills" / SKILL
        wrong = [name for name, data in cases.items()
                 if not (target / name).is_file() or digest((target / name).read_bytes()) != digest(data)]
        self.assertEqual(wrong, [], f"{note}：這些檔裝出來和來源不是逐位元組相同")
        extra = sorted(p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file())
        self.assertEqual(extra, sorted(cases), note)


@unittest.skipUnless(Path("/bin/bash").exists(), "needs /bin/bash")
class InstalledBytes(Base):
    def block(self) -> str:
        return gen.wrap_install_script("set -e\n\n" + gen.render_skill(SKILL))

    def test_every_kind_of_file_ending_installs_byte_for_byte_first_and_again(self):
        root = self.tmp / "同步 根目錄"
        root.mkdir()
        block = self.block()
        for attempt in ("首次", "重跑"):
            done = self.run_script(block, "install", root)
            self.assertEqual(done.returncode, 0, attempt + done.stdout + done.stderr)
            self.assertEqual(done.stderr, "", attempt)
            self.assert_installed_exactly(root, CASES, attempt)
        self.assertTrue(os.access(root / "skills" / SKILL / "scripts" / "run-end-0.sh", os.X_OK))
        self.assertIn("和舊版相比沒有內容不同或多出來的檔", done.stdout)

    def test_each_case_on_its_own(self):
        # One file per block, so a failure names the ending that broke instead of the whole set.
        for name, data in CASES.items():
            if name == "SKILL.md":
                continue
            with self.subTest(case=name):
                work = Path(tempfile.mkdtemp(prefix="one-", dir=str(self.tmp)))
                cases = {"SKILL.md": CASES["SKILL.md"], name: data}
                make_source(work / "master", cases)
                gen.SYNC_SKILLS = work / "master" / "skills"
                root = work / "root 根"
                root.mkdir()
                for attempt in ("首次", "重跑"):
                    done = self.run_script(self.block(), "one", root)
                    self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                    self.assert_installed_exactly(root, cases, f"{name} {attempt}")

    def test_rerun_over_a_file_someone_edited_puts_the_exact_bytes_back(self):
        root = self.tmp / "root"
        root.mkdir()
        self.assertEqual(self.run_script(self.block(), "first", root).returncode, 0)
        target = root / "skills" / SKILL
        (target / "end-0.json").write_bytes(b"edited\n\n\n")
        (target / "pkg" / "__init__.py").write_bytes(b"no longer empty\n")
        (target / "end-2.md").write_bytes(b"x")
        done = self.run_script(self.block(), "second", root)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_installed_exactly(root, CASES, "改過之後重跑")

    def test_block_holds_no_carriage_return_or_nul(self):
        # A page copied from a browser loses carriage returns, so none may be needed in the text.
        block = self.block()
        self.assertNotIn("\r", block)
        self.assertNotIn("\x00", block)

    def test_plain_text_files_stay_readable_here_documents(self):
        block = self.block()
        for name in ("end-0.json", "end-1.txt", "end-2.md", "shell-text-end-0.txt", "heredoc-words.sh"):
            marker = gen.delimiter(SKILL, Path(name))
            self.assertIn(f'cat > "{{{{SYNC_ROOT}}}}/skills/{SKILL}/{name}" <<\'{marker}\'\n', block, name)
        self.assertIn(f': > "{{{{SYNC_ROOT}}}}/skills/{SKILL}/pkg/__init__.py"\n', block)


@unittest.skipUnless(Path("/bin/bash").exists(), "needs /bin/bash")
class DocumentAndVerifier(Base):
    def document(self) -> Path:
        doc = self.tmp / "item.md"
        doc.write_text("# 文件\n\n<!-- BEGIN EMBEDDED_SKILLS -->\n<!-- END EMBEDDED_SKILLS -->\n", encoding="utf-8")
        doc.write_bytes(gen.build_embedded_section(doc, [SKILL]).encode("utf-8"))
        return doc

    def verify(self, doc: Path):
        return subprocess.run([sys.executable, str(VERIFY), "--skill", SKILL, "--item", str(doc),
                               "--skills-root", str(self.tmp / "master" / "skills")],
                              capture_output=True, text=True, encoding="utf-8")

    def fenced(self, doc: Path) -> str:
        lines = doc.read_bytes().decode("utf-8").split("\n")
        start = next(i for i, line in enumerate(lines) if gen.WRAPPER_OPEN.match(line))
        word = gen.WRAPPER_OPEN.match(lines[start]).group(1)
        end = max(i for i, line in enumerate(lines) if line == word)
        return "\n".join(lines[start:end + 1])

    def test_document_round_trip_is_stable_installs_exactly_and_verifies(self):
        doc = self.document()
        first = doc.read_bytes()
        self.assertEqual(gen.build_embedded_section(doc, [SKILL]).encode("utf-8"), first)
        root = self.tmp / "文件 根目錄"
        root.mkdir()
        for attempt in ("首次", "重跑"):
            done = self.run_script(self.fenced(doc), "doc", root)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assert_installed_exactly(root, CASES, attempt)
        good = self.verify(doc)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        self.assertIn(f"IDENTICAL={len(CASES)}  DIFFERS=0  MISSING=0  BACKUP_GUARD=ok", good.stdout)
        self.assertIn("逐位元組", good.stdout)

    def test_verifier_reports_each_kind_of_byte_difference_and_fails(self):
        doc = self.document()
        text = doc.read_bytes().decode("utf-8")

        def body_of(name: str) -> str:
            marker = gen.delimiter(SKILL, Path(name))
            head = f'cat > "{{{{SYNC_ROOT}}}}/skills/{SKILL}/{name}" <<\'{marker}\'\n'
            start = text.index(head) + len(head)
            return text[start - len(head):text.index(f"\n{marker}\n", start) + len(marker) + 2]

        # What the generator wrote before: trailing line breaks dropped, one put back.
        two = body_of("end-2.md")
        marker_two = gen.delimiter(SKILL, Path("end-2.md"))
        text = text.replace(two, two.replace(f"\n\n{marker_two}\n", f"\n{marker_two}\n"))
        zero = body_of("end-0.json")
        after = text.index(zero) + len(zero)
        trim_end = text.index("\n\n", after)  # the lines that take the extra line break off again
        self.assertIn("lazypack_", text[after:trim_end])
        text = text[:after] + text[trim_end + 1:]
        empty = f': > "{{{{SYNC_ROOT}}}}/skills/{SKILL}/pkg/__init__.py"\n'
        marker_empty = gen.delimiter(SKILL, Path("pkg/__init__.py"))
        text = text.replace(empty, f'cat > "{{{{SYNC_ROOT}}}}/skills/{SKILL}/pkg/__init__.py" <<\'{marker_empty}\'\n\n{marker_empty}\n')
        one = body_of("end-1.txt")
        text = text.replace(one, one.replace("line\n", "lime\n"))
        doc.write_bytes(text.encode("utf-8"))

        bad = self.verify(doc)
        self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
        self.assertIn(f"IDENTICAL={len(CASES) - 4}  DIFFERS=4  MISSING=0", bad.stdout)
        report = {line.split()[1]: line for line in bad.stdout.splitlines() if line.startswith("  DIFFERS")}
        self.assertEqual(sorted(report), ["end-0.json", "end-1.txt", "end-2.md", "pkg/__init__.py"])
        self.assertIn("結尾換行", report["end-2.md"])
        self.assertIn("結尾換行", report["end-0.json"])
        self.assertIn("結尾換行", report["pkg/__init__.py"])
        self.assertIn("內容不同", report["end-1.txt"])
        self.assertNotIn("結尾換行", report["end-1.txt"])

        # And the tampered document really installs those four files differently: the verifier
        # reads out of the text what bash writes.
        root = self.tmp / "tampered"
        root.mkdir()
        done = self.run_script(self.fenced(doc), "tampered", root)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        target = root / "skills" / SKILL
        wrong = sorted(name for name, data in CASES.items() if (target / name).read_bytes() != data)
        self.assertEqual(wrong, sorted(report))

    def test_verifier_sees_a_line_ending_changed_in_the_document(self):
        doc = self.document()
        text = doc.read_bytes().decode("utf-8")
        self.assertIn("\n第一行\n", text)
        doc.write_bytes(text.replace("\n第一行\n", "\n第一行\r\n", 1).encode("utf-8"))
        bad = self.verify(doc)
        self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
        line = next(line for line in bad.stdout.splitlines() if line.startswith("  DIFFERS"))
        self.assertIn("end-2.md", line)
        self.assertIn("CR", line)

    def test_verifier_counts_a_file_that_is_not_in_the_document_as_missing(self):
        doc = self.document()
        (self.source / "added-later.txt").write_bytes(b"new")
        bad = self.verify(doc)
        self.assertEqual(bad.returncode, 1, bad.stdout)
        self.assertIn("  MISSING  added-later.txt", bad.stdout)


if __name__ == "__main__":
    unittest.main()
