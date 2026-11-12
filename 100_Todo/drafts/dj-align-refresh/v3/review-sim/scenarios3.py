import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import Film, S, files  # noqa: E402

results = []


def ok(cond, label, detail=""):
    print(("PASS " if cond else "FAIL ") + label + (f"  [{detail}]" if detail and not cond else ""))
    results.append(cond)


def rec(f, label, **kw):
    results.append(f.check(label, **kw))


def run(f, *args, expect=0, label="", extra_env=None, show=False):
    code, out = f.tool(*args, extra_env=extra_env)
    ok(code == expect, f"{label or ' '.join(args)} -> exit {code}", out[-1800:])
    if show:
        print("    | " + "\n    | ".join(l for l in out.splitlines() if l.startswith(("[dj_redo]", "STOP"))))
    return out


def fix_tts(f, key, new):
    f.cfg["dj"]["tts"][key] = new
    f.write_cfg()


def old_note_clear(f, key):
    """0.1.x note for a film that ran dj_pause.py: forget dj_<key>.wav, cands, dj_align.json, dj_<key>_orig.wav, dj_align_orig.json."""
    for p in [f.voice / f"dj_{key}.wav", *f.voice.glob(f"cand/dj_{key}_*"), *f.voice.glob(f"cand_trunc/dj_{key}_*"),
              f.voice / "dj_align.json", f.voice / f"dj_{key}_orig.wav", f.voice / "dj_align_orig.json"]:
        if p.exists():
            p.unlink()


# R1. old note: cleared dj_align_orig.json, not rebuilt yet -> blocked, --rebuild repairs
f = Film("r1")
f.start()
f.manual_pause("verdict", "不答=0.5"); f.up("dj_align.py")
f.manual_pause("end", "留言=0.4"); f.up("dj_align.py")
fix_tts(f, "switch", "換下一位上常")
old_note_clear(f, "switch")
f.plan["switch"] = {}
f.up("make_battle.py", "dj")
f.up("dj_align.py")
run(f, "open", expect=2, label="r1 blocked before rebuild", show=True)
run(f, "--rebuild", "--pause", "verdict 不答=0.5", "--pause", "end 留言=0.4", show=True)
rec(f, "r1 after rebuild")
f.manual_pause("verdict", "這題=0.3"); f.up("dj_align.py")
rec(f, "r1 manual pause after rebuild")

# R2. old note: cleared and REBUILT (re-paused switch the old way, which copies the paused dj_align.json) -> detected?
for sec in (0.5, 0.25):
    f = Film(f"r2_{sec}")
    f.start()
    f.manual_pause("verdict", f"不答={sec}"); f.up("dj_align.py")
    fix_tts(f, "switch", "換下一位上常")
    old_note_clear(f, "switch")
    f.up("make_battle.py", "dj")
    f.up("dj_align.py")
    f.manual_pause("switch", "下一位=0.3")  # copies dj_align.json (verdict paused) into dj_align_orig.json
    f.up("dj_align.py")
    code, out = f.tool("open")
    ok(code == 2 and "--rebuild" in out, f"r2 rebuilt orig json with verdict pause {sec}s detected", out[-600:])
    if code == 0:
        f.check(f"r2_{sec} state after an undetected redo")
        f.manual_pause("verdict", "你贏=0.4")
        f.check(f"r2_{sec} manual re-pause of verdict after undetected redo (cut position)", keys=["verdict"])

# R2c. pause right before the last word only (last word shifts by sec)
f = Film("r2c")
f.start()
f.manual_pause("verdict", "你贏=0.12")  # a short pause
f.up("dj_align.py")
old_note_clear(f, "switch")
f.up("make_battle.py", "dj"); f.up("dj_align.py")
f.manual_pause("switch", "下一位=0.3"); f.up("dj_align.py")
code, out = f.tool("open")
ok(code == 2, "r2c short pause (0.12 s) rebuilt orig json detected", out[-400:])

# R3. --rebuild fails halfway, rerun with only the broken setting
f = Film("r3")
f.start()
f.manual_pause("verdict", "不答=0.5"); f.up("dj_align.py")
f.manual_pause("end", "留言=0.4"); f.up("dj_align.py")
run(f, "--rebuild", "--pause", "verdict 不答=0.5", "--pause", "end 沒有=0.4", expect=2, label="r3 rebuild fails on end")
run(f, "--rebuild", "--pause", "end 留言=0.4", label="r3 rerun", show=True)
rec(f, "r3 end state")

# R3b. --rebuild fails at the dj_align right after moving originals back
f = Film("r3b")
f.start()
f.manual_pause("verdict", "不答=0.5"); f.up("dj_align.py")
f.manual_pause("end", "留言=0.4"); f.up("dj_align.py")
n = f.counters().get("dj_align", 0)
f.control({"fail": {"dj_align": [n + 1]}})
run(f, "--rebuild", "--pause", "verdict 不答=0.5", "--pause", "end 留言=0.4", expect=2, label="r3b rebuild align fails")
run(f, "--rebuild", label="r3b rerun", show=True)
rec(f, "r3b end state")

# R3c. --rebuild fails in the 2nd dj_pause (after the first line was re-paused)
f = Film("r3c")
f.start()
f.manual_pause("verdict", "不答=0.5"); f.up("dj_align.py")
f.manual_pause("end", "留言=0.4"); f.up("dj_align.py")
n = f.counters().get("dj_pause", 0)
f.control({"fail": {"dj_pause": [n + 2]}})
run(f, "--rebuild", "--pause", "verdict 不答=0.5", "--pause", "end 留言=0.4", expect=2, label="r3c rebuild 2nd pause fails")
run(f, "--rebuild", label="r3c rerun", show=True)
rec(f, "r3c end state")

# V1. new DJ voice: dry-run lists hand pauses; clear dj_* + ref; dj; --rebuild
f = Film("v1")
f.start()
f.manual_pause("end", "留言=0.4"); f.up("dj_align.py")  # by hand, never recorded
run(f, "verdict", "--pause", "verdict 不答=0.5")
f.plan["verdict"] = {"不答": 0.5}
out = run(f, "--rebuild", "--dry-run", expect=2, label="v1 dry-run before clearing names hand pauses", show=True)
run(f, "--rebuild", "--dry-run", "--pause", "end 留言=0.4", label="v1 dry-run with end given", show=True)
f.cfg["dj"]["voice_design"] = "female 40s"; f.write_cfg()
for p in [f.dir / "out" / "voice" / "ref_K.wav", *f.voice.glob("dj_*"), *f.voice.glob("cand/dj_*"), *f.voice.glob("cand_trunc/dj_*")]:
    p.unlink()
f.up("make_battle.py", "dj")
run(f, "--rebuild", "--pause", "end 留言=0.4", show=True)
rec(f, "v1 after new voice + rebuild")
f.manual_pause("verdict", "你贏=0.3"); f.up("dj_align.py")
rec(f, "v1 manual pause after")

# V2. new voice, user forgot the hand pause -> only recorded ones come back, says so
f = Film("v2")
f.start()
f.manual_pause("end", "留言=0.4"); f.up("dj_align.py")
run(f, "verdict", "--pause", "verdict 不答=0.5")
f.plan["verdict"] = {"不答": 0.5}
f.cfg["dj"]["voice_design"] = "female 40s"; f.write_cfg()
for p in [f.dir / "out" / "voice" / "ref_K.wav", *f.voice.glob("dj_*"), *f.voice.glob("cand/dj_*"), *f.voice.glob("cand_trunc/dj_*")]:
    p.unlink()
f.up("make_battle.py", "dj")
f.plan["end"] = {}
out = run(f, "--rebuild", show=True)
rec(f, "v2 end pause gone (as documented), verdict back")

# V3. new voice, ASR fails for one line on the new voice, then --rebuild ... then dj_redo of that line
f = Film("v3")
f.start()
run(f, "verdict", "--pause", "verdict 不答=0.5")
f.plan["verdict"] = {"不答": 0.5}
f.cfg["dj"]["voice_design"] = "female 40s"; f.write_cfg()
for p in [f.dir / "out" / "voice" / "ref_K.wav", *f.voice.glob("dj_*"), *f.voice.glob("cand/dj_*"), *f.voice.glob("cand_trunc/dj_*")]:
    p.unlink()
f.up("make_battle.py", "dj")
run(f, "--rebuild", show=True)
rec(f, "v3 after rebuild")
fix_tts(f, "verdict", "這題我不打你贏了")
run(f, "verdict", label="v3 redo verdict (remembered after rebuild)", show=True)
rec(f, "v3 after redo")

# B1. backups: everything moved is recoverable, nothing inside the film folder
f = Film("b1")
f.start()
f.manual_pause("verdict", "不答=0.5"); f.up("dj_align.py")
before = {p.relative_to(f.dir).as_posix(): p.read_bytes() for p in f.voice.rglob("*") if p.is_file()}
fix_tts(f, "verdict", "這題我不打你贏了")
run(f, "verdict", "--pause", "verdict 不答=0.5")
bk = [d for d in (f.dir.parent / ".dj_redo_backup" / "film").iterdir()]
saved = {p.relative_to(bk[0]).as_posix(): p.read_bytes() for p in bk[0].rglob("*") if p.is_file()}
lost = [k for k, v in before.items() if not (f.dir / k).is_file() or (f.dir / k).read_bytes() != v]
lost_unsaved = [k for k in lost if saved.get(k) != before[k]]
ok(not lost_unsaved, "b1 every changed/moved file has a backup copy", str(lost_unsaved))
ok(not list(f.dir.rglob(".dj_redo_backup")), "b1 no backup inside the film folder")

print("\nTOTAL", sum(results), "/", len(results))
