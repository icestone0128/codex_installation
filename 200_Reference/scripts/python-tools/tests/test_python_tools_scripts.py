"""Tests for the Item 34 installer and verifier.

Run with the shared runtime so the document smoke tests are not skipped:
  PYTHONDONTWRITEBYTECODE=1 python-tools-python -m unittest discover -s 200_Reference/scripts/python-tools/tests
Plain python3 also works; tests that need the document packages are skipped there.

The installer is only ever run with --help, --dry-run, or against stub `brew`/`uv`/`curl`
commands in a temporary HOME, so no test installs, downloads or touches the real runtime.
"""
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
INSTALLER = HERE.parent / "install_python_tools.sh"
VERIFIER = HERE.parent / "verify_python_tools.py"


def load_verifier():
    spec = importlib.util.spec_from_file_location("verify_python_tools_under_test", VERIFIER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


verify = load_verifier()


def have_document_packages() -> bool:
    try:
        for name in ("matplotlib", "pymupdf", "qrcode", "docx", "openpyxl", "pptx", "pypdf", "reportlab", "PIL"):
            __import__(name)
    except Exception:
        return False
    return True


STUB = """#!/bin/sh
echo "{name} $*" >> "{log}"
{tail}
"""


class InstallerSandbox:
    """Temporary HOME, runtime folder and stub commands that log every call."""

    def __init__(self, uv_tail: str = "exit 0"):
        self.root = Path(tempfile.mkdtemp(prefix="item34-installer-"))
        self.home = self.root / "home"
        self.home.mkdir()
        self.codex_home = self.home / ".codex"
        self.runtime = self.codex_home / "python-tools"
        self.venv = self.runtime / "teaching-file-tools" / ".venv"
        self.stub_dir = self.root / "stubs"
        self.stub_dir.mkdir()
        self.log = self.root / "calls.log"
        self.log.write_text("", encoding="utf-8")
        for name, tail in (("brew", "exit 0"), ("curl", "exit 9"), ("uv", uv_tail)):
            path = self.stub_dir / name
            path.write_text(STUB.format(name=name, log=self.log, tail=tail), encoding="utf-8")
            path.chmod(path.stat().st_mode | stat.S_IXUSR)

    def run(self, *args: str, shell: str = "/bin/bash", **env_overrides: str) -> subprocess.CompletedProcess:
        env = {
            "HOME": str(self.home),
            "PATH": f"{self.stub_dir}:/usr/bin:/bin",
            "CODEX_HOME": str(self.codex_home),
            "LANG": "C",
        }
        env.update(env_overrides)
        return subprocess.run([shell, str(INSTALLER), *args], env=env, capture_output=True, text=True, timeout=60)

    def calls(self) -> list[str]:
        return [line for line in self.log.read_text(encoding="utf-8").splitlines() if line]

    def changing_calls(self) -> list[str]:
        # `brew --prefix <formula>` only reads where a formula lives; everything else could change state.
        return [line for line in self.calls() if not line.startswith("brew --prefix")]

    def write_stub(self, name: str, body: str) -> None:
        path = self.stub_dir / name
        path.write_text(f'#!/bin/sh\necho "{name} $*" >> "{self.log}"\n{body}\n', encoding="utf-8")
        path.chmod(0o755)

    def write_pyvenv(self, line: str) -> None:
        self.venv.mkdir(parents=True)
        (self.venv / "pyvenv.cfg").write_text(f"home = /nowhere\n{line}\ninclude-system-site-packages = false\n", encoding="utf-8")

    def cleanup(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)


def shell_local_problems(text: str) -> dict:
    """{function: [lower-case names assigned without `local`, plus `local x=$(...)` lines]}."""
    problems = {}
    for name, body in re.findall(r"^([a-z_][a-z0-9_]*)\(\) \{\n(.*?)^\}", text, re.S | re.M):
        body = re.sub(r"<<'?(\w+)'?\n.*?^\1$", "", body, flags=re.S | re.M)  # heredoc bodies
        body = re.sub(r"-c '.*?'", "", body, flags=re.S)  # embedded Python programs
        body = re.sub(r"(?m)^\s*#.*$", "", body)
        found = []
        declared = set()
        for decl in re.findall(r"(?m)^\s*local ([^\n]+)", body):
            if re.search(r"\b[a-z_][a-z0-9_]*=[^ ]*\$\(", decl):
                found.append("local " + re.match(r"([a-z_][a-z0-9_]*)", decl).group(1) + "=$(...)")
            declared.update(re.findall(r"([a-z_][a-z0-9_]*)(?:=|\s|$)", re.sub(r'"[^"]*"', "", decl)))
        code = re.sub(r"(?m)^\s*local [^\n]*$", "", body)
        code = re.sub(r'"(?:[^"\\\n]|\\.)*"|\'[^\'\n]*\'', '""', code)  # quoted text is not code
        assigned = set(re.findall(r"(?:^|[\s;&|()])([a-z_][a-z0-9_]*)=(?!=)", code, re.M))
        assigned |= set(re.findall(r"\bfor ([a-z_][a-z0-9_]*) in", code))
        for names in re.findall(r"read -r ([a-z_ ]+?) <<<", code):
            assigned |= set(names.split())
        found += sorted(assigned - declared)
        if found:
            problems[name] = found
    return problems


SHELLS = [s for s in dict.fromkeys(["/bin/bash", shutil.which("bash")]) if s and os.access(s, os.X_OK)]


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.box = InstallerSandbox()
        self.addCleanup(self.box.cleanup)

    def test_help_exits_without_side_effects(self):
        for shell in SHELLS:
            with self.subTest(shell=shell):
                result = self.box.run("--help", shell=shell)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("Usage: install_python_tools.sh", result.stdout)
                self.assertEqual(self.box.calls(), [])
                self.assertEqual(list(self.box.home.iterdir()), [])

    def test_unknown_option_exits_2_without_side_effects(self):
        result = self.box.run("--yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("unknown option: --yes", result.stderr)
        self.assertEqual(self.box.calls(), [])
        self.assertEqual(list(self.box.home.iterdir()), [])

    def test_dry_run_prints_plan_and_changes_nothing(self):
        (self.box.home / ".doc-to-md").mkdir()
        for shell in SHELLS:
            with self.subTest(shell=shell):
                result = self.box.run("--dry-run", shell=shell)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("Dry run: nothing is installed", result.stdout)
                self.assertIn("(Python 3.12; create)", result.stdout)
                self.assertIn("sympy", result.stdout)
                self.assertIn("markitdown[pdf,docx,pptx,xlsx]", result.stdout)
                self.assertIn(f"move {self.box.home / '.doc-to-md'} -> {self.box.codex_home / 'doc-to-md'}", result.stdout)
                self.assertIn("--packages-only --smoke", result.stdout)
                if sys.platform == "darwin":
                    self.assertIn("brew install tesseract tesseract-lang ghostscript poppler ffmpeg-full imagemagick cairo", result.stdout)
                self.assertEqual(self.box.changing_calls(), [])
                self.assertFalse(self.box.codex_home.exists())
                self.assertTrue((self.box.home / ".doc-to-md").is_dir())

    def test_dry_run_reports_reuse_for_matching_venv(self):
        self.box.write_pyvenv("version_info = 3.12")
        result = self.box.run("--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("(Python 3.12; reuse)", result.stdout)

    def test_venv_from_other_python_stops_before_brew_or_uv(self):
        self.box.write_pyvenv("version_info = 3.14.1")
        for args in ((), ("--dry-run",)):
            with self.subTest(args=args):
                result = self.box.run(*args, INSTALL_SYSTEM_TOOLS="1", UV_BIN=str(self.box.stub_dir / "uv"))
                self.assertEqual(result.returncode, 1)
                self.assertIn("built for Python 3.14, not 3.12", result.stderr)
                self.assertIn("Nothing was changed", result.stderr)
                self.assertEqual(self.box.calls(), [])
                self.assertFalse((self.box.runtime / "bin").exists())
                self.assertTrue((self.box.venv / "pyvenv.cfg").is_file())

    def test_folder_without_pyvenv_cfg_stops(self):
        self.box.venv.mkdir(parents=True)
        (self.box.venv / "notes.txt").write_text("keep me", encoding="utf-8")
        result = self.box.run(INSTALL_SYSTEM_TOOLS="0", UV_BIN=str(self.box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("no pyvenv.cfg", result.stderr)
        self.assertEqual(self.box.calls(), [])
        self.assertEqual((self.box.venv / "notes.txt").read_text(encoding="utf-8"), "keep me")

    def test_matching_venv_reaches_uv_with_full_package_list(self):
        box = InstallerSandbox(uv_tail='case "$1" in pip) exit 7 ;; esac\nexit 0')
        self.addCleanup(box.cleanup)
        for cfg_line in ("version_info = 3.12", "version = 3.12.9"):
            with self.subTest(cfg=cfg_line):
                shutil.rmtree(box.codex_home, ignore_errors=True)
                box.log.write_text("", encoding="utf-8")
                box.write_pyvenv(cfg_line)
                result = box.run(INSTALL_SYSTEM_TOOLS="0", INSTALL_AUTO_EDITOR="0", UV_BIN=str(box.stub_dir / "uv"))
                # The stub uv fails `pip install`, so set -e stops right after it; the EXIT trap
                # keeps exit code 7 and says the run was cut short.
                self.assertEqual(result.returncode, 7, result.stderr)
                self.assertIn("Stopped: a step failed with exit code 7", result.stderr)
                self.assertNotIn("failed and were skipped", result.stderr)
                calls = box.calls()
                self.assertEqual(calls[0], f"uv venv --allow-existing --python 3.12 {box.venv}")
                self.assertTrue(calls[1].startswith(f"uv pip install --upgrade --python {box.venv}/bin/python "))
                for package in ("python-docx", "PyMuPDF", "markitdown[pdf,docx,pptx,xlsx]", "yt-dlp[default]", "cairosvg", "sympy"):
                    self.assertIn(f" {package}", calls[1])
                self.assertFalse(any(call.startswith(("brew", "curl")) for call in box.changing_calls()))

    @unittest.skipUnless(sys.platform == "darwin", "the Homebrew step only runs on macOS")
    def test_failed_uv_pip_after_skipped_brew_lists_skipped_steps(self):
        # Review item 16: a set -e stop after a skipped step used to end with an empty stderr.
        box = InstallerSandbox(uv_tail='case "$1" in pip) exit 7 ;; esac\nexit 0')
        self.addCleanup(box.cleanup)
        box.write_stub("brew", 'if [ "$1" = install ]; then exit 3; fi\nexit 0')
        result = box.run(INSTALL_SYSTEM_TOOLS="1", INSTALL_AUTO_EDITOR="0", UV_BIN=str(box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertIn("Stopped: a step failed with exit code 7", result.stderr)
        self.assertIn("  - Homebrew: brew install", result.stderr)
        self.assertNotIn("Python tools installed at:", result.stdout)

    def _installer_with_fake_venv_python(self, python_exit: int) -> InstallerSandbox:
        # The stub uv creates a venv whose `python` only logs its arguments, so the run reaches
        # the wrappers and the final verification without installing anything.
        box = InstallerSandbox()
        self.addCleanup(box.cleanup)
        (box.stub_dir / "uv").write_text(
            "#!/bin/sh\n"
            f'echo "uv $*" >> "{box.log}"\n'
            'if [ "$1" = venv ]; then\n'
            '  mkdir -p "$5/bin"\n'
            f"  printf '#!/bin/sh\\necho \"venvpython $*\" >> \"{box.log}\"\\nexit {python_exit}\\n' > \"$5/bin/python\"\n"
            '  chmod +x "$5/bin/python"\n'
            "fi\n"
            "exit 0\n",
            encoding="utf-8",
        )
        return box

    def test_install_ends_with_packages_only_smoke(self):
        box = self._installer_with_fake_venv_python(0)
        result = box.run(INSTALL_SYSTEM_TOOLS="0", INSTALL_AUTO_EDITOR="0", UV_BIN=str(box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"venvpython {INSTALLER.parent / 'verify_python_tools.py'} --packages-only --smoke", box.calls())
        self.assertIn("Python tools installed at:", result.stdout)
        wrapper = box.runtime / "bin" / "python-tools-python"
        self.assertTrue(os.access(wrapper, os.X_OK))

    def test_failed_smoke_fails_the_install(self):
        box = self._installer_with_fake_venv_python(1)
        result = box.run(INSTALL_SYSTEM_TOOLS="0", INSTALL_AUTO_EDITOR="0", UV_BIN=str(box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("Verification failed", result.stderr)
        self.assertNotIn("Python tools installed at:", result.stdout)

    def test_installer_without_verifier_falls_back_to_imports(self):
        box = self._installer_with_fake_venv_python(0)
        lone = box.root / "lone"
        lone.mkdir()
        shutil.copy2(INSTALLER, lone / INSTALLER.name)
        env = {"HOME": str(box.home), "PATH": f"{box.stub_dir}:/usr/bin:/bin", "CODEX_HOME": str(box.codex_home),
               "INSTALL_SYSTEM_TOOLS": "0", "INSTALL_AUTO_EDITOR": "0", "UV_BIN": str(box.stub_dir / "uv")}
        result = subprocess.run(["/bin/bash", str(lone / INSTALLER.name)], env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("checking imports only", result.stdout)
        self.assertTrue(any(call.startswith("venvpython -c import docx") for call in box.calls()))

    def test_github_api_failure_skips_auto_editor_but_installs_packages(self):
        # Review item 14: a failed release lookup used to abort the run before `uv pip install`.
        box = self._installer_with_fake_venv_python(0)
        result = box.run(INSTALL_SYSTEM_TOOLS="0", INSTALL_AUTO_EDITOR="1", UV_BIN=str(box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 1, result.stderr)
        calls = box.calls()
        self.assertTrue(any(call.startswith("curl ") for call in calls))
        self.assertTrue(any(call.startswith("uv pip install --upgrade") for call in calls))
        self.assertIn(f"venvpython {INSTALLER.parent / 'verify_python_tools.py'} --packages-only --smoke", calls)
        self.assertIn("Auto-Editor skipped", result.stdout)
        self.assertIn("Python tools installed at:", result.stdout)
        self.assertIn("Done, except for the skipped steps", result.stderr)
        self.assertIn("  - Auto-Editor: not installed or updated", result.stderr)
        self.assertNotIn("Homebrew:", result.stderr)
        self.assertFalse((box.runtime / "bin" / "auto-editor").exists())

    def test_failed_playwright_download_keeps_exit_code_and_lists_steps(self):
        # Review item 16: Playwright's own failure stopped the run with nothing on stderr.
        box = self._installer_with_fake_venv_python(5)
        result = box.run(INSTALL_SYSTEM_TOOLS="0", INSTALL_AUTO_EDITOR="1", INSTALL_PLAYWRIGHT_BROWSER="1",
                         UV_BIN=str(box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 5, result.stderr)
        self.assertIn("venvpython -m playwright install chromium-headless-shell", box.calls())
        self.assertIn("Stopped: a step failed with exit code 5", result.stderr)
        self.assertIn("  - Auto-Editor: not installed or updated", result.stderr)
        self.assertFalse(any(call.startswith("venvpython ") and "--smoke" in call for call in box.calls()))

    def _assert_packages_installed_and_verified(self, box: InstallerSandbox, result: subprocess.CompletedProcess) -> list[str]:
        calls = box.calls()
        self.assertIn(f"uv venv --allow-existing --python 3.12 {box.venv}", calls)
        self.assertTrue(any(call.startswith("uv pip install --upgrade") for call in calls))
        self.assertIn(f"venvpython {INSTALLER.parent / 'verify_python_tools.py'} --packages-only --smoke", calls)
        self.assertTrue(os.access(box.runtime / "bin" / "python-tools-python", os.X_OK))
        self.assertIn("Python tools installed at:", result.stdout)
        return calls

    @unittest.skipUnless(sys.platform == "darwin", "the Homebrew step only runs on macOS")
    def test_failed_brew_install_skips_homebrew_but_installs_packages(self):
        # 2026-12-01 audit: a failed `brew install` used to stop the run before `uv pip install`.
        box = self._installer_with_fake_venv_python(0)
        box.write_stub("brew", 'if [ "$1" = install ]; then exit 3; fi\nexit 0')
        result = box.run(INSTALL_SYSTEM_TOOLS="1", INSTALL_AUTO_EDITOR="0", UV_BIN=str(box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 1, result.stderr)
        calls = self._assert_packages_installed_and_verified(box, result)
        brew_call = "brew install tesseract tesseract-lang ghostscript poppler ffmpeg-full imagemagick cairo"
        self.assertLess(calls.index(brew_call), calls.index(f"uv venv --allow-existing --python 3.12 {box.venv}"))
        self.assertIn("Homebrew skipped: brew install failed", result.stdout)
        self.assertIn("Done, except for the skipped steps", result.stderr)
        self.assertIn(f"  - Homebrew: {brew_call} failed.", result.stderr)
        self.assertNotIn("Auto-Editor:", result.stderr)

    @unittest.skipUnless(sys.platform == "darwin", "the Homebrew step only runs on macOS")
    def test_missing_brew_skips_homebrew_but_installs_packages(self):
        box = self._installer_with_fake_venv_python(0)
        (box.stub_dir / "brew").unlink()
        if shutil.which("brew", path="/usr/bin:/bin"):
            self.skipTest("a real brew sits in /usr/bin or /bin")
        result = box.run(INSTALL_SYSTEM_TOOLS="1", INSTALL_AUTO_EDITOR="0", UV_BIN=str(box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 1, result.stderr)
        self._assert_packages_installed_and_verified(box, result)
        self.assertIn("Homebrew skipped: brew was not found", result.stdout)
        self.assertIn("  - Homebrew: brew not found", result.stderr)

    @unittest.skipUnless(sys.platform == "darwin", "the Homebrew step only runs on macOS")
    def test_every_skipped_step_is_listed(self):
        # Formulae install fine; the LibreOffice cask and the Auto-Editor lookup (stub curl) fail.
        box = self._installer_with_fake_venv_python(0)
        box.write_stub("brew", 'if [ "$1" = install ] && [ "$2" = --cask ]; then exit 4; fi\nexit 0')
        result = box.run(INSTALL_SYSTEM_TOOLS="1", INSTALL_OFFICE_TOOLS="1", INSTALL_AUTO_EDITOR="1",
                         UV_BIN=str(box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 1, result.stderr)
        self._assert_packages_installed_and_verified(box, result)
        self.assertIn("brew install --cask libreoffice", box.calls())
        self.assertNotIn("  - Homebrew:", result.stderr)
        self.assertIn("  - LibreOffice: brew install --cask libreoffice failed.", result.stderr)
        self.assertIn("  - Auto-Editor: not installed or updated", result.stderr)

    @unittest.skipUnless(sys.platform == "darwin", "the Homebrew step only runs on macOS")
    def test_failed_verification_still_lists_skipped_homebrew(self):
        box = self._installer_with_fake_venv_python(1)
        box.write_stub("brew", 'if [ "$1" = install ]; then exit 3; fi\nexit 0')
        result = box.run(INSTALL_SYSTEM_TOOLS="1", INSTALL_AUTO_EDITOR="0", UV_BIN=str(box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("Verification failed", result.stderr)
        self.assertNotIn("Stopped:", result.stderr)
        self.assertIn("  - Homebrew: brew install", result.stderr)
        self.assertNotIn("Python tools installed at:", result.stdout)

    def test_successful_run_lists_no_skipped_steps(self):
        box = self._installer_with_fake_venv_python(0)
        result = box.run(INSTALL_SYSTEM_TOOLS="1", INSTALL_AUTO_EDITOR="0", UV_BIN=str(box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("failed and were skipped", result.stderr)
        self.assertNotIn("Stopped:", result.stderr)

    def _fake_ffmpeg_prefix(self, box: InstallerSandbox) -> Path:
        prefix = box.root / "cellar" / "ffmpeg-full"
        (prefix / "bin").mkdir(parents=True)
        for name in ("ffmpeg", "ffprobe"):
            tool = prefix / "bin" / name
            tool.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            tool.chmod(0o755)
        box.write_stub("brew", f'if [ "$1" = --prefix ] && [ "$2" = ffmpeg-full ]; then echo "{prefix}"; fi\nexit 0')
        return prefix

    def test_ffmpeg_wrappers_follow_brew_prefix(self):
        # Review item 15: the keg-only ffmpeg-full lives under whatever prefix Homebrew reports.
        box = self._installer_with_fake_venv_python(0)
        prefix = self._fake_ffmpeg_prefix(box)
        plan = box.run("--dry-run", INSTALL_SYSTEM_TOOLS="0", INSTALL_AUTO_EDITOR="0")
        self.assertEqual(plan.returncode, 0, plan.stderr)
        self.assertIn(f"ffmpeg and ffprobe wrappers -> {prefix}/bin", plan.stdout)
        self.assertNotIn("auto-editor", plan.stdout.split("Wrappers:", 1)[1].splitlines()[0])
        result = box.run(INSTALL_SYSTEM_TOOLS="0", INSTALL_AUTO_EDITOR="0", UV_BIN=str(box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("ffmpeg", "ffprobe"):
            self.assertIn(f'exec "{prefix}/bin/{name}"', (box.runtime / "bin" / name).read_text(encoding="utf-8"))

    def test_dry_run_lists_one_move_per_destination(self):
        # Review item 16: two old audio-to-md copies; only the first can move, as in the real run.
        (self.box.home / ".audio-to-md").mkdir()
        (self.box.runtime / "audio-to-md").mkdir(parents=True)
        result = self.box.run("--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        dest = self.box.codex_home / "audio-to-md"
        self.assertEqual(result.stdout.count(f"-> {dest}"), 1)
        self.assertIn(f"move {self.box.home / '.audio-to-md'} -> {dest}", result.stdout)
        self.assertIn(f"keep {self.box.runtime / 'audio-to-md'} ({dest} already exists", result.stdout)

    def test_real_run_matches_dry_run_for_two_copies(self):
        box = self._installer_with_fake_venv_python(0)
        (box.home / ".audio-to-md").mkdir()
        (box.home / ".audio-to-md" / "marker").write_text("home copy", encoding="utf-8")
        (box.runtime / "audio-to-md").mkdir(parents=True)
        result = box.run(INSTALL_SYSTEM_TOOLS="0", INSTALL_AUTO_EDITOR="0", UV_BIN=str(box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((box.codex_home / "audio-to-md" / "marker").read_text(encoding="utf-8"), "home copy")
        self.assertTrue((box.runtime / "audio-to-md").is_dir())
        self.assertFalse((box.home / ".audio-to-md").exists())

    def test_legacy_symlinks_removed_only_when_redundant(self):
        # Review item 17: a link to some other real install must survive.
        box = self._installer_with_fake_venv_python(0)
        elsewhere = box.root / "tools" / "doc-to-md"
        elsewhere.mkdir(parents=True)
        (box.home / ".doc-to-md").symlink_to(elsewhere)
        (box.codex_home / "audio-to-md").mkdir(parents=True)
        (box.home / ".audio-to-md").symlink_to(box.codex_home / "audio-to-md")
        (box.home / ".vlm-to-md").symlink_to(box.root / "gone")
        plan = box.run("--dry-run")
        self.assertEqual(plan.returncode, 0, plan.stderr)
        self.assertIn(f"leave symlink {box.home / '.doc-to-md'}: it points to {elsewhere}", plan.stdout)
        self.assertIn(f"remove symlink {box.home / '.audio-to-md'}", plan.stdout)
        self.assertIn(f"remove symlink {box.home / '.vlm-to-md'}", plan.stdout)
        self.assertTrue((box.home / ".audio-to-md").is_symlink())
        result = box.run(INSTALL_SYSTEM_TOOLS="0", INSTALL_AUTO_EDITOR="0", UV_BIN=str(box.stub_dir / "uv"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((box.home / ".doc-to-md").is_symlink())
        self.assertTrue(elsewhere.is_dir())
        self.assertFalse((box.home / ".audio-to-md").is_symlink())
        self.assertTrue((box.codex_home / "audio-to-md").is_dir())
        self.assertFalse((box.home / ".vlm-to-md").is_symlink())
        self.assertIn("leave symlink", result.stdout)

    def test_fallback_import_list_matches_verifier(self):
        text = INSTALLER.read_text(encoding="utf-8")
        match = re.search(r'-c "(import docx[^"]+)"', text)
        self.assertIsNotNone(match, "fallback import line not found")
        names = set()
        for statement in match.group(1).split(";"):
            statement = statement.strip()
            if statement.startswith("import "):
                names.update(part.strip() for part in statement[len("import "):].split(","))
        self.assertEqual(names, set(verify.IMPORTS))

    def test_ejs_solver_is_checked(self):
        # 2026-12-01 audit: yt-dlp[default] is installed for its EJS solver, so both checks import it.
        self.assertIn("yt_dlp_ejs", verify.IMPORTS)

    def test_every_pip_package_has_an_import_check(self):
        # Review item 17: docx2pdf was installed but never imported. cairosvg is checked on its
        # own (cairosvg_status) because it needs Homebrew's cairo; pywin32 is Windows-only.
        text = INSTALLER.read_text(encoding="utf-8")
        block = re.search(r"PIP_PACKAGES=\(\n(.*?)\n\)", text, re.S).group(1)
        packages = {re.sub(r"\[.*", "", name.strip("'")) for name in block.split()}
        import_names = {"python-docx": "docx", "python-pptx": "pptx", "PyMuPDF": "pymupdf", "fpdf2": "fpdf",
                        "pillow": "PIL", "opencc-python-reimplemented": "opencc",
                        "opencv-python-headless": "cv2", "yt-dlp": "yt_dlp"}
        missing = {pkg for pkg in packages
                   if pkg != "cairosvg" and import_names.get(pkg, pkg.replace("-", "_")) not in verify.IMPORTS}
        self.assertEqual(missing, set())


    def test_function_variables_are_local(self):
        # Review item 19: helpers shared global names (target, mode, command_name), so one call could
        # change another's value. Lower-case names assigned inside a function must be declared local;
        # upper-case names (VENV_STATE, LEGACY_CLAIMED, FAILED_STEPS) are deliberate globals.
        text = INSTALLER.read_text(encoding="utf-8")
        self.assertEqual(shell_local_problems(text), {})
        self.assertGreater(text.count("  local "), 10)

    def test_local_checker_catches_broken_copy(self):
        # Second review item 6: assignments after `then`, `;`, `do` or a case label, and
        # `local x="$(cmd)"` (which hides cmd's exit status) must all be reported.
        broken = INSTALLER.read_text(encoding="utf-8")
        broken = broken.replace('    Darwin/arm64) asset="auto-editor-macos-arm64" ;;',
                                '    Darwin/arm64) leaked_case="auto-editor-macos-arm64" ;;')
        broken += textwrap.dedent("""
            broken_helper() {
              local ok="$1"
              if [ -n "$ok" ]; then leaked_then=1; fi
              true; leaked_semicolon=2
              for i in 1; do leaked_do=3; done
              local masked="$(false)"
              echo "not_an_assignment=$ok" 'quoted_x=1'
            }
            """)
        problems = shell_local_problems(broken)
        self.assertIn("leaked_case", problems.get("install_auto_editor", []))
        self.assertEqual(sorted(problems["broken_helper"]),
                         ["i", "leaked_do", "leaked_semicolon", "leaked_then", "local masked=$(...)"])


class VerifierCliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="item34-verify-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        # An empty runtime home means no re-exec into the real shared runtime.
        self.env = dict(os.environ, PYTHON_TOOLS_HOME=str(self.tmp / "runtime"), HOME=str(self.tmp))

    def run_verifier(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(VERIFIER), *args], env=self.env,
                              capture_output=True, text=True, timeout=300)

    def test_help(self):
        result = self.run_verifier("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--packages-only", result.stdout)
        self.assertIn("--smoke", result.stdout)

    def test_packages_only_skips_wrapper_and_system_sections(self):
        result = self.run_verifier("--packages-only")
        # The temporary runtime home has no venv, so the runtime check must fail the run.
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("FAIL runtime:", result.stdout)
        self.assertIn("Runtime: Python", result.stdout)
        self.assertIn("System-library packages (informational):", result.stdout)
        self.assertRegex(result.stdout, r"(OK|MISSING) cairosvg")
        self.assertIn("Python packages:", result.stdout)
        self.assertNotIn("Core wrappers:", result.stdout)
        self.assertNotIn("Installed distributions", result.stdout)

    def test_full_mode_fails_on_missing_wrappers(self):
        result = self.run_verifier()
        self.assertEqual(result.returncode, 1)
        self.assertIn("MISSING python-tools-python", result.stdout)

    def test_reexec_happens_once_even_if_wrapper_points_elsewhere(self):
        # This wrapper runs a Python whose prefix is not the runtime venv; without the guard
        # the verifier would exec itself through the wrapper forever.
        bin_dir = self.tmp / "runtime" / "bin"
        bin_dir.mkdir(parents=True)
        wrapper = bin_dir / "python-tools-python"
        wrapper.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n', encoding="utf-8")
        wrapper.chmod(0o755)
        env = {k: v for k, v in self.env.items() if k != verify.REEXEC_FLAG}
        result = subprocess.run([sys.executable, str(VERIFIER), "--packages-only"], env=env,
                                capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.count("Runtime: Python"), 1)
        self.assertIn("FAIL runtime:", result.stdout)


class VerifierHelperTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="item34-verify-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def _shell_runner(self, wanted_folder: str, returncode: int = 0):
        listing = (
            "Chrome Headless Shell 150.0 (playwright chromium-headless-shell v1259)\n"
            f"  Install location:    {self.tmp / 'cache' / wanted_folder}\n"
            "  Download url:        https://example.invalid/shell.zip\n\n"
            "FFmpeg (playwright ffmpeg v1013)\n"
            f"  Install location:    {self.tmp / 'cache' / 'ffmpeg-1013'}\n"
        )

        def runner(argv, **kwargs):
            self.assertEqual(argv[1:], ["-m", "playwright", "install", "--dry-run", "chromium-headless-shell"])
            return subprocess.CompletedProcess(argv, returncode, stdout=listing, stderr="")
        return runner

    def test_required_shell_path_skips_other_install_locations(self):
        listing = "FFmpeg\n  Install location:    /c/ffmpeg-1013\nShell\n  Install location:    /c/chromium_headless_shell-1259\n"
        self.assertEqual(verify.required_shell_path(listing), Path("/c/chromium_headless_shell-1259"))
        self.assertIsNone(verify.required_shell_path("no listing here"))

    def _complete(self, folder: Path) -> Path:
        folder.mkdir(parents=True)
        (folder / "INSTALLATION_COMPLETE").write_text("", encoding="utf-8")
        return folder

    def test_playwright_shell_ok_only_when_the_wanted_build_is_complete(self):
        cache = self.tmp / "cache"
        self._complete(cache / "chromium_headless_shell-1259")
        state, detail = verify.playwright_shell_status(cache, runner=self._shell_runner("chromium_headless_shell-1259"))
        self.assertEqual(state, "OK")
        self.assertTrue(detail.endswith("chromium_headless_shell-1259"))

    def test_playwright_shell_uses_the_location_playwright_reports(self):
        # The listing points at self.tmp/cache; the guessed cache folder is elsewhere and empty.
        self._complete(self.tmp / "cache" / "chromium_headless_shell-1259")
        state, detail = verify.playwright_shell_status(self.tmp / "guessed", runner=self._shell_runner("chromium_headless_shell-1259"))
        self.assertEqual(state, "OK")
        self.assertIn(str(self.tmp / "cache"), detail)

    def test_playwright_shell_stale_when_only_an_older_build_is_cached(self):
        # 2026-12-14: Playwright 1.66 wanted 1259 while the cache held 1255, and the old check said OK.
        cache = self.tmp / "cache"
        self._complete(cache / "chromium_headless_shell-1255")
        state, detail = verify.playwright_shell_status(cache, runner=self._shell_runner("chromium_headless_shell-1259"))
        self.assertEqual(state, "STALE")
        self.assertIn("chromium_headless_shell-1259", detail)
        self.assertIn("chromium_headless_shell-1255", detail)
        self.assertIn("playwright install chromium-headless-shell", detail)

    def test_playwright_shell_stale_when_the_download_did_not_finish(self):
        cache = self.tmp / "cache"
        (cache / "chromium_headless_shell-1259").mkdir(parents=True)  # no INSTALLATION_COMPLETE
        state, detail = verify.playwright_shell_status(cache, runner=self._shell_runner("chromium_headless_shell-1259"))
        self.assertEqual(state, "STALE")
        self.assertIn("INSTALLATION_COMPLETE", detail)

    def test_playwright_shell_optional_when_never_installed(self):
        state, _ = verify.playwright_shell_status(self.tmp / "missing", runner=self._shell_runner("chromium_headless_shell-1259"))
        self.assertEqual(state, "OPTIONAL")

    def test_playwright_shell_unverified_when_playwright_cannot_answer(self):
        # A failing dry-run or a changed listing must not bring the blanket OK back.
        cache = self.tmp / "cache"
        self._complete(cache / "chromium_headless_shell-1255")
        state, detail = verify.playwright_shell_status(cache, runner=self._shell_runner("x", returncode=1))
        self.assertEqual(state, "UNVERIFIED")
        self.assertIn("結束代碼 1", detail)

        def renamed(argv, **kwargs):
            return subprocess.CompletedProcess(argv, 0, stdout="Chrome Headless Shell\n  Location: /x\n", stderr="")
        state, detail = verify.playwright_shell_status(cache, runner=renamed)
        self.assertEqual(state, "UNVERIFIED")

        def broken(argv, **kwargs):
            raise OSError("no python")
        state, detail = verify.playwright_shell_status(self.tmp / "missing", runner=broken)
        self.assertEqual(state, "OPTIONAL")
        self.assertIn("問不到", detail)  # never installed stays optional, but the reason is shown

    def test_browser_cache_dir_follows_playwright_rules(self):
        home = Path("/h")
        self.assertEqual(verify.browser_cache_dir({}, "darwin", home), Path("/h/Library/Caches/ms-playwright"))
        self.assertEqual(verify.browser_cache_dir({"XDG_CACHE_HOME": "/x"}, "linux", home), Path("/x/ms-playwright"))
        self.assertEqual(verify.browser_cache_dir({}, "linux", home), Path("/h/.cache/ms-playwright"))
        self.assertEqual(verify.browser_cache_dir({"PLAYWRIGHT_BROWSERS_PATH": "/p"}, "darwin", home), Path("/p"))
        inside = verify.browser_cache_dir({"PLAYWRIGHT_BROWSERS_PATH": "0"}, "darwin", home)
        # 0 = inside the playwright package (".local-browsers-unknown" when this Python has no playwright), never ./0
        self.assertNotEqual(inside, Path("0"))
        self.assertTrue(inside.name.startswith(".local-browsers"))

    def test_parse_tesseract_languages(self):
        listing = 'List of available languages in "/opt/homebrew/share/tessdata/" (4):\nchi_sim\nchi_tra\neng\nosd\n'
        self.assertEqual(verify.parse_tesseract_languages(listing), {"chi_sim", "chi_tra", "eng", "osd"})

    def test_prepare_refuses_folder_it_did_not_create(self):
        foreign = self.tmp / "latest"
        foreign.mkdir()
        (foreign / "report.docx").write_text("user file", encoding="utf-8")
        with self.assertRaises(verify.SmokeFolderConflict):
            verify.prepare_smoke_folder(self.tmp)
        self.assertEqual((foreign / "report.docx").read_text(encoding="utf-8"), "user file")

    def test_prepare_refuses_foreign_result_json(self):
        foreign = self.tmp / "latest"
        foreign.mkdir()
        (foreign / "result.json").write_text(json.dumps({"ok": True}), encoding="utf-8")
        with self.assertRaises(verify.SmokeFolderConflict):
            verify.prepare_smoke_folder(self.tmp)
        self.assertTrue((foreign / "result.json").is_file())

    def test_prepare_refuses_symlink_and_file(self):
        target = self.tmp / "elsewhere"
        target.mkdir()
        (self.tmp / "latest").symlink_to(target)
        with self.assertRaises(verify.SmokeFolderConflict):
            verify.prepare_smoke_folder(self.tmp)
        (self.tmp / "latest").unlink()
        (self.tmp / "latest").write_text("x", encoding="utf-8")
        with self.assertRaises(verify.SmokeFolderConflict):
            verify.prepare_smoke_folder(self.tmp)

    def test_prepare_replaces_its_own_earlier_result(self):
        first = verify.prepare_smoke_folder(self.tmp)
        (first / "chart.png").write_bytes(b"old")
        second = verify.prepare_smoke_folder(self.tmp)
        self.assertEqual(first, second)
        self.assertFalse((second / "chart.png").exists())
        self.assertTrue((second / verify.SMOKE_MARKER).is_file())

    def test_prepare_replaces_legacy_result(self):
        legacy = self.tmp / "latest"
        legacy.mkdir()
        (legacy / "result.json").write_text(json.dumps({"scope": verify.LEGACY_SMOKE_SCOPE}), encoding="utf-8")
        (legacy / "qr.png").write_bytes(b"old")
        fresh = verify.prepare_smoke_folder(self.tmp)
        self.assertFalse((fresh / "qr.png").exists())

    def _script(self, name: str, body: str) -> Path:
        path = self.tmp / name
        path.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        path.chmod(0o755)
        return path

    def test_wrapper_status_runs_the_wrapper(self):
        healthy = self._script("edge-tts", 'echo "edge-tts 9.9"')
        dangling = self._script("markitdown", 'exec "/nonexistent/bin/markitdown" "$@"')
        ffmpeg = self._script("ffmpeg", '[ "$1" = -version ] && echo "ffmpeg version x" && exit 0\nexit 1')
        self.assertEqual(verify.wrapper_status(healthy)[0], "OK")
        state, detail = verify.wrapper_status(dangling)
        self.assertEqual(state, "BROKEN")
        # macOS /bin/sh reports a missing exec target as 126, other shells as 127.
        self.assertRegex(detail, "結束代碼 12[67]")
        self.assertEqual(verify.wrapper_status(ffmpeg)[0], "OK")
        self.assertEqual(verify.wrapper_status(self.tmp / "absent")[0], "MISSING")

    def test_runtime_mismatch(self):
        venv = self.tmp / "teaching-file-tools" / ".venv"
        self.assertIn("不存在", verify.runtime_mismatch(venv))
        venv.mkdir(parents=True)
        self.assertIn("指向別的 Python", verify.runtime_mismatch(venv))
        with mock.patch.object(sys, "prefix", str(venv)):
            self.assertEqual(verify.runtime_mismatch(venv), "")

    def test_tesseract_without_chi_tra_fails(self):
        tess = self._script("tesseract", 'echo "List of available languages (2):"; echo eng; echo osd')
        ok, text = verify.tesseract_language_status(str(tess))
        self.assertFalse(ok)
        self.assertIn("chi_tra", text)

    def test_full_mode_counts_missing_system_tools_and_broken_wrappers(self):
        env = {"PYTHON_TOOLS_HOME": str(self.tmp / "runtime"), "HOME": str(self.tmp)}
        tools = {name: f"/fake/{name}" for name in verify.REQUIRED_SYSTEM_TOOLS}

        def run(which, wrapper_state):
            with mock.patch.dict(os.environ, env), \
                    mock.patch.object(verify, "IMPORTS", []), \
                    mock.patch.object(verify, "runtime_mismatch", return_value=""), \
                    mock.patch.object(verify, "wrapper_status", return_value=(wrapper_state, "-")), \
                    mock.patch.object(verify, "tesseract_language_status", return_value=(True, "OK")), \
                    mock.patch.object(verify, "cairosvg_status", return_value="OK"), \
                    mock.patch.object(verify.shutil, "which", side_effect=which), \
                    mock.patch.object(sys, "argv", ["verify_python_tools.py"]), \
                    mock.patch("builtins.print"):
                return verify.main()

        self.assertEqual(run(lambda name: tools.get(name), "OK"), 0)
        self.assertEqual(run(lambda name: None if name == "tesseract" else tools.get(name), "OK"), 1)
        self.assertEqual(run(lambda name: tools.get(name), "BROKEN"), 1)

    def test_main_returns_1_when_smoke_reports_failure(self):
        env = {"PYTHON_TOOLS_HOME": str(self.tmp / "runtime")}
        failing = {"ok": False, "failures": ["document.docx：MarkItDown 回讀失敗 X"]}
        passing = {"ok": True, "failures": []}
        for smoke_result, expected in ((failing, 1), (passing, 0)):
            with self.subTest(ok=smoke_result["ok"]), mock.patch.dict(os.environ, env), \
                    mock.patch.object(verify, "IMPORTS", []), \
                    mock.patch.object(verify, "runtime_mismatch", return_value=""), \
                    mock.patch.object(verify, "run_smoke_test", return_value=smoke_result), \
                    mock.patch.object(sys, "argv", ["verify_python_tools.py", "--packages-only", "--smoke", "--out", str(self.tmp)]), \
                    mock.patch("builtins.print"):
                self.assertEqual(verify.main(), expected)


class _Text:
    def __init__(self, text):
        self.text_content = text


class FakeConverter:
    def __init__(self, broken=(), blank=()):
        self.broken = broken
        self.blank = blank

    def convert(self, path):
        suffix = Path(path).suffix
        if suffix in self.broken:
            raise RuntimeError("File conversion failed after 1 attempts:\n - converter threw ValueError: boom")
        if suffix in self.blank:
            return _Text("nothing useful")
        return _Text("# Agent smoke test 4826\n")


@unittest.skipUnless(have_document_packages(), "document packages missing; run with python-tools-python")
class SmokeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="item34-smoke-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_all_formats_pass_and_pdf_is_rendered(self):
        result = verify.run_smoke_test(self.tmp, converter_factory=FakeConverter)
        self.assertTrue(result["ok"], result["failures"])
        self.assertEqual(result["pdf"]["pypdf_pages"], 1)
        self.assertEqual(result["pdf"]["rendered_page"], "pdf-page-1.png")
        self.assertEqual(set(result["images"]), {"chart.png", "qr.png", "pdf-page-1.png"})
        folder = Path(result["directory"])
        for name in verify.READBACK_FILES:
            self.assertTrue((folder / name).stat().st_size > 0)
            self.assertTrue((folder / (name + ".md")).is_file())
        saved = json.loads((folder / "result.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["generator"], verify.SMOKE_GENERATOR)

    def test_every_broken_format_is_reported(self):
        result = verify.run_smoke_test(self.tmp, converter_factory=lambda: FakeConverter(broken=(".docx",), blank=(".xlsx",)))
        self.assertFalse(result["ok"])
        by_file = {entry["file"]: entry for entry in result["documents"]}
        self.assertFalse(by_file["document.docx"]["readback"])
        self.assertIn("boom", by_file["document.docx"]["error"])
        self.assertFalse(by_file["workbook.xlsx"]["readback"])
        self.assertTrue(by_file["presentation.pptx"]["readback"])
        self.assertTrue(by_file["document.pdf"]["readback"])
        self.assertEqual(len(result["failures"]), 2)
        saved = json.loads((Path(result["directory"]) / "result.json").read_text(encoding="utf-8"))
        self.assertFalse(saved["ok"])


if __name__ == "__main__":
    unittest.main()
