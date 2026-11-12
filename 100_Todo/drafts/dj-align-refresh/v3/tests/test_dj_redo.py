import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import dj_redo as tool

# Stand-ins for the upstream battle template's scripts. A "recording" is a JSON file holding the true time of every word,
# so a test can tell whether an alignment matches the sound and whether a pause was cut at the end of a word.
# Like upstream: make_battle.py dj records only lines without a dj_<key>.wav and reuses candidates already on disk;
# dj_pause.py copies the original and dj_align_orig.json once, cuts from them, and fails when a word is not in the line.
FAKE_MAKE_BATTLE = r'''
import json, os, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
M = HERE / "out" / "voice" / "ming"
M.mkdir(parents=True, exist_ok=True)
assert sys.argv[1:] == ["dj"], sys.argv
lines = json.loads((HERE / "battle.json").read_text(encoding="utf-8"))["dj"]["lines"]
counter = HERE / "takes.json"
takes = json.loads(counter.read_text()) if counter.exists() else {}
picks = json.loads((M / "asr_picks.json").read_text()) if (M / "asr_picks.json").exists() else {}
fail, bad = set(os.environ.get("FAKE_FAIL", "").split()), []
words = lambda key, take: [[f"{key}{i}", round(0.6 * i + 0.01 * take, 2), round(0.6 * i + 0.3 + 0.03 * take, 2)] for i in range(3)]
for key in lines:
    w = M / f"dj_{key}.wav"
    if w.exists():
        continue
    old = [int(m.group(1)) for p in (M / "cand").glob(f"dj_{key}_s*.wav") for m in [re.fullmatch(rf"dj_{key}_s(\d+)", p.stem)] if m]
    if old:
        take = max(old)  # an existing candidate is picked again instead of recording a new take
    else:
        takes[key] = take = takes.get(key, 0) + 1
        (M / "cand").mkdir(exist_ok=True)
        (M / "cand" / f"dj_{key}_s{take}.wav").write_text("candidate", encoding="utf-8")
    w.write_text(json.dumps({"take": take, "words": words(key, take)}), encoding="utf-8")
    picks[f"dj_{key}"] = {"needs_review": key in fail}
    if key in fail:
        bad.append(key)
counter.write_text(json.dumps(takes))
(M / "asr_picks.json").write_text(json.dumps(picks))
if bad and os.environ.get("ALLOW_REVIEW") != "1":
    sys.exit("ASR did not pass: " + " ".join(bad))
'''
FAKE_DJ_ALIGN = r'''
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
M = HERE / "out" / "voice" / "ming"
lines = json.loads((HERE / "battle.json").read_text(encoding="utf-8"))["dj"]["lines"]
out = {k: json.loads((M / f"dj_{k}.wav").read_text(encoding="utf-8"))["words"] for k in lines}
(M / "dj_align.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
'''
FAKE_DJ_PAUSE = r'''
import json, shutil, sys
from pathlib import Path
M = Path(__file__).resolve().parent / "out" / "voice" / "ming"
KEY = sys.argv[1]
AFTER = {a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[2:]}
src, orig = M / f"dj_{KEY}.wav", M / f"dj_{KEY}_orig.wav"
if not orig.exists():
    shutil.copy(src, orig)
al_p, al_o = M / "dj_align.json", M / "dj_align_orig.json"
if not al_o.exists():
    shutil.copy(al_p, al_o)
al = json.loads(al_o.read_text(encoding="utf-8"))
names = [w[0] for w in al[KEY]]
missing = [a for a in AFTER if a not in names]
if missing:
    sys.exit(f"ValueError: substring not found: {missing}")
cuts = sorted((w[2], AFTER[w[0]]) for w in al[KEY] if w[0] in AFTER)  # cut times come from dj_align_orig.json
real = json.loads(orig.read_text(encoding="utf-8"))["words"]          # the sound comes from the untouched take
ok = all(any(abs(t - r[2]) <= 0.02 for r in real) for t, _ in cuts)
shift = lambda s: sum(sec for t, sec in cuts if s >= t - .02)
src.write_text(json.dumps({"words": [[w, round(s + shift(s), 2), round(e + shift(s), 2)] for w, s, e in real], "cuts_ok": ok}),
               encoding="utf-8")
al[KEY] = [[w, round(s + shift(s), 2), round(e + shift(s), 2)] for w, s, e in al[KEY]]
al_p.write_text(json.dumps(al, ensure_ascii=False, indent=0), encoding="utf-8")
'''


class DjRedoTests(unittest.TestCase):
    LINES = {"open": "開場", "verdict": "定論", "end": "收尾"}

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.film = Path(temporary.name) / "pipeline" / "b"
        self.film.mkdir(parents=True)
        self.voice = self.film / "out" / "voice" / "ming"
        (self.film / "battle.json").write_text(json.dumps({"dj": {"lines": self.LINES}}), encoding="utf-8")
        for name, body in (("make_battle.py", FAKE_MAKE_BATTLE), ("dj_align.py", FAKE_DJ_ALIGN), ("dj_pause.py", FAKE_DJ_PAUSE)):
            (self.film / name).write_text(body, encoding="utf-8")
        env = patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        for key in ("DJ_TTS", "ALLOW_REVIEW", "FAKE_FAIL"):
            os.environ.pop(key, None)
        self.script("make_battle.py", "dj")  # the film as upstream leaves it: every line recorded and aligned
        self.script("dj_align.py")

    def script(self, *args):
        subprocess.run([sys.executable, *args], cwd=str(self.film), check=True, capture_output=True)

    def tool(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = tool.main([str(self.film), *args, "--python", sys.executable])
        return code, out.getvalue()

    def read(self, name):
        return json.loads((self.voice / name).read_text(encoding="utf-8"))

    def take(self, key):
        return self.read(f"dj_{key}.wav").get("take")

    def backups(self):
        folder = self.film.parent / ".dj_redo_backup" / self.film.name
        return sorted(folder.iterdir()) if folder.is_dir() else []

    def assert_consistent(self):
        """dj_align.json matches every recording, dj_align_orig.json holds every line's untouched times, every pause was cut at a word's end."""
        align = self.read("dj_align.json")
        orig = self.read("dj_align_orig.json") if (self.voice / "dj_align_orig.json").exists() else None
        for key in self.LINES:
            sound = self.read(f"dj_{key}.wav")
            self.assertEqual(align[key], sound["words"], key)
            self.assertTrue(sound.get("cuts_ok", True), f"{key}: pause cut inside a word")
            if orig is not None:
                kept = self.voice / f"dj_{key}_orig.wav"
                untouched = self.read(kept.name)["words"] if kept.exists() else sound["words"]
                self.assertEqual(orig[key], untouched, key)

    def test_re_record_a_line_in_a_film_without_pauses(self):
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.take("open"), self.take("verdict")), (2, 1))
        self.assert_consistent()
        self.assertEqual(self.read(tool.LEDGER)["pauses"]["open"]["args"], [])
        self.assertNotIn("pending", self.read(tool.LEDGER))
        self.assertTrue(list(self.backups()[0].rglob("dj_open.wav")))
        self.assertFalse((self.film / ".dj_redo_backup").exists())  # not inside the film folder, which colab film uploads

    def test_re_record_another_line_keeps_a_paused_line_right(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assert_consistent()
        self.script("dj_pause.py", "verdict", "verdict1=0.5")  # later, the paused line gets another pause by hand
        self.assert_consistent()

    def test_re_record_a_paused_line_with_its_pause(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        code, out = self.tool("verdict", "--pause", "verdict verdict0=0.4")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.read("dj_verdict_orig.wav")["take"], 2)
        self.assert_consistent()
        code, out = self.tool("verdict")  # the next re-record remembers the setting
        self.assertEqual(code, 0, out)
        self.assertEqual(self.read("dj_verdict_orig.wav")["take"], 3)
        self.assert_consistent()

    def test_two_paused_lines(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        self.script("dj_align.py")
        self.script("dj_pause.py", "end", "end1=0.3")
        self.script("dj_align.py")
        code, out = self.tool("verdict", "--pause", "verdict verdict1=0.5")
        self.assertEqual(code, 0, out)
        self.assert_consistent()
        code, out = self.tool("open", "end", "--pause", "end end1=0.3", "--pause", "open open0=0.2")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_a_line_re_recorded_the_upstream_way_is_kept_right(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        (self.voice / "dj_open.wav").unlink()  # open re-recorded by hand: its times in dj_align_orig.json are now old
        for path in self.voice.glob("cand/dj_open_*"):
            path.unlink()
        self.script("make_battle.py", "dj")
        self.script("dj_align.py")
        code, out = self.tool("verdict", "--pause", "verdict verdict0=0.4")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_a_pause_changed_by_hand_is_not_overwritten(self):
        self.assertEqual(self.tool("open")[0], 0)  # remembered: no pause
        self.script("dj_pause.py", "open", "open1=0.3")  # then paused by hand
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("不是這個工具上次留下的樣子", out)
        self.assertTrue((self.voice / "dj_open_orig.wav").exists())
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 0, out)
        self.assert_consistent()
        self.script("dj_pause.py", "open", "open2=0.6")  # the pause moved by hand
        self.assertEqual(self.tool("open")[0], 2)

    def test_unknown_pause_setting_stops_before_touching_anything(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        before = sorted(p.name for p in self.voice.iterdir())
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("用 --pause 給", out)
        self.assertEqual(sorted(p.name for p in self.voice.iterdir()), before)
        self.assertEqual(self.backups(), [])

    def test_a_failed_take_is_recorded_again_or_kept_when_a_person_approves(self):
        os.environ["FAKE_FAIL"] = "open"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("不要照它手動刪 cand", out)
        self.assertEqual(self.read(tool.LEDGER)["pending"]["stage"], "dj")
        code, out = self.tool("open", "--allow-review")  # a person listened to take 2: keep it
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 2)
        self.assert_consistent()
        code, out = self.tool("open")  # fails again (take 3) ...
        self.assertEqual(code, 2)
        del os.environ["FAKE_FAIL"]
        code, out = self.tool("open")  # ... dj.tts fixed: take 3 is cleared and recorded again
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 4)
        self.assert_consistent()
        self.assertEqual(len(self.backups()), 3)

    def test_allow_review_from_the_shell_does_not_slip_through(self):
        os.environ["FAKE_FAIL"] = "open"
        os.environ["ALLOW_REVIEW"] = "1"
        self.assertEqual(self.tool("open")[0], 2)

    def test_a_failed_pause_step_continues_without_recording_again(self):
        code, out = self.tool("open", "--pause", "open nope=0.3")
        self.assertEqual(code, 2)
        self.assertIn("幫 open 插停頓沒有跑完", out)
        self.assertEqual(self.read(tool.LEDGER)["pending"]["stage"], "aligned")
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.read("dj_open_orig.wav")["take"], 2)  # the take that passed, not recorded again
        self.assert_consistent()

    def test_another_run_waits_for_the_unfinished_one(self):
        self.tool("open", "--pause", "open nope=0.3")
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("還沒做完", out)
        self.assertIn("還沒做完", self.tool("--rebuild")[1])

    def test_candidates_of_a_longer_key_are_left_alone(self):
        self.LINES = {**self.LINES, "end_beats": "收拍"}
        (self.film / "battle.json").write_text(json.dumps({"dj": {"lines": self.LINES}}), encoding="utf-8")
        self.script("make_battle.py", "dj")
        self.script("dj_align.py")
        code, out = self.tool("end")
        self.assertEqual(code, 0, out)
        self.assertTrue((self.voice / "cand" / "dj_end_beats_s1.wav").exists())
        self.assertEqual(self.take("end"), 2)

    def test_film_cleared_by_the_old_note_needs_rebuild(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        self.script("dj_align.py")
        self.script("dj_pause.py", "end", "end1=0.3")
        (self.voice / "dj_align_orig.json").unlink()  # what the old note said to do
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("--rebuild", out)
        code, out = self.tool("--rebuild", "--pause", "verdict verdict0=0.4")
        self.assertEqual(code, 2)
        self.assertIn("要知道每一句現在的設定", out)
        code, out = self.tool("--rebuild", "--pause", "verdict verdict0=0.4", "--pause", "end end1=0.3", "--pause", "open open1=0.2")
        self.assertEqual(code, 0, out)
        self.assert_consistent()
        self.assertEqual(sorted(self.read(tool.LEDGER)["pauses"]), ["end", "open", "verdict"])

    def test_a_rebuild_that_fails_halfway_keeps_every_setting(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        self.script("dj_align.py")
        self.script("dj_pause.py", "end", "end1=0.3")
        code, out = self.tool("--rebuild", "--pause", "verdict verdict0=0.4", "--pause", "end nope=0.3")
        self.assertEqual(code, 2)
        code, out = self.tool("--rebuild", "--pause", "end end1=0.3")  # only the broken one given again
        self.assertEqual(code, 0, out)
        self.assertTrue((self.voice / "dj_verdict_orig.wav").exists())
        self.assert_consistent()

    def test_new_voice_gets_the_recorded_pauses_back(self):
        self.script("dj_pause.py", "end", "end1=0.3")  # paused by hand, never recorded by the tool
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        code, out = self.tool("--rebuild", "--dry-run")  # before clearing: which pauses the settings do not know
        self.assertEqual(code, 2)
        self.assertIn("end", out)
        self.assertEqual(self.tool("--rebuild", "--dry-run", "--pause", "end end1=0.3")[0], 0)
        for path in list(self.voice.glob("dj_*")):  # what the note for a new DJ voice clears; the settings stay
            path.unlink()
        self.assertIn("還沒有口白檔", self.tool("--rebuild")[1])
        self.script("make_battle.py", "dj")
        code, out = self.tool("--rebuild", "--pause", "end end1=0.3")
        self.assertEqual(code, 0, out)
        self.assertIn("沒有紀錄、這次也沒給的不會自己回來", out)
        self.assertTrue((self.voice / "dj_verdict_orig.wav").exists())
        self.assertTrue((self.voice / "dj_end_orig.wav").exists())
        self.assert_consistent()

    def test_dry_run_and_bad_input_change_nothing(self):
        before = {p.name: p.read_bytes() for p in self.voice.iterdir() if p.is_file()}
        self.assertEqual(self.tool("open", "--dry-run")[0], 0)
        for args, words in ((("nope",), "dj.lines 裡沒有"), (("open", "--pause", "verdict x=0.2"), "只能給這次重念的句子"),
                            (("open", "--pause", "open x=a"), "看不懂"), (("open", "--rebuild"), "不能一起"), ((), "不能一起")):
            with self.subTest(args=args):
                code, out = self.tool(*args)
                self.assertEqual(code, 2)
                self.assertIn(words, out)
        os.environ["DJ_TTS"] = "breezyvoice"
        self.assertIn("只處理 Ming", self.tool("open")[1])
        del os.environ["DJ_TTS"]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(tool.main([str(self.film), "open", "--python", "no-such-python"]), 2)
        self.assertIn("找不到 Voice 環境的 Python", out.getvalue())
        self.assertEqual({p.name: p.read_bytes() for p in self.voice.iterdir() if p.is_file()}, before)
        (self.film / "battle.json").unlink()
        self.assertIn("沒有 battle.json", self.tool("open")[1])

    def test_relative_python_path_is_taken_from_where_it_was_typed(self):
        here = os.getcwd()
        self.addCleanup(os.chdir, here)
        os.chdir(Path(sys.executable).parent)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = tool.main([str(self.film), "open", "--python", Path(sys.executable).name])
        self.assertEqual(code, 0, out.getvalue())

    def test_wav_length_reader(self):
        path = self.film / "a.wav"
        with wave.open(str(path), "wb") as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(8000)
            out.writeframes(b"\0\0" * 12000)
        self.assertAlmostEqual(tool.wav_seconds(path), 1.5, places=3)
        (self.film / "x.wav").write_bytes(b"not a wav")
        self.assertIsNone(tool.wav_seconds(self.film / "x.wav"))


if __name__ == "__main__":
    unittest.main()
