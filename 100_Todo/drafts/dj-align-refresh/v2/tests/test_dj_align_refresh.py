import contextlib
import io
import json
import os
import struct
import sys
import tempfile
import time
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import dj_align_refresh as tool


def write_wav(path: Path, seconds: float, rate: int = 8000) -> None:
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(b"\0\0" * int(seconds * rate))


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
        # open was re-recorded and re-aligned; verdict still carries a 0.4 s pause made from its 1.2 s original take
        self.new = {"open": [["新", 0.1, 0.4], ["開場", 0.5, 1.1]], "verdict": [["我", 0.0, 0.2], ["不答", 1.0, 1.4]]}
        self.old = {"open": [["新", 0.2, 0.45], ["開場", 0.6, 1.3]], "verdict": [["我", 0.0, 0.2], ["不答", 0.6, 1.0]]}
        self.write("dj_align.json", self.new)
        self.write("dj_align_orig.json", self.old)
        write_wav(self.voice / "dj_open.wav", 1.3)
        write_wav(self.voice / "dj_verdict.wav", 1.6)
        write_wav(self.voice / "dj_verdict_orig.wav", 1.2)
        self.now = time.time()
        for name in ("dj_open.wav", "dj_verdict.wav", "dj_verdict_orig.wav"):
            os.utime(self.voice / name, (self.now - 300, self.now - 300))
        os.utime(self.voice / "dj_align.json", (self.now - 30, self.now - 30))  # dj_align.py ran after the re-record

    def write(self, name, data):
        (self.voice / name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def run_tool(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = tool.main([str(self.film), *args])
        return code, out.getvalue()

    def orig(self):
        return json.loads((self.voice / "dj_align_orig.json").read_text(encoding="utf-8"))

    def test_only_the_named_lines_get_new_times(self):
        code, out = self.run_tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.orig(), {"open": self.new["open"], "verdict": self.old["verdict"]})
        self.assertEqual(len(list(self.voice.glob("dj_align_orig.json.bak-*"))), 1)
        self.assertIn("dj_pause.py", out)
        self.assertFalse((self.voice / "dj_align_orig.json.tmp").exists())

    def test_a_later_pause_on_another_line_keeps_the_new_times(self):
        self.assertEqual(self.run_tool("open")[0], 0)
        upstream_pause(self.voice, "verdict", 0.6, 0.4)
        after = json.loads((self.voice / "dj_align.json").read_text(encoding="utf-8"))
        self.assertEqual(after["open"], self.new["open"])
        self.assertEqual(after["verdict"], self.new["verdict"])

    def test_forgetting_dj_align_is_caught_from_the_times(self):
        self.write("dj_align.json", {**self.new, "open": self.old["open"]})  # re-recorded, never re-aligned
        code, out = self.run_tool("open")
        self.assertEqual(code, 2)
        self.assertIn("還是舊聲音的", out)
        # re-recorded, then a pause on another line rewrote dj_align.json (new file time, old times for open)
        self.write("dj_align.json", self.new)
        upstream_pause(self.voice, "verdict", 0.6, 0.4)
        self.write("dj_align.json", {**json.loads((self.voice / "dj_align.json").read_text(encoding="utf-8")), "open": self.old["open"]})
        self.assertEqual(self.run_tool("open")[0], 2)
        # a paused line re-recorded but not re-aligned: same words, times only moved later
        self.write("dj_align.json", {**self.new, "open": [["新", 0.2, 0.45], ["開場", 0.9, 1.6]]})
        code, out = self.run_tool("open")
        self.assertEqual(code, 2)
        self.assertEqual(self.orig(), self.old)
        code, out = self.run_tool("open", "--aligned")
        self.assertEqual(code, 0)
        self.assertEqual(self.orig()["open"], [["新", 0.2, 0.45], ["開場", 0.9, 1.6]])

    def test_re_aligned_paused_line_re_recorded_without_dj_align_is_caught(self):
        # verdict had its pause, then dj_align.py ran again on the paused take (not a plain shift of the old times)
        self.write("dj_align.json", {**self.new, "verdict": [["我", 0.0, 0.21], ["不答", 1.02, 1.4]]})
        os.utime(self.voice / "dj_align.json", (self.now - 600, self.now - 600))
        (self.voice / "dj_verdict_orig.wav").unlink()  # cleared for the re-record
        write_wav(self.voice / "dj_verdict.wav", 1.5)  # the new take; dj_align.py was not run again
        code, out = self.run_tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("不比 dj_verdict.wav 新", out)
        self.assertEqual(self.orig(), self.old)

    def test_a_refreshed_line_given_a_pause_is_not_mistaken_for_an_old_original(self):
        self.assertEqual(self.run_tool("open")[0], 0)
        (self.voice / "dj_open_orig.wav").write_bytes((self.voice / "dj_open.wav").read_bytes())  # what dj_pause.py copies
        upstream_pause(self.voice, "open", 0.5, 0.3)
        code, out = self.run_tool("open")
        self.assertEqual(code, 0)
        self.assertIn("不用再更新", out)
        self.assertEqual(self.orig()["open"], self.new["open"])

    def test_dj_prefix_and_repeats_are_accepted(self):
        self.assertEqual(self.run_tool("dj_open", "open")[0], 0)
        self.assertEqual(self.orig()["open"], self.new["open"])

    def test_old_pause_original_must_be_cleared_first(self):
        code, out = self.run_tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("dj_verdict_orig.wav", out)
        self.assertIn("清掉後再跑一次這個工具就好", out)
        self.assertEqual(self.orig(), self.old)

    def test_without_an_original_the_file_times_decide(self):
        (self.voice / "dj_verdict_orig.wav").unlink()
        (self.voice / "dj_align_orig.json").unlink()
        now = time.time()
        os.utime(self.voice / "dj_open.wav", (now - 300, now - 300))
        for gap in (-3600, 0, 1):  # older, or unpacked from a Colab zip together with the line
            with self.subTest(gap=gap):
                os.utime(self.voice / "dj_align.json", (now - 300 + gap, now - 300 + gap))
                code, out = self.run_tool("open")
                self.assertEqual(code, 2)
                self.assertIn("重跑 dj_align.py", out)
        os.utime(self.voice / "dj_align.json", (now - 30, now - 30))
        code, out = self.run_tool("open")
        self.assertEqual(code, 0)
        self.assertIn("還沒插過停頓", out)
        self.assertFalse((self.voice / "dj_align_orig.json").exists())
        self.assertEqual(self.run_tool("opne")[0], 2)  # a typo is not "nothing to do"
        for name in ("dj_open.wav", "dj_align.json"):  # a Colab round trip stamps both with the same time
            os.utime(self.voice / name, (now, now))
        code, out = self.run_tool("open")
        self.assertEqual(code, 0)
        self.assertIn("不用再更新", out)

    def test_original_cleared_by_the_old_note_is_caught(self):
        (self.voice / "dj_align_orig.json").unlink()
        code, out = self.run_tool("open")
        self.assertEqual(code, 2)
        self.assertIn("dj_verdict_orig.wav", out)
        self.assertIn("全部重插", out)
        # rebuilt after the old note: verdict's entry holds paused times, longer than its untouched take
        self.write("dj_align_orig.json", {**self.old, "verdict": self.new["verdict"]})
        write_wav(self.voice / "dj_verdict_orig.wav", 1.1)
        code, out = self.run_tool("open")
        self.assertEqual(code, 2)
        self.assertIn("插過停頓的時間", out)

    def test_wav_length_reader(self):
        write_wav(self.voice / "a.wav", 1.5)
        self.assertAlmostEqual(tool.wav_seconds(self.voice / "a.wav"), 1.5, places=3)
        floats = self.voice / "f.wav"
        data = b"\0" * (8 * 24000)  # float32 stereo at 24 kHz, one second
        fmt = struct.pack("<HHIIHH", 3, 2, 24000, 24000 * 8, 8, 32)
        floats.write_bytes(b"RIFF" + struct.pack("<I", 4 + 8 + len(fmt) + 8 + len(data)) + b"WAVE"
                           + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(data)) + data)
        self.assertAlmostEqual(tool.wav_seconds(floats), 1.0, places=3)
        (self.voice / "x.wav").write_bytes(b"not a wav")
        self.assertIsNone(tool.wav_seconds(self.voice / "x.wav"))

    def test_dry_run_writes_nothing(self):
        code, out = self.run_tool("open", "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("試跑", out)
        self.assertEqual(self.orig(), self.old)
        self.assertEqual(list(self.voice.glob("*.bak-*")), [])

    def test_nothing_to_do_when_already_refreshed(self):
        self.run_tool("open")
        self.assertTrue((self.voice / tool.LEDGER).is_file())
        code, out = self.run_tool("open")
        self.assertEqual(code, 0)
        self.assertIn("不用再更新", out)
        write_wav(self.voice / "dj_open.wav", 1.25)  # re-recorded once more, not re-aligned this time
        code, out = self.run_tool("open")
        self.assertEqual(code, 2)
        self.assertIn("還是舊聲音的", out)

    def test_unknown_or_unaligned_lines_stop(self):
        self.assertEqual(self.run_tool("nope")[0], 2)
        self.write("dj_align.json", {"verdict": []})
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
