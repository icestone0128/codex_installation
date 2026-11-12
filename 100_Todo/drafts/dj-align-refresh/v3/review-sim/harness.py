"""Scenario runner for dj_redo.py against the independent re-enactment in lib/."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = HERE / "lib"
sys.path.insert(0, str(LIB))
import simlib as S  # noqa: E402

TOOL = Path(__file__).resolve().parents[1] / "scripts" / "dj_redo.py"  # v3 draft copy
PY = os.environ.get("SIM_PY", "/usr/bin/python3")  # Python 3.9.6
LINES = {"open": "歡迎來到對決現場", "switch": "換下一位上場", "verdict": "這題我不答你贏了", "end": "記得留言投票"}


class Film:
    def __init__(self, name, lines=None, tts=None):
        self.root = HERE / "runs" / name
        if self.root.exists():
            shutil.rmtree(self.root)
        self.sim = self.root / "sim"; self.sim.mkdir(parents=True)
        os.environ["SIM_DIR"] = str(self.sim)
        self.dir = self.root / "repo" / "pipeline" / "film"; self.dir.mkdir(parents=True)
        self.voice = self.dir / "out" / "voice" / "ming"
        self.lines = dict(lines or LINES)
        self.cfg = {"dj": {"lines": self.lines, "tts": dict(tts or {}), "voice_sample": "大家好我是主持人", "voice_design": "male 30s",
                           "voice_seed": 7}}
        self.write_cfg()
        for src, dst in (("fake_make_battle.py", "make_battle.py"), ("fake_dj_align.py", "dj_align.py"), ("fake_dj_pause.py", "dj_pause.py")):
            shutil.copyfile(LIB / src, self.dir / dst)
        self.env = dict(os.environ, SIM_DIR=str(self.sim), PYTHONPATH=str(LIB), PYTHONDONTWRITEBYTECODE="1")
        self.env.pop("ALLOW_REVIEW", None)
        self.env.pop("DJ_TTS", None)
        self.plan = {k: {} for k in self.lines}  # the pauses each line should end up with (truth kept by the harness)
        self.control({})

    def write_cfg(self):
        (self.dir / "battle.json").write_text(json.dumps(self.cfg, ensure_ascii=False, indent=1), encoding="utf-8")

    def control(self, data):
        (self.sim / "control.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def counters(self):
        p = self.sim / "counters.json"
        return json.loads(p.read_text()) if p.exists() else {}

    def up(self, *args, check=True):
        r = subprocess.run([PY, *args], cwd=str(self.dir), env=self.env, capture_output=True, text=True)
        if check and r.returncode:
            raise RuntimeError(f"upstream {args} failed: {r.stdout}{r.stderr}")
        return r

    def tool(self, *args, extra_env=None):
        env = dict(self.env, **(extra_env or {}))
        r = subprocess.run([PY, str(TOOL), str(self.dir), *args, "--python", PY], env=env, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def start(self):
        self.up("make_battle.py", "dj")
        self.up("dj_align.py")

    def manual_pause(self, key, *args):
        self.up("dj_pause.py", key, *args)
        self.plan[key] = S.parse_after(args)

    def read_json(self, name):
        return json.loads((self.voice / name).read_text(encoding="utf-8"))

    def text(self, key):
        return self.cfg["dj"]["tts"].get(key, self.lines[key])

    def voice_now(self):
        return S.lookup_file(self.dir / "out" / "voice" / "ref_K.wav")["voice"]

    def check(self, label, keys=None, after_manual=False):
        """Every line: untouched take is a real take of the current text and voice; paused file = pause of the take
        cut from the take's own alignment; dj_align_orig.json = take's alignment; dj_align.json = alignment of the file."""
        problems = []
        align = self.read_json("dj_align.json") if (self.voice / "dj_align.json").exists() else None
        orig_json = self.read_json("dj_align_orig.json") if (self.voice / "dj_align_orig.json").exists() else None
        for key in keys or self.lines:
            wav, kept = self.voice / f"dj_{key}.wav", self.voice / f"dj_{key}_orig.wav"
            take_path = kept if kept.exists() else wav
            info = S.lookup_file(take_path)
            if info is None:
                problems.append(f"{key}: untouched take {take_path.name} is not a raw take"); continue
            if "".join(S.chars(info["text"])) != "".join(S.chars(self.text(key))):
                problems.append(f"{key}: take text {info['text']} != current {self.text(key)}")
            if info["voice"] != self.voice_now():
                problems.append(f"{key}: take voice {info['voice']} != current {self.voice_now()}")
            T, sr = S.read_wav(take_path)
            alT = S.align(T, self.lines[key], sr)
            P = self.plan[key]
            cur, _ = S.read_wav(wav)
            if P:
                if not kept.exists():
                    problems.append(f"{key}: should be paused {P} but has no _orig.wav")
                exp, _ = S.pause(T, sr, alT, P)
                if cur != exp:
                    problems.append(f"{key}: paused audio differs from a correct cut of {P} (len {len(cur)} vs {len(exp)})")
            else:
                if kept.exists():
                    problems.append(f"{key}: no pause expected but dj_{key}_orig.wav exists")
                if cur != T:
                    problems.append(f"{key}: audio is not the untouched take")
            if orig_json is not None and not after_manual:
                if orig_json.get(key) != alT:
                    problems.append(f"{key}: dj_align_orig.json differs from the take's alignment")
            elif orig_json is None and P:
                problems.append(f"{key}: paused but no dj_align_orig.json")
            if align is not None and not after_manual:
                real = S.align(cur, self.lines[key], sr)
                got = align.get(key)
                if not got or len(got) != len(real) or any(abs(a[1] - b[1]) > 0.011 or abs(a[2] - b[2]) > 0.011 for a, b in zip(got, real)):
                    problems.append(f"{key}: dj_align.json does not match the file")
        print(("PASS " if not problems else "FAIL ") + label)
        for p in problems:
            print("    -", p)
        return not problems


def files(folder):
    return sorted(str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file())
