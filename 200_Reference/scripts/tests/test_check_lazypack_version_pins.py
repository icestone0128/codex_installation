"""Tests for check-lazypack-version-pins.py (run: python3 -m unittest discover -s 200_Reference/scripts/tests)."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "check-lazypack-version-pins.py"
_spec = importlib.util.spec_from_file_location("check_lazypack_version_pins", SCRIPT)
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def run_scan(lines: list[str], show_allowed: bool = False) -> tuple[int, str]:
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "sample.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = mod.scan(Path(tmp), show_allowed)
    return code, out.getvalue()


class NpmFetchCommands(unittest.TestCase):
    def test_pinned_fetch_and_install_commands_are_flagged(self):
        for line in ("npm pack three@0.149.0", "npm exec cowsay@1.5.0", "npm create vite@5",
                     "npm init playwright@1.2.0", "bun add left-pad@1.3.0", "npm install foo@2",
                     "npx @scope/tool@3.1 --help", "pnpm dlx tool@1.0.0",
                     # 2026-12-19 review: forms the first version missed
                     "npm exec --package=foo@1.2.3 bar", "npx --package=foo@1.2.3 bar", "npm x foo@1.2.3",
                     "npm add foo@1.2.3", "yarn global add foo@1.2.3", "bun install foo@1.2.3",
                     "npm i foo@v1.2.3", "npm info foo@1.2.3", "bun x foo@1.2.3",
                     "corepack prepare pnpm@9.1.0 --activate", "yarn up foo@1.2.3", "pnpm up foo@1.2.3"):
            with self.subTest(line=line):
                code, out = run_scan([line])
                self.assertEqual(code, 1, out)
                self.assertIn("PIN     npm-pin", out)
        code, out = run_scan(["yarn set version 4.1.0"])
        self.assertEqual(code, 1, out)
        self.assertEqual(run_scan(["yarn set version stable"])[0], 0)

    def test_latest_or_unpinned_commands_pass(self):
        for line in ("npm pack @fontsource/inter@latest", "npm install foo", "npm pack katex@latest",
                     "npx hyperframes@latest init", "bun add left-pad", "npm view three version",
                     "npm init -y", "npm create vite@latest", "npm pack ./dist", "npm exec --package=foo@latest bar"):
            with self.subTest(line=line):
                code, out = run_scan([line])
                self.assertEqual(code, 0, out)


class CompatibilityCeiling(unittest.TestCase):
    REASON = "這是刻意保留的相容上限（理由：r161 起拿掉傳統 script 版）"

    def test_ceiling_with_its_reason_nearby_is_allowed(self):
        for lines in (["npm pack three@0.149.0          # r149，相容上限，理由見下一句", "", self.REASON],
                      ["npm pack three@0.149.0  # compatibility ceiling: the global build was removed in r161"],
                      [self.REASON, "curl -LO https://x/releases/download/v1.2.3/x.tgz  # 相容上限"]):
            with self.subTest(lines=lines):
                code, out = run_scan(lines, show_allowed=True)
                self.assertEqual(code, 0, out)
                self.assertIn("ALLOWED", out)

    def test_ceiling_without_a_stated_reason_is_still_a_pin(self):
        code, out = run_scan(["npm install foo@1.2.0 --save  # 相容上限"])
        self.assertEqual(code, 1, out)
        # re-verification 2026-12-19: a nearby date or a bare "removed in" is not a stated release
        for nearby in ("2026-12-16 起不再詢問", "the old flag was removed in the docs", "12-16 起拿掉舊說明"):
            with self.subTest(nearby=nearby):
                code, out = run_scan([nearby, "npm pack three@0.149.0  # 相容上限"])
                self.assertEqual(code, 1, out)

    def test_ceiling_marker_does_not_cover_other_rules(self):
        """2026-12-19 review: the marker used to wave through every rule on the line."""
        for line in ("pip install requests==2.31.0  # 相容上限，r3 起拿掉",
                     "uv tool install foo==1.2.3  # compatibility ceiling, dropped in 2.0",
                     "本機已安裝 v1.2.3（相容上限，r9 起拿掉）",
                     'FOO_VERSION="${FOO_VERSION:-1.2.3}"  # compatibility ceiling, removed in 2.0'):
            with self.subTest(line=line):
                code, out = run_scan([line])
                self.assertEqual(code, 1, out)

    def test_ceiling_on_another_line_does_not_cover_the_pin(self):
        code, out = run_scan(["相容上限，理由見下一行", "npm pack three@0.149.0"])
        self.assertEqual(code, 1, out)


class OtherRulesStillWork(unittest.TestCase):
    def test_pip_pin_and_python_ceiling(self):
        self.assertEqual(run_scan(["pip install requests==2.31.0"])[0], 1)
        self.assertEqual(run_scan(["uv tool install --python 3.12 somepkg"])[0], 0)

    def test_published_lazypack_has_no_pins(self):
        if not mod.DEFAULT_ROOT.is_dir():
            self.skipTest("LazyPack folder not present")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = mod.scan(mod.DEFAULT_ROOT, False)
        self.assertEqual(code, 0, out.getvalue()[-2000:])


class FixturesAndAddressedAssets(unittest.TestCase):
    """2026-12-20: test fixtures inside embedded test files and content-addressed asset digests."""

    H = "b9490c0153757e82b8b5d96b18bac3622a6a3e8fcdb3bd2192f0e31aa8421c2f"

    def embed(self, path: str, body: list[str]) -> list[str]:
        return [f'cat > "{{{{SYNC_ROOT}}}}/skills/demo/{path}" <<\'DEMO_END_1\''] + body + ["DEMO_END_1"]

    def test_versions_inside_an_embedded_test_file_are_fixtures(self):
        for path in ("scripts/claude.test.mjs", "tests/test_cli.py", "scripts/test_build.py", "a/b.spec.ts"):
            with self.subTest(path=path):
                code, out = run_scan(self.embed(path, ['preview: "npx --yes hyperframes@9.8.7 preview",']))
                self.assertEqual(code, 0, out)

    def test_the_same_line_outside_a_test_file_is_still_a_pin(self):
        code, out = run_scan(self.embed("scripts/build.mjs", ['preview: "npx --yes hyperframes@9.8.7 preview",']))
        self.assertEqual(code, 1, out)
        code, out = run_scan(['npx --yes hyperframes@9.8.7 preview'])
        self.assertEqual(code, 1, out)

    def test_the_exception_ends_with_the_embedded_file(self):
        lines = self.embed("scripts/a.test.mjs", ["ok"]) + ["npx --yes hyperframes@9.8.7 preview"]
        self.assertEqual(run_scan(lines)[0], 1)

    def test_helpers_in_a_tests_folder_get_no_pass(self):
        for path, line in (("tests/install_tools.sh", "npm install -g foo@1.2.3"),
                           ("tests/conftest.py", "pip install bar==2.0.1")):
            with self.subTest(path=path):
                self.assertEqual(run_scan(self.embed(path, [line]))[0], 1)

    def test_a_scan_root_under_a_tests_folder_still_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tests" / "lp"
            root.mkdir(parents=True)
            (root / "sample.md").write_text("npm install -g foo@1.2.3\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(mod.scan(root, False), 1)

    def test_an_altered_end_line_is_reported(self):
        lines = [f'cat > "{{{{SYNC_ROOT}}}}/skills/demo/scripts/a.test.mjs" <<\'DEMO_END_2\'', "ok", "DEMO_END_2 ",
                 "npx --yes hyperframes@9.8.7 preview"]
        code, out = run_scan(lines)
        self.assertEqual(code, 1, out)
        self.assertIn("unclosed-embed", out)  # the whole check fails, so nothing after it can slip through

    def test_heredocs_inside_an_embedded_file_do_not_end_it(self):
        # the fixture after the inner heredocs still belongs to the test file, so it must not be flagged
        inner = [f'cat > "$tmp/x.sh" <<\'INNER\'', "echo hi", "INNER", 'cat > "/tmp/y" <<\'Y_2\'', "Y_2",
                 "npx --yes hyperframes@9.8.7 render"]
        self.assertEqual(run_scan(self.embed("scripts/wrapper.test.mjs", inner))[0], 0)
        # and an inner heredoc in an ordinary file does not hide a pin after it
        self.assertEqual(run_scan(self.embed("scripts/build.sh", inner))[0], 1)

    def test_a_url_that_goes_past_the_asset_name_gets_no_pass(self):
        lines = ['  "url": "https://dl.example.com/' + self.H + '.png/../install.sh",',
                 '  "sha256": "' + self.H + '",']
        self.assertEqual(run_scan(lines)[0], 1)
        ok = ['  "url": "https://dl.example.com/' + self.H + '.mp3?dl=1",', '  "sha256": "' + self.H + '",']
        self.assertEqual(run_scan(ok)[0], 0)

    def test_digests_naming_archives_or_scripts_get_no_pass(self):
        for ext in ("tgz", "tar.gz", "sh", "zip", "exe"):
            with self.subTest(ext=ext):
                lines = ['  "url": "https://dl.example.com/' + self.H + '.' + ext + '",',
                         '  "sha256": "' + self.H + '",']
                self.assertEqual(run_scan(lines)[0], 1)

    def test_content_addressed_digest_passes(self):
        lines = ['  "url": "https://static.example.com/assets/' + self.H + '.webp",',
                 '  "sha256": "' + self.H + '",']
        self.assertEqual(run_scan(lines)[0], 0)

    def test_a_digest_without_its_addressed_url_is_still_a_pin(self):
        other = "0" * 64
        for lines in (['sha256="' + self.H + '"'],
                      ['url="https://example.com/dl/tool.tar.gz"', 'sha256="' + self.H + '"'],
                      ['url="https://example.com/' + other + '.webp"', 'sha256="' + self.H + '"']):
            with self.subTest(lines=lines):
                self.assertEqual(run_scan(lines)[0], 1, lines)


if __name__ == "__main__":
    unittest.main()
