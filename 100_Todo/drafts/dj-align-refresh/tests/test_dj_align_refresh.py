import contextlib
import io
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import dj_align_refresh as tool


def upstream_pause(voice: Path, key: str, after: float, sec: float) -> None:
    """What upstream dj_pause.py does to the two JSON files (audio left out): copy once, cut from the copy, write all back."""
    align, orig = voice / "dj_align.json", voice / "dj_align_orig.json"
    if not orig.exists():
        orig.write_bytes(align.read_bytes())
    data = json.loads(orig.read_text(encoding="utf-8"))
    data[key] = [[w, round(s + (sec if s >= after - .02 else 0), 2), round(e + (sec if s >= after - .02 else 0), 2)]
                 for w, s, e in data[key]]
    align.write_text(json.dumps(data, ensure_ascii=False, indent=0), encoding="utf-8")


class RefreshTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.film = Path(temporary.name) / "pipeline" / "b"
        self.voice = self.film / "out" / "voice" / "ming"
        self.voice.mkdir(parents=True)
        (self.film / "battle.json").write_text("{}", encoding="utf-8")
        # open was re-recorded and re-aligned; verdict still carries a pause made from its original take
        self.new = {"open": [["新", 0.1, 0.4]], "verdict": [["我", 0.0, 0.2], ["不答", 1.0, 1.4]]}
        self.old = {"open": [["舊", 0.5, 0.9]], "verdict": [["我", 0.0, 0.2], ["不答", 0.6, 1.0]]}
        (self.voice / "dj_align.json").write_text(json.dumps(self.new, ensure_ascii=False), encoding="utf-8")
        (self.voice / "dj_align_orig.json").write_text(json.dumps(self.old, ensure_ascii=False), encoding="utf-8")
        for name in ("dj_open.wav", "dj_verdict.wav", "dj_verdict_orig.wav"):
            (self.voice / name).write_bytes(b"x")
        self.now = time.time()
        for name in ("dj_open.wav", "dj_verdict.wav", "dj_verdict_orig.wav"):
            os.utime(self.voice / name, (self.now - 300, self.now - 300))
        os.utime(self.voice / "dj_align.json", (self.now - 30, self.now - 30))  # dj_align.py ran after the re-record

    def run_tool(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = tool.main([str(self.film), *args])
        return code, out.getvalue()

    def orig(self):
        return json.loads((self.voice / "dj_align_orig.json").read_text(encoding="utf-8"))

    def test_only_the_named_lines_get_new_times(self):
        code, out = self.run_tool("open")
        self.assertEqual(code, 0)
        self.assertEqual(self.orig(), {"open": self.new["open"], "verdict": self.old["verdict"]})
        self.assertEqual(len(list(self.voice.glob("dj_align_orig.json.bak-*"))), 1)
        self.assertIn("dj_pause.py", out)
        self.assertIn("dj_align.py", out)
        self.assertFalse((self.voice / "dj_align_orig.json.tmp").exists())

    def test_a_later_pause_on_another_line_keeps_the_new_times(self):
        upstream_pause(self.voice, "verdict", 1.0, 0.5)  # without the tool: open goes back to its old take's times
        self.assertEqual(json.loads((self.voice / "dj_align.json").read_text(encoding="utf-8"))["open"], self.old["open"])
        (self.voice / "dj_align.json").write_text(json.dumps(self.new, ensure_ascii=False), encoding="utf-8")
        os.utime(self.voice / "dj_align.json", (self.now - 30, self.now - 30))
        self.assertEqual(self.run_tool("open")[0], 0)
        upstream_pause(self.voice, "verdict", 1.0, 0.5)
        after = json.loads((self.voice / "dj_align.json").read_text(encoding="utf-8"))
        self.assertEqual(after["open"], self.new["open"])
        self.assertEqual(after["verdict"], [["我", 0.0, 0.2], ["不答", 0.6, 1.0]])  # cut from the original take, no shift at 1.0

    def test_dj_prefix_and_repeats_are_accepted(self):
        self.assertEqual(self.run_tool("dj_open", "open")[0], 0)
        self.assertEqual(self.orig()["open"], self.new["open"])

    def test_old_pause_original_must_be_cleared_first(self):
        code, out = self.run_tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("dj_verdict_orig.wav", out)
        self.assertEqual(self.orig(), self.old)

    def test_alignment_not_clearly_newer_than_the_new_line_is_refused(self):
        for gap in (-3600, 0, 1):  # older, or unpacked from a Colab zip together with the line
            with self.subTest(gap=gap):
                os.utime(self.voice / "dj_align.json", (self.now - 300 + gap, self.now - 300 + gap))
                code, out = self.run_tool("open")
                self.assertEqual(code, 2)
                self.assertIn("重跑 dj_align.py", out)
                self.assertEqual(self.orig(), self.old)
        os.utime(self.voice / "dj_align.json", (self.now - 290, self.now - 290))
        self.assertEqual(self.run_tool("open")[0], 0)

    def test_dry_run_writes_nothing(self):
        code, out = self.run_tool("open", "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("試跑", out)
        self.assertEqual(self.orig(), self.old)
        self.assertEqual(list(self.voice.glob("*.bak-*")), [])

    def test_nothing_to_do_without_an_original_or_a_change(self):
        self.run_tool("open")
        code, out = self.run_tool("open")
        self.assertEqual(code, 0)
        self.assertIn("不用更新", out)
        (self.voice / "dj_verdict_orig.wav").unlink()
        (self.voice / "dj_align_orig.json").unlink()
        code, out = self.run_tool("open")
        self.assertEqual(code, 0)
        self.assertFalse((self.voice / "dj_align_orig.json").exists())

    def test_cleared_original_with_paused_lines_left_stops_with_the_way_back(self):
        (self.voice / "dj_align_orig.json").unlink()
        code, out = self.run_tool("open")
        self.assertEqual(code, 2)
        self.assertIn("dj_verdict_orig.wav", out)
        self.assertIn("全部重插", out)

    def test_unknown_or_unaligned_lines_stop(self):
        self.assertEqual(self.run_tool("nope")[0], 2)
        (self.voice / "dj_align.json").write_text(json.dumps({"verdict": []}), encoding="utf-8")
        code, out = self.run_tool("open")
        self.assertEqual(code, 2)
        self.assertIn("dj_align.json 裡沒有 open", out)
        (self.voice / "dj_align.json").unlink()
        self.assertEqual(self.run_tool("open")[0], 2)

    def test_not_a_battle_film_missing_folder_or_bad_usage(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(tool.main([str(self.film)]), 2)
            self.assertEqual(tool.main([str(self.film), "--force", "open"]), 2)
            self.assertEqual(tool.main([str(self.film / "nope"), "open"]), 2)
        self.assertIn("相對路徑以目前目錄為準", out.getvalue())
        (self.film / "battle.json").unlink()
        self.assertEqual(self.run_tool("open")[0], 2)

    def test_broken_json_stops_without_writing(self):
        (self.voice / "dj_align_orig.json").write_text("[]", encoding="utf-8")
        code, out = self.run_tool("open")
        self.assertEqual(code, 2)
        self.assertIn("格式不對", out)
        self.assertEqual(list(self.voice.glob("*.bak-*")), [])


if __name__ == "__main__":
    unittest.main()
