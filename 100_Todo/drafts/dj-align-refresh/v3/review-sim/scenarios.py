import json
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


def run(f, *args, expect=0, label="", extra_env=None):
    code, out = f.tool(*args, extra_env=extra_env)
    ok(code == expect, f"{label or ' '.join(args)} -> exit {code}", out[-1500:])
    return out


def fix_tts(f, key, new):
    f.cfg["dj"]["tts"][key] = new
    f.write_cfg()


# 1. no pauses, redo one line
f = Film("s1")
f.start()
fix_tts(f, "open", "歡迎來到對絕現場")
run(f, "open")
rec(f, "s1 no pauses, redo open")
f.manual_pause("open", "對決=0.4")
f.up("dj_align.py")
rec(f, "s1 manual pause afterwards")

# 2. one paused line, redo that line with --pause, then again remembered
f = Film("s2")
f.start()
f.manual_pause("verdict", "不答=0.5")
f.up("dj_align.py")
fix_tts(f, "verdict", "這題我不打你贏了")
out = run(f, "verdict", expect=2, label="s2 redo paused line without --pause stops")
ok(not any(p.name.startswith(".dj_redo") for p in f.dir.parent.iterdir()), "s2 nothing moved before stopping")
run(f, "verdict", "--pause", "verdict 不答=0.5")
rec(f, "s2 redo paused verdict with --pause")
fix_tts(f, "verdict", "這題我不答你贏勒")
run(f, "verdict", label="s2 second redo remembered")
rec(f, "s2 redo verdict again (remembered)")
f.manual_pause("verdict", "這題=0.3", "你贏=0.6")
f.up("dj_align.py")
rec(f, "s2 manual re-pause afterwards")

# 3. one paused line, redo another (unpaused) line
f = Film("s3")
f.start()
f.manual_pause("verdict", "不答=0.5")
f.up("dj_align.py")
fix_tts(f, "open", "歡迎來到對絕現場")
run(f, "open")
rec(f, "s3 redo open, verdict stays paused")
f.manual_pause("verdict", "這題=0.3")
f.up("dj_align.py")
rec(f, "s3 manual re-pause verdict afterwards")
f.manual_pause("open", "來到=0.3")
f.up("dj_align.py")
rec(f, "s3 manual pause of re-recorded open afterwards")

# 4. many paused lines, redo a paused + an unpaused one together; add a new pause to the unpaused one
f = Film("s4")
f.start()
f.manual_pause("verdict", "不答=0.5")
f.up("dj_align.py")
f.manual_pause("switch", "下一位=0.4")
f.up("dj_align.py")
f.manual_pause("end", "留言=0.3")
f.up("dj_align.py")
fix_tts(f, "verdict", "這題我不打你贏了")
fix_tts(f, "open", "歡迎來到對絕現場")
run(f, "verdict", "open", "--pause", "verdict 不答=0.5 你贏=0.4", "--pause", "open 歡迎=0.3")
f.plan["verdict"] = {"不答": 0.5, "你贏": 0.4}; f.plan["open"] = {"歡迎": 0.3}
rec(f, "s4 redo verdict+open with several paused lines")
f.manual_pause("switch", "換下=0.3")
f.up("dj_align.py")
rec(f, "s4 manual re-pause switch afterwards")

# 5. upstream-way re-record of an unpaused line, then dj_redo of another line
f = Film("s5")
f.start()
f.manual_pause("verdict", "不答=0.5")
f.up("dj_align.py")
fix_tts(f, "open", "歡迎來到對絕現場")
for p in [f.voice / "dj_open.wav", *f.voice.glob("cand/dj_open_*"), *f.voice.glob("cand_trunc/dj_open_*")]:
    p.unlink()
f.up("make_battle.py", "dj")
f.up("dj_align.py")
run(f, "switch")
rec(f, "s5 other line re-recorded the upstream way, then redo switch")
f.manual_pause("open", "來到=0.3")
f.up("dj_align.py")
rec(f, "s5 manual pause of upstream-re-recorded open afterwards")

# 6. pause changed by hand after the tool -> must ask again
f = Film("s6")
f.start()
f.manual_pause("verdict", "不答=0.5")
f.up("dj_align.py")
run(f, "verdict", "--pause", "verdict 不答=0.5")
f.manual_pause("verdict", "你贏=0.7")
f.up("dj_align.py")
before = files(f.voice)
run(f, "verdict", expect=2, label="s6 changed by hand -> asks for --pause")
ok(files(f.voice) == before, "s6 nothing touched")
fix_tts(f, "open", "歡迎來到對絕現場")
run(f, "open", label="s6 redo another line keeps the hand pause")
rec(f, "s6 hand pause on verdict intact after redo open")

# 7. same digest after a hand re-run with the same settings
f = Film("s7")
f.start()
run(f, "verdict", "--pause", "verdict 不答=0.5")
f.plan["verdict"] = {"不答": 0.5}
f.up("dj_pause.py", "verdict", "不答=0.5")
f.up("dj_align.py")
fix_tts(f, "verdict", "這題我不打你贏了")
run(f, "verdict", label="s7 remembered after identical hand run")
rec(f, "s7")

print("\nTOTAL", sum(results), "/", len(results))
