import contextlib
import io
import json
import os
import shutil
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
# Like upstream: make_battle.py dj records only lines without a dj_<key>.wav, reuses candidates already on disk, does nothing
# when every line has one, and rewrites asr_picks.json with only the lines it recorded (asr_pick.py writes a new file);
# dj_pause.py copies the original and dj_align_orig.json once, cuts from them, and fails when a word is not in the line.
# make_battle.py also notes the ALLOW_REVIEW it was given, so a test can see that none leaks in.
FAKE_MAKE_BATTLE = r'''
import json, os, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
M = HERE / "out" / "voice" / "ming"
M.mkdir(parents=True, exist_ok=True)
assert sys.argv[1:] == ["dj"], sys.argv
with open(HERE / "allow_review_seen.txt", "a") as seen:
    seen.write(repr(os.environ.get("ALLOW_REVIEW")) + "\n")
if os.environ.get("FAKE_CRASH"):
    sys.exit("crashed before recording")
lines = json.loads((HERE / "battle.json").read_text(encoding="utf-8"))["dj"]["lines"]
todo = [key for key in lines if not (M / f"dj_{key}.wav").exists()]
if not todo:
    sys.exit(0)
counter = HERE / "takes.json"
takes = json.loads(counter.read_text()) if counter.exists() else {}
picks, fail, bad = {}, set(os.environ.get("FAKE_FAIL", "").split()), []
words = lambda key, take: [[f"{key}{i}", round(0.6 * i + 0.01 * take, 2), round(0.6 * i + 0.3 + 0.03 * take, 2)] for i in range(3)]
cut = set(os.environ.get("FAKE_ALL_CUT", "").split())
for key in todo:
    w = M / f"dj_{key}.wav"
    if key in cut:  # every candidate cut short, in both rounds: no take, and asr_pick's "no candidate" note
        (M / "cand_trunc").mkdir(exist_ok=True)
        for seed in (1, 101, 102, 103, 104):
            (M / "cand_trunc" / f"dj_{key}_s{seed}.wav").write_text("cut short", encoding="utf-8")
        picks[f"dj_{key}"] = {"pick": None, "n": 0, "needs_review": True}
        bad.append(key)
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
        if not os.environ.get("FAKE_NO_ROUND2"):  # upstream re-draws a failed line with seeds 101-104 before giving up
            (M / "cand_trunc").mkdir(exist_ok=True)
            for seed in ((101,) if os.environ.get("FAKE_ROUND2_PARTIAL") else (101, 102, 103, 104)):
                (M / "cand_trunc" / f"dj_{key}_s{seed}.wav").write_text("extra take", encoding="utf-8")
counter.write_text(json.dumps(takes))
if os.environ.get("FAKE_ASR_CRASH"):
    sys.exit("CUDA out of memory")  # like asr_pick.py: every take is written before asr_picks.json
if os.environ.get("FAKE_HALF_PICKS"):
    (M / "asr_picks.json").write_text(json.dumps(picks)[:7])
    sys.exit("killed while writing asr_picks.json")
(M / "asr_picks.json").write_text(json.dumps(picks))
half = os.environ.get("FAKE_HALF_AFTER_PICKS")
if half:  # the second pick round rewrites a take that passed, and stops before writing asr_picks.json again
    take = M / f"dj_{half}.wav"
    take.write_text("half a file", encoding="utf-8")
    later = (M / "asr_picks.json").stat().st_mtime + 1
    os.utime(take, (later, later))
    sys.exit("CUDA out of memory")
if bad and os.environ.get("ALLOW_REVIEW") != "1":
    sys.exit("ASR did not pass: " + " ".join(bad))
if os.environ.get("FAKE_EXIT_LATE"):
    sys.exit("could not free the GPU")  # after every line passed
'''
FAKE_DJ_ALIGN = r'''
import json
from pathlib import Path
film = Path(__file__).resolve().parent
voice = film / "out" / "voice" / "ming"
config = json.loads(Path(film, "battle.json").read_text("utf-8"))
words = {name: json.loads(Path(voice, f"dj_{name}.wav").read_text("utf-8"))["words"] for name in config["dj"]["lines"]}
Path(voice, "dj_align.json").write_text(json.dumps(words, ensure_ascii=False), "utf-8")
'''
FAKE_DJ_PAUSE = r'''
import json, os, shutil, sys
from pathlib import Path
film = Path(__file__).resolve().parent
voice = film / "out" / "voice" / "ming"
line, gaps = sys.argv[1], {}
for spec in sys.argv[2:]:
    word, _, seconds = spec.partition("=")
    gaps[word] = float(seconds)
take, untouched = voice / ("dj_" + line + ".wav"), voice / ("dj_" + line + "_orig.wav")
cut_from, written = voice / "dj_align_orig.json", voice / "dj_align.json"
for wanted, source in ((untouched, take), (cut_from, written)):  # copied once, the first time, like upstream
    if not wanted.exists():
        shutil.copy(source, wanted)
        with open(film / "dj_pause_copied.txt", "a") as note:
            note.write(wanted.name + "\n")
if os.environ.get("FAKE_PAUSE_CRASH"):
    take.write_text("half a file", encoding="utf-8")  # interrupted while writing the cut take
    sys.exit("interrupted")
table = json.loads(cut_from.read_text("utf-8"))
unknown = [word for word in gaps if word not in [entry[0] for entry in table[line]]]
if unknown:
    sys.exit(f"ValueError: substring not found: {unknown}")
cuts = sorted((entry[2], gaps[entry[0]]) for entry in table[line] if entry[0] in gaps)  # times from dj_align_orig.json
heard = json.loads(untouched.read_text("utf-8"))["words"]                                 # sound from the untouched take
clean = all(any(abs(at - real[2]) <= 0.02 for real in heard) for at, _ in cuts)
moved = lambda start: sum(seconds for at, seconds in cuts if start >= at - .02)
shifted = lambda rows: [[word, round(start + moved(start), 2), round(end + moved(start), 2)] for word, start, end in rows]
take.write_text(json.dumps({"words": shifted(heard), "cuts_ok": clean}), "utf-8")
table[line] = shifted(table[line])
written.write_text(json.dumps(table, ensure_ascii=False), "utf-8")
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
        (self.film / "out" / "voice" / "ref_K.wav").write_bytes(b"designed reference voice")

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

    def seen(self):
        return (self.film / "allow_review_seen.txt").read_text(encoding="utf-8").splitlines()

    def snapshot(self):
        return {p.relative_to(self.voice).as_posix(): p.read_bytes() for p in self.voice.rglob("*") if p.is_file()}

    def voice_files(self):
        return {name: body for name, body in self.snapshot().items() if name != tool.LEDGER}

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
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 2)
        self.assertIn("不要照它手動刪 cand", out)
        self.assertEqual(self.read(tool.LEDGER)["pending"]["stage"], "dj")
        runs = len(self.seen())
        code, out = self.tool("open", "--allow-review")  # a person listened to take 2: keep it, record nothing
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.seen()), runs)
        self.assertEqual(self.read("dj_open_orig.wav")["take"], 2)
        self.assertIn("--env ALLOW_REVIEW=1", out)
        self.assertEqual(self.read(tool.LEDGER)["approved"]["open"], tool.digest(self.voice / "dj_open.wav"))
        self.assert_consistent()
        self.assertEqual(self.tool("--rebuild")[0], 0)  # cutting its pause again keeps the approval
        self.assertEqual(self.read(tool.LEDGER)["approved"]["open"], tool.digest(self.voice / "dj_open.wav"))
        code, out = self.tool("open")  # fails again (take 3) ...
        self.assertEqual(code, 2)
        del os.environ["FAKE_FAIL"]
        code, out = self.tool("open")  # ... dj.tts fixed: take 3 is cleared and recorded again
        self.assertEqual(code, 0, out)
        self.assertEqual(self.read("dj_open_orig.wav")["take"], 4)
        self.assertNotIn("open", self.read(tool.LEDGER)["approved"])
        self.assert_consistent()
        self.assertEqual(len(self.backups()), 4)

    def test_allow_review_from_the_shell_does_not_slip_through(self):
        os.environ["FAKE_FAIL"] = "open"
        os.environ["ALLOW_REVIEW"] = "1"
        self.assertEqual(self.tool("open")[0], 2)
        self.assertEqual(self.seen()[-1], "None")  # make_battle.py never saw it

    def test_only_the_lines_that_failed_are_recorded_again(self):
        os.environ["FAKE_FAIL"] = "verdict"
        code, out = self.tool("open", "verdict")
        self.assertEqual(code, 2)
        self.assertIn("open 已經通過，留著", out)
        self.assertEqual((self.take("open"), self.take("verdict")), (2, 2))
        self.assertEqual(sorted(self.read(tool.LEDGER)["pending"]["passed"]), ["open"])
        del os.environ["FAKE_FAIL"]
        code, out = self.tool("open", "verdict")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.take("open"), self.take("verdict")), (2, 3))  # open's take that passed was kept
        self.assert_consistent()

    def test_allow_review_keeps_only_a_take_a_person_heard(self):
        before = self.snapshot()
        code, out = self.tool("open", "--allow-review")  # first run: nobody heard the new take yet
        self.assertEqual(code, 2)
        self.assertIn("第一次跑不要加", out)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.backups(), [])
        os.environ["FAKE_CRASH"] = "1"
        self.assertEqual(self.tool("open")[0], 2)  # moved aside, then stopped before recording
        del os.environ["FAKE_CRASH"]
        code, out = self.tool("open", "--allow-review")
        self.assertEqual(code, 2)
        self.assertIn("不是上一次停在聽寫沒過的那一版", out)
        self.assertFalse((self.voice / "dj_open.wav").exists())
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)  # recorded now, and it failed
        wav = self.voice / "dj_open.wav"
        data = json.loads(wav.read_text(encoding="utf-8"))
        wav.write_text(json.dumps({**data, "take": 99}), encoding="utf-8")  # swapped by hand after the stop
        code, out = self.tool("open", "--allow-review")
        self.assertEqual(code, 2)
        self.assertIn("不是上一次停在聽寫沒過的那一版", out)

    def test_a_recorded_pause_is_asked_again_once_the_line_changed(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        for path in [*self.voice.glob("dj_*"), *self.voice.glob("cand/dj_*")]:  # a new DJ voice; the settings stay
            path.unlink()
        self.script("make_battle.py", "dj")
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("上次記下的是「verdict0=0.4」", out)
        self.assertEqual(self.read(tool.LEDGER)["pauses"]["verdict"]["args"], ["verdict0=0.4"])
        code, out = self.tool("verdict", "--pause", "verdict verdict0=0.4")
        self.assertEqual(code, 0, out)
        self.assertTrue((self.voice / "dj_verdict_orig.wav").exists())
        self.assert_consistent()
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict")[0], 2)
        ledger = self.read(tool.LEDGER)
        del ledger["pending"]  # given up the way the STOP message says
        (self.voice / tool.LEDGER).write_text(json.dumps(ledger), encoding="utf-8")
        del os.environ["FAKE_FAIL"]
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("上次記下的是「verdict0=0.4」", out)

    def test_a_pause_given_to_a_run_that_was_given_up_is_asked_again(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")  # paused by hand: the tool has no setting yet
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 2)
        ledger = self.read(tool.LEDGER)
        del ledger["pending"]  # given up the way the STOP message says; the untouched take is in the backup now
        (self.voice / tool.LEDGER).write_text(json.dumps(ledger), encoding="utf-8")
        del os.environ["FAKE_FAIL"]
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("上次記下的是「verdict0=0.4」", out)

    def test_a_check_that_stops_halfway_does_not_count_as_passed(self):
        os.environ["FAKE_ASR_CRASH"] = "1"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("沒有聽寫結果", out)
        self.assertNotIn("dj_open", self.read("asr_picks.json"))
        self.assertEqual(self.read(tool.LEDGER)["pending"]["passed"], {})
        del os.environ["FAKE_ASR_CRASH"]
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 3)  # the unchecked take 2 was recorded again
        self.assertFalse(self.read("asr_picks.json")["dj_open"]["needs_review"])
        self.assert_consistent()

    def test_a_rebuild_that_cannot_copy_or_restore_an_original_picks_up_again(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        with patch.object(tool.shutil, "copyfile", side_effect=PermissionError("locked")):
            code, out = self.tool("--rebuild")
        self.assertEqual(code, 2)
        self.assertIn("複製不了", out)
        self.assertTrue((self.voice / "dj_verdict.wav").exists())  # nothing moved before the copy failed
        real = shutil.move

        def flaky(src, dst):
            if str(src).endswith("_orig.wav") and ".dj_redo_backup" not in str(dst):
                raise PermissionError("locked")
            return real(src, dst)

        with patch.object(tool.shutil, "move", side_effect=flaky):
            code, out = self.tool("--rebuild")  # the paused take is moved aside, then the original cannot come back
        self.assertEqual(code, 2)
        self.assertIn("換不回", out)
        self.assertFalse((self.voice / "dj_verdict.wav").exists())
        code, out = self.tool("--rebuild")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_a_missing_reference_voice_stops_before_anything_moves(self):
        (self.film / "out" / "voice" / "ref_K.wav").unlink()
        before = self.snapshot()
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("ref_K.wav 不在", out)
        self.assertEqual(self.snapshot(), before)

    def test_an_approved_take_is_not_recorded_again_after_a_failed_pause(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open", "--pause", "open nope=0.3")[0], 2)  # the check failed
        code, out = self.tool("open", "--allow-review")  # kept, then the pause step fails
        self.assertEqual(code, 2)
        self.assertIn("幫 open 插停頓沒有跑完", out)
        runs = len(self.seen())
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.seen()), runs)
        self.assertEqual(self.read("dj_open_orig.wav")["take"], 2)
        self.assertIn("open", self.read(tool.LEDGER)["approved"])
        self.assert_consistent()

    def test_rebuild_replaces_a_stale_untouched_alignment(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        shutil.copyfile(self.voice / "dj_align.json", self.voice / "dj_align_orig.json")  # rebuilt from paused times
        code, out = self.tool("--rebuild")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_an_approval_does_not_carry_over_to_a_new_voice(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        self.assertEqual(self.tool("open", "--allow-review")[0], 0)
        del os.environ["FAKE_FAIL"]
        for path in [*self.voice.glob("dj_*"), *self.voice.glob("cand/dj_*")]:  # a new DJ voice
            path.unlink()
        self.script("make_battle.py", "dj")
        self.assertEqual(self.tool("--rebuild")[0], 0)
        self.assertNotIn("open", self.read(tool.LEDGER)["approved"])

    def test_abandon_puts_back_what_a_failed_run_changed(self):
        self.assertIn("不用放棄", self.tool("--abandon")[1])
        before = self.voice_files()
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open", "verdict", "--pause", "verdict verdict1=0.3")[0], 2)
        self.assertNotEqual(self.voice_files(), before)
        self.assertEqual(self.tool("--abandon", "--dry-run")[0], 0)
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.voice_files(), before)  # recordings, candidates, alignments and ASR notes as they were
        self.assertFalse((self.voice / tool.LEDGER).exists())  # there were no settings before the run
        del os.environ["FAKE_FAIL"]
        self.assertEqual(self.tool("open")[0], 0)  # a new run starts clean

    def test_abandon_after_a_rebuild_that_failed_halfway(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        before, settings = self.voice_files(), self.read(tool.LEDGER)
        self.assertEqual(self.tool("--rebuild", "--pause", "verdict nope=0.3")[0], 2)
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.voice_files(), before)
        self.assertEqual(self.read(tool.LEDGER), settings)
        self.assert_consistent()

    def test_abandon_without_its_backups_changes_nothing(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        shutil.rmtree(self.film.parent / ".dj_redo_backup")
        before = self.snapshot()
        code, out = self.tool("--abandon")
        self.assertEqual(code, 2)
        self.assertIn("找不到", out)
        self.assertIn("原本的指令", out)
        self.assertEqual(self.snapshot(), before)
        del os.environ["FAKE_FAIL"]
        self.assertEqual(self.tool("open")[0], 0)  # finishing the run still works

    def test_an_interrupted_pause_cuts_from_a_whole_original_again(self):
        os.environ["FAKE_PAUSE_CRASH"] = "1"  # the first pause in this film, interrupted
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 2)
        self.assertFalse((self.film / "dj_pause_copied.txt").exists())  # the tool wrote both originals itself
        del os.environ["FAKE_PAUSE_CRASH"]
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertNotIn("--rebuild", out)
        self.assertEqual(self.read("dj_open_orig.wav")["take"], 2)
        self.assert_consistent()

    def test_asr_notes_of_other_lines_survive_a_stop_right_after_recording(self):
        with patch.object(tool.Film, "restore_notes", side_effect=tool.Stop("disk full")):
            self.assertEqual(self.tool("open")[0], 2)
        self.assertEqual(sorted(self.read("asr_picks.json")), ["dj_open"])  # upstream kept only the line it recorded
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(self.read("asr_picks.json")), ["dj_end", "dj_open", "dj_verdict"])
        self.assertEqual(self.take("open"), 2)

    def test_a_stop_before_the_bookkeeping_still_offers_allow_review(self):
        os.environ["FAKE_FAIL"] = "verdict"
        with patch.object(tool, "settle", side_effect=tool.Stop("killed")):
            self.assertEqual(self.tool("open", "verdict")[0], 2)
        self.assertEqual(self.read(tool.LEDGER)["pending"]["stage"], "recording")
        runs = len(self.seen())
        code, out = self.tool("open", "verdict")  # the check's result is read first, nothing recorded again
        self.assertEqual(code, 2)
        self.assertIn("沒過聽寫：verdict", out)
        self.assertIn("--allow-review", out)
        self.assertEqual(len(self.seen()), runs)
        code, out = self.tool("open", "verdict", "--allow-review")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.take("open"), self.take("verdict")), (2, 2))
        self.assert_consistent()

    def test_a_passed_take_swapped_between_runs_is_recorded_again(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("open", "verdict")[0], 2)
        wav = self.voice / "dj_open.wav"
        wav.write_text(json.dumps({**json.loads(wav.read_text(encoding="utf-8")), "take": 99}), encoding="utf-8")
        del os.environ["FAKE_FAIL"]
        code, out = self.tool("open", "verdict")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 3)
        self.assert_consistent()

    def test_allow_review_with_a_line_missing_its_recording_stops_cleanly(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        self.LINES = {**self.LINES, "outro": "退場"}
        (self.film / "battle.json").write_text(json.dumps({"dj": {"lines": self.LINES}}), encoding="utf-8")
        code, out = self.tool("open", "--allow-review")
        self.assertEqual(code, 2)
        self.assertIn("outro 還沒有口白檔", out)
        self.assertIn("--abandon", out)

    def test_a_stop_before_the_old_results_are_taken_out_records_again(self):
        with patch.object(tool.Film, "keep_copy", side_effect=tool.Stop("killed")):
            self.assertEqual(self.tool("open")[0], 2)
        self.assertNotEqual(self.read(tool.LEDGER)["pending"]["stage"], "recording")
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 2)  # recorded, not the old take counted as passed

    def test_a_stop_right_after_writing_an_original_picks_up_again(self):
        real = tool.copy_whole

        def stopped(source, target):
            real(source, target)
            if target.name.endswith("_orig.wav"):
                raise tool.Stop("killed")

        with patch.object(tool, "copy_whole", side_effect=stopped):
            self.assertEqual(self.tool("open", "--pause", "open open1=0.3")[0], 2)
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_a_take_rewritten_after_the_asr_notes_is_not_counted_as_passed(self):
        os.environ["FAKE_HALF_AFTER_PICKS"] = "open"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("沒有念完或沒有聽寫結果：open", out)
        del os.environ["FAKE_HALF_AFTER_PICKS"]
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 3)
        self.assert_consistent()

    def test_abandon_after_a_rebuild_that_paused_a_new_line_first(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        before, settings = self.voice_files(), self.read(tool.LEDGER)
        self.assertEqual(self.tool("--rebuild", "--pause", "end end1=0.3", "--pause", "verdict nope=0.2")[0], 2)
        self.assertTrue((self.voice / "dj_end_orig.wav").exists())  # end was cut before verdict failed
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.voice_files(), before)
        self.assertEqual(self.read(tool.LEDGER), settings)

    def test_upstream_stopping_after_every_line_passed_is_not_called_a_failed_take(self):
        os.environ["FAKE_EXIT_LATE"] = "1"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("不用改 dj.tts", out)
        del os.environ["FAKE_EXIT_LATE"]
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 2)

    def test_an_original_changed_between_runs_is_not_cut_from(self):
        self.assertEqual(self.tool("open", "--pause", "open nope=0.3")[0], 2)  # stops at the pause step
        kept = self.voice / "dj_open_orig.wav"
        kept.write_text(json.dumps({**json.loads(kept.read_text(encoding="utf-8")), "take": 99}), encoding="utf-8")
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 2)
        self.assertIn("不是這一輪留下的原檔", out)

    def test_an_interrupted_copy_leaves_no_half_file(self):
        target = self.film / "copy.wav"

        def half(source, temp):
            Path(temp).write_text("half", encoding="utf-8")
            raise OSError("disk full")

        with patch.object(tool.shutil, "copyfile", side_effect=half):
            with self.assertRaises(tool.Stop):
                tool.copy_whole(self.voice / "dj_open.wav", target)
        self.assertFalse(target.exists())

    def test_a_line_that_lost_its_recording_midway_stops_cleanly(self):
        self.assertEqual(self.tool("open", "--pause", "open nope=0.3")[0], 2)
        (self.voice / "dj_end.wav").unlink()
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 2)
        self.assertIn("end 還沒有口白檔", out)

    def test_a_broken_untouched_alignment_points_to_rebuild(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        (self.voice / "dj_align_orig.json").write_text('{"open": [["open0", 0.0', encoding="utf-8")  # half written by hand
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("--rebuild", out)
        code, out = self.tool("--rebuild")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_an_interrupted_settings_write_keeps_the_old_file(self):
        target = self.film / "settings.json"
        tool.write_object(target, {"a": 1})
        with patch.object(tool.os, "replace", side_effect=OSError("disk full")):
            with self.assertRaises(tool.Stop):
                tool.write_object(target, {"a": 2})
        self.assertEqual(json.loads(target.read_text(encoding="utf-8")), {"a": 1})

    def test_abandon_also_clears_files_left_by_an_interrupted_write(self):
        before = self.voice_files()
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        (self.voice / "dj_align_orig.json.tmp").write_text("{", encoding="utf-8")  # a write stopped before its rename
        self.assertEqual(self.tool("--abandon")[0], 0)
        self.assertEqual(self.voice_files(), before)

    def test_a_voice_python_that_cannot_start_stops_cleanly(self):
        with patch.object(tool.subprocess, "run", side_effect=PermissionError("not executable")):
            code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("沒辦法執行 Voice 環境的 Python", out)
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_notes_of_a_line_changed_meanwhile_are_not_put_back(self):
        with patch.object(tool.Film, "restore_notes", side_effect=tool.Stop("disk full")):
            self.assertEqual(self.tool("open")[0], 2)
        wav = self.voice / "dj_verdict.wav"
        wav.write_text(json.dumps({**json.loads(wav.read_text(encoding="utf-8")), "take": 99}), encoding="utf-8")
        self.tool("open")
        notes = self.read("asr_picks.json")
        self.assertIn("dj_end", notes)
        self.assertNotIn("dj_verdict", notes)  # its note was for the take that is gone

    def test_allow_review_is_not_offered_while_a_line_is_missing(self):
        os.environ["FAKE_FAIL"] = "open"
        os.environ["FAKE_HALF_AFTER_PICKS"] = "verdict"
        code, out = self.tool("open", "verdict")
        self.assertEqual(code, 2)
        self.assertIn("沒過聽寫：open", out)
        self.assertIn("沒有念完或沒有聽寫結果：verdict", out)
        self.assertNotIn("--allow-review", out)
        self.assertIn("中途出錯", out)  # a line without a result: fix the error above and run again, dj.tts can stay

    def test_after_a_new_voice_the_finish_message_asks_for_rebuild_first(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        for path in [*self.voice.glob("dj_*"), *self.voice.glob("cand/dj_*")]:  # a new DJ voice; the settings stay
            path.unlink()
        self.script("make_battle.py", "dj")
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertIn("verdict 記著停頓", out)
        self.assertIn("--rebuild", out)
        self.assertNotIn("接著跑 audio", out)
        self.assertEqual(self.tool("--rebuild")[0], 0)
        self.assert_consistent()
        self.assertIn("接著跑 audio", self.tool("open")[1])  # nothing waiting any more

    def test_abandon_after_the_voice_changed_keeps_the_new_voice(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 2)
        del os.environ["FAKE_FAIL"]
        (self.film / "out" / "voice" / "ref_K.wav").write_bytes(b"a new designed voice")  # the DJ voice changed
        for path in [*self.voice.glob("dj_*"), *self.voice.glob("cand/dj_*")]:
            path.unlink()
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertIn("換過了", out)
        self.assertEqual(sorted(p.name for p in self.voice.glob("dj_*")), [])  # nothing of the old voice came back
        self.assertFalse((self.voice / tool.LEDGER).exists())  # no settings before the run, none after giving it up

    def test_a_renamed_paused_line_does_not_block_rebuild(self):
        self.assertEqual(self.tool("end", "--pause", "end end1=0.3")[0], 0)
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        self.LINES = {k: v for k, v in self.LINES.items() if k != "end"}
        self.LINES["outro"] = "收尾"
        (self.film / "battle.json").write_text(json.dumps({"dj": {"lines": self.LINES}}), encoding="utf-8")
        (self.voice / "dj_end.wav").rename(self.voice / "dj_outro.wav")
        self.script("dj_align.py")
        code, out = self.tool("--rebuild")
        self.assertEqual(code, 0, out)
        self.assertTrue((self.voice / "dj_end_orig.wav").exists())  # left alone: dj_align.py skips it
        self.assertIsNone(self.read("dj_align.json").get("end"))
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)

    def test_a_check_that_never_reached_the_second_round_is_not_called_a_failed_take(self):
        os.environ["FAKE_FAIL"] = "open"
        os.environ["FAKE_NO_ROUND2"] = "1"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("上游在補抽做完之前就停了：open", out)
        self.assertIn("不用改 dj.tts", out)
        self.assertNotIn("--allow-review", out)

    def test_a_second_round_stopped_halfway_is_not_called_a_failed_take(self):
        os.environ["FAKE_FAIL"] = "open"
        os.environ["FAKE_ROUND2_PARTIAL"] = "1"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("上游在補抽做完之前就停了：open", out)
        self.assertNotIn("--allow-review", out)
        code, out = self.tool("open", "--allow-review")  # the second round never finished: not a take to keep
        self.assertEqual(code, 2)
        self.assertIn("不是上一次停在聽寫沒過的那一版", out)

    def test_every_candidate_cut_short_asks_for_new_text(self):
        os.environ["FAKE_ALL_CUT"] = "open"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("候選全被判句尾截斷：open", out)
        self.assertIn("改 battle.json 的 dj.tts", out)
        self.assertNotIn("照原樣跑", out)
        self.assertEqual(self.read(tool.LEDGER)["pending"]["cut"], ["open"])
        del os.environ["FAKE_ALL_CUT"]
        code, out = self.tool("open")  # dj.tts changed: recorded again
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_a_reference_voice_changed_during_a_run_stops_it(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict")[0], 2)
        del os.environ["FAKE_FAIL"]
        (self.film / "out" / "voice" / "ref_K.wav").write_bytes(b"a new designed voice")
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("換過了", out)
        self.assertIn("--abandon", out)

    def test_a_reference_newer_than_the_other_lines_stops_a_partial_redo(self):
        ref = self.film / "out" / "voice" / "ref_K.wav"
        now = ref.stat().st_mtime
        for key in self.LINES:
            os.utime(self.voice / f"dj_{key}.wav", (now - 3600, now - 3600))  # recorded an hour before the reference
        before = self.snapshot()
        code, out = self.tool("end")
        self.assertEqual(code, 2)
        self.assertIn("比 open、verdict 的口白新", out)
        self.assertIn("--same-voice", out)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.tool("--rebuild", "--same-voice")[0], 2)
        code, out = self.tool("end", "--same-voice")  # the same reference, put back by copying
        self.assertEqual(code, 0, out)
        code, out = self.tool("open", "verdict", "end")  # every line again: one voice
        self.assertEqual(code, 0, out)

    def test_the_finish_message_names_lines_nobody_passed(self):
        (self.voice / "dj_verdict.wav").unlink()
        for path in self.voice.glob("cand/dj_verdict_*"):
            path.unlink()
        env = dict(os.environ, FAKE_FAIL="verdict")
        subprocess.run([sys.executable, "make_battle.py", "dj"], cwd=str(self.film), env=env, capture_output=True)
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertIn("verdict 還沒過聽寫", out)
        self.assertNotIn("接著跑 audio", out)

    def test_a_missing_take_alone_does_not_ask_to_change_the_text(self):
        os.environ["FAKE_ASR_CRASH"] = "1"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("不用改 dj.tts", out)
        self.assertNotIn("改 battle.json 的 dj.tts 後", out)

    def test_abandon_puts_back_settings_that_existed(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        settings = self.read(tool.LEDGER)
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict1=0.2")[0], 2)
        self.assertEqual(self.tool("--abandon")[0], 0)
        self.assertEqual(self.read(tool.LEDGER), settings)

    def test_rebuild_refuses_a_pause_for_a_line_not_in_battle_json(self):
        code, out = self.tool("--rebuild", "--pause", "nobody x=0.2")
        self.assertEqual(code, 2)
        self.assertIn("dj.lines 裡沒有 nobody", out)

    def test_lines_without_a_recording_have_to_be_listed(self):
        self.LINES = {**self.LINES, "outro": "退場"}
        (self.film / "battle.json").write_text(json.dumps({"dj": {"lines": self.LINES}}), encoding="utf-8")
        before = self.snapshot()
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("outro 還沒有口白檔", out)
        self.assertEqual(self.snapshot(), before)
        code, out = self.tool("open", "outro")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_asr_notes_of_lines_it_did_not_record_are_kept(self):
        (self.voice / "dj_verdict.wav").unlink()
        for path in self.voice.glob("cand/dj_verdict_*"):
            path.unlink()
        env = dict(os.environ, FAKE_FAIL="verdict")
        subprocess.run([sys.executable, "make_battle.py", "dj"], cwd=str(self.film), env=env, capture_output=True)
        self.script("dj_align.py")  # verdict failed the check upstream and waits for a person
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        picks = self.read("asr_picks.json")
        self.assertTrue(picks["dj_verdict"]["needs_review"])
        self.assertFalse(picks["dj_open"]["needs_review"])

    def test_a_file_that_cannot_be_moved_stops_cleanly(self):
        with patch.object(tool.shutil, "move", side_effect=PermissionError("in use")):
            code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("移不了", out)
        self.assertEqual(self.read(tool.LEDGER)["pending"]["stage"], "recording")
        self.assertNotIn("dj_open", self.read("asr_picks.json"))  # the old take's result no longer counts
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 2)
        self.assert_consistent()

    def test_old_note_times_are_caught_by_the_length_of_the_untouched_take(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        with wave.open(str(self.voice / "dj_verdict_orig.wav"), "wb") as out:  # a real one-second untouched take
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(8000)
            out.writeframes(b"\0\0" * 8000)
        orig = self.read("dj_align_orig.json")
        orig["verdict"] = [["verdict0", 0.0, 0.5], ["verdict1", 0.9, 1.4]]  # rebuilt from paused times, as the old note did
        (self.voice / "dj_align_orig.json").write_text(json.dumps(orig), encoding="utf-8")
        before = self.snapshot()
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("時間比原檔還長", out)
        self.assertEqual(self.snapshot(), before)
        orig["verdict"][-1][2] = 1.1  # within the slack: the untouched times
        (self.voice / "dj_align_orig.json").write_text(json.dumps(orig), encoding="utf-8")
        tool.check_ready(tool.Film(self.film, Path(sys.executable), False, False), ["open"], rebuild=False)

    def test_a_failed_pause_step_continues_without_recording_again(self):
        code, out = self.tool("open", "--pause", "open nope=0.3")
        self.assertEqual(code, 2)
        self.assertIn("幫 open 插停頓沒有跑完", out)
        self.assertIn("字不在這句裡", out)  # what to change, since upstream only says "substring not found"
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
                            (("open", "--pause", "open x=a"), "看不懂"), (("open", "--rebuild"), "不能一起"), ((), "不能一起"),
                            (("--rebuild", "--allow-review"), "--rebuild 不念任何句子"),
                            (("--abandon", "--allow-review"), "--abandon 也不念"), (("open", "--abandon"), "不能一起"),
                            (("--abandon", "--pause", "open x=0.2"), "--abandon 不接 --pause")):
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

    def test_asr_notes_left_half_written_by_upstream_do_not_block_the_next_run(self):
        os.environ["FAKE_HALF_PICKS"] = "1"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("只寫了一半", out)
        self.assertIn("沒有念完或沒有聽寫結果：open", out)
        self.assertIn("不用改 dj.tts", out)
        self.assertEqual(sorted(self.read("asr_picks.json")), ["dj_end", "dj_verdict"])  # the other lines' notes are back
        del os.environ["FAKE_HALF_PICKS"]
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(self.read("asr_picks.json")), ["dj_end", "dj_open", "dj_verdict"])
        self.assertFalse(self.read("asr_picks.json")["dj_open"]["needs_review"])
        self.assert_consistent()

    def test_a_broken_asr_notes_file_before_a_run_changes_nothing(self):
        (self.voice / "asr_picks.json").write_text('{"dj_open": {', encoding="utf-8")
        before = self.snapshot()
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("asr_picks.json 壞了", out)
        self.assertIn("移到別處", out)
        self.assertEqual(self.snapshot(), before)
        (self.voice / "asr_picks.json").unlink()
        self.assertEqual(self.tool("open")[0], 0)

    def test_a_line_recorded_with_another_voice_is_caught_by_its_digest(self):
        self.assertEqual(self.tool("open")[0], 0)
        self.assertEqual(sorted(self.read(tool.LEDGER)["voices"]), ["end", "open", "verdict"])
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a voice redesigned on the cloud machine")
        same = ref.stat().st_mtime
        for path in self.voice.rglob("*"):  # a whole out/ unpacked by colab film: every file at the same time
            os.utime(path, (same, same))
        before = self.snapshot()
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("open、end 是用另一個參考音念的", out)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.tool("verdict", "--same-voice")[0], 2)  # only the time check can be skipped

    def test_a_reference_put_back_by_copying_does_not_stop_lines_the_tool_recorded(self):
        self.assertEqual(self.tool("open")[0], 0)
        ref = self.film / "out" / "voice" / "ref_K.wav"
        later = ref.stat().st_mtime + 3600
        os.utime(ref, (later, later))  # the same voice copied back: newer than every take
        code, out = self.tool("verdict")
        self.assertEqual(code, 0, out)

    def test_a_whole_new_voice_recorded_upstream_is_not_called_another_voice(self):
        self.assertEqual(self.tool("open")[0], 0)
        (self.film / "out" / "voice" / "ref_K.wav").write_bytes(b"a new designed voice")
        for path in [*self.voice.glob("dj_*"), *self.voice.glob("cand/dj_*")]:  # the new-voice order: every line again
            path.unlink()
        self.script("make_battle.py", "dj")
        self.script("dj_align.py")
        code, out = self.tool("verdict")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_abandon_after_the_voice_changed_sets_aside_what_the_old_voice_recorded(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict")[0], 2)
        del os.environ["FAKE_FAIL"]
        others = {k: (self.voice / f"dj_{k}.wav").read_bytes() for k in ("open", "end")}
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a new designed voice")
        same = ref.stat().st_ctime + 60  # every file looks newer than the reference
        for path in self.voice.rglob("*"):  # unpacked at once: the times tell nothing
            os.utime(path, (same, same))
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertIn("移開", out)
        self.assertEqual(sorted(p.name for p in self.voice.rglob("dj_verdict*")), [])
        self.assertEqual({k: (self.voice / f"dj_{k}.wav").read_bytes() for k in ("open", "end")}, others)
        self.assertIsNone(json.loads((self.voice / tool.LEDGER).read_text(encoding="utf-8")).get("pending")
                          if (self.voice / tool.LEDGER).exists() else None)

    def test_abandon_after_the_voice_changed_keeps_a_take_of_the_new_voice(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict")[0], 2)
        del os.environ["FAKE_FAIL"]
        (self.film / "out" / "voice" / "ref_K.wav").write_bytes(b"a new designed voice")
        for path in self.voice.rglob("dj_verdict*"):  # the old voice cleared, verdict recorded again with the new one
            path.unlink()
        self.script("make_battle.py", "dj")
        take = (self.voice / "dj_verdict.wav").read_bytes()
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.voice / "dj_verdict.wav").read_bytes(), take)
        self.assertTrue(any(self.voice.glob("cand/dj_verdict_*")))

    def test_abandon_finds_what_was_there_in_the_first_backup(self):
        before = self.voice_files()
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        self.assertEqual(self.tool("open")[0], 2)  # a second attempt, a second backup folder
        self.assertEqual(len(self.backups()), 2)
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.voice_files(), before)

    def test_a_second_failed_attempt_still_names_the_lines_that_passed(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("open", "verdict")[0], 2)
        code, out = self.tool("open", "verdict")
        self.assertEqual(code, 2)
        self.assertIn("open 已經通過，留著", out)

    def test_a_broken_settings_file_says_what_to_do(self):
        (self.voice / tool.LEDGER).write_text('{"pending": ', encoding="utf-8")
        for args in (("open",), ("--abandon",)):
            code, out = self.tool(*args)
            self.assertEqual(code, 2)
            self.assertIn("移到別處", out)

    def test_abandon_after_the_voice_changed_sets_aside_the_untouched_take_it_wrote(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict nope=0.3")[0], 2)  # recorded, then the pause failed
        self.assertTrue((self.voice / "dj_verdict_orig.wav").exists())
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a new designed voice")
        same = ref.stat().st_ctime + 60  # every file looks newer than the reference
        for path in self.voice.rglob("*"):
            os.utime(path, (same, same))
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(p.name for p in self.voice.rglob("dj_verdict*")), [])

    def test_abandon_after_the_voice_changed_lists_takes_it_cannot_tell(self):
        os.environ["FAKE_ASR_CRASH"] = "1"
        self.assertEqual(self.tool("verdict")[0], 2)
        ledger = self.read(tool.LEDGER)
        del ledger["pending"]["made"]  # stopped while upstream was still recording: nothing noted yet
        ledger["pending"]["stage"] = "recording"
        (self.voice / tool.LEDGER).write_text(json.dumps(ledger), encoding="utf-8")
        left = {p.relative_to(self.voice).as_posix() for p in self.voice.rglob("dj_verdict*")}
        self.assertTrue(left)
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a real voice recording, copied in")
        month_ago = ref.stat().st_mtime - 30 * 86400
        os.utime(ref, (month_ago, month_ago))  # the copy kept the recording's own time: times cannot tell old from new
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual({p.relative_to(self.voice).as_posix() for p in self.voice.rglob("dj_verdict*")}, left)  # left as they are
        self.assertIn("認不出", out)
        for name in left:
            self.assertIn(name, out)
        self.assertIn("清掉 out/voice/ming 的 dj_*", out)
        self.assertFalse((self.voice / tool.LEDGER).exists())  # no settings before the run, none after giving it up

    def test_abandon_after_the_voice_changed_keeps_new_takes_copied_with_their_times(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict")[0], 2)
        del os.environ["FAKE_FAIL"]
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a new designed voice")
        for path in self.voice.rglob("dj_verdict*"):  # the old voice cleared, verdict recorded again with the new one
            path.unlink()
        self.script("make_battle.py", "dj")
        new = {p.relative_to(self.voice).as_posix(): p.read_bytes() for p in self.voice.rglob("dj_verdict*")}
        hour_ago = ref.stat().st_mtime - 3600
        for path in [ref, *self.voice.rglob("*")]:  # the folder copied keeping its times: st_ctime is now, the order is kept
            os.utime(path, (hour_ago + (0 if path == ref else 10), hour_ago + (0 if path == ref else 10)))
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual({p.relative_to(self.voice).as_posix(): p.read_bytes() for p in self.voice.rglob("dj_verdict*")}, new)

    def test_a_rebuild_stopped_right_after_it_began_keeps_a_take_a_person_approved(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        self.assertEqual(self.tool("open", "--allow-review")[0], 0)
        del os.environ["FAKE_FAIL"]
        begin = tool.Film.begin

        def stopped(film, *args, **kwargs):  # interrupted right after the progress was first saved
            begin(film, *args, **kwargs)
            raise KeyboardInterrupt

        with patch.object(tool.Film, "begin", stopped), self.assertRaises(KeyboardInterrupt):
            self.tool("--rebuild", "--pause", "open open1=0.3")
        code, out = self.tool("--rebuild")
        self.assertEqual(code, 0, out)
        self.assertIn("open", self.read(tool.LEDGER)["approved"])
        self.assert_consistent()

    def test_a_missing_untouched_alignment_midway_stops_before_cutting(self):
        self.assertEqual(self.tool("open", "--pause", "open open1=0.3")[0], 0)
        self.assertEqual(self.tool("verdict", "--pause", "verdict nope=0.3")[0], 2)  # recorded, then the pause failed
        (self.voice / "dj_align_orig.json").unlink()  # cleared by hand while the run was unfinished
        code, out = self.tool("verdict", "--pause", "verdict verdict1=0.3")
        self.assertEqual(code, 2, out)
        self.assertIn("dj_align_orig.json 不見了", out)
        self.assertIn("open", out.split("dj_align_orig.json 不見了", 1)[1])
        self.assertFalse((self.voice / "dj_align_orig.json").exists())  # not rebuilt from paused times

    def test_notes_of_other_lines_survive_a_broken_notes_file_set_aside_between_attempts(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        del os.environ["FAKE_FAIL"]
        (self.voice / "asr_picks.json").write_text('{"dj_', encoding="utf-8")
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("移到別處", out)
        (self.voice / "asr_picks.json").unlink()  # set aside as the message says
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(self.read("asr_picks.json")), ["dj_end", "dj_open", "dj_verdict"])

    def test_allow_review_cannot_keep_takes_whose_results_were_never_reported(self):
        os.environ["FAKE_FAIL"] = "verdict"
        with patch.object(tool, "settle", side_effect=KeyboardInterrupt):  # stopped right after upstream, before the results
            with self.assertRaises(KeyboardInterrupt):
                self.tool("verdict")
        self.assertEqual(self.read(tool.LEDGER)["pending"]["stage"], "recording")
        code, out = self.tool("verdict", "--allow-review")
        self.assertEqual(code, 2)
        self.assertIn("這次的 --allow-review 不算", out)
        self.assertIn("沒過聽寫：verdict", out)
        self.assertNotIn("verdict", self.read(tool.LEDGER)["approved"])
        code, out = self.tool("verdict", "--allow-review")  # reported now, and a person heard it
        self.assertEqual(code, 0, out)
        self.assertIn("verdict", self.read(tool.LEDGER)["approved"])

    def test_a_paused_line_keeps_its_voice_record_through_a_rebuild(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        self.assertEqual(self.tool("--rebuild", "--pause", "verdict verdict1=0.3")[0], 0)  # cut again: the take is the same
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a voice redesigned on the cloud machine")
        same = ref.stat().st_mtime
        for path in self.voice.rglob("*"):
            os.utime(path, (same, same))
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("verdict、end 是用另一個參考音念的", out)

    def test_abandon_after_the_voice_changed_sets_aside_an_old_take_put_back_and_leftovers(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict")[0], 2)
        first = self.backups()[0] / "out" / "voice" / "ming" / "dj_verdict.wav"
        shutil.copyfile(first, self.voice / "dj_verdict.wav")  # the take from before the run, put back by hand
        (self.voice / "dj_align.json.tmp").write_text("half", encoding="utf-8")  # left by an interrupted write
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a new designed voice")
        same = ref.stat().st_ctime + 60  # every file looks newer than the reference
        for path in self.voice.rglob("*"):
            os.utime(path, (same, same))
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertFalse((self.voice / "dj_verdict.wav").exists())
        self.assertEqual(list(self.voice.glob("*.tmp")), [])

    def test_a_rebuild_stopped_halfway_keeps_a_take_a_person_approved(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        self.assertEqual(self.tool("open", "--allow-review")[0], 0)
        del os.environ["FAKE_FAIL"]
        self.assertEqual(self.tool("--rebuild", "--pause", "open nope=0.3")[0], 2)
        code, out = self.tool("--rebuild", "--pause", "open open1=0.3")
        self.assertEqual(code, 0, out)
        self.assertIn("open", self.read(tool.LEDGER)["approved"])



if __name__ == "__main__":
    unittest.main()
