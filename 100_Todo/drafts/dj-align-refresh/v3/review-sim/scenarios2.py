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


def gens(f):
    return f.counters().get("make_battle", 0)


# C0. control: the plain upstream way on a paused line gives a wrong cut (checker sensitivity)
f = Film("c0")
f.start()
f.manual_pause("verdict", "不答=0.5")
f.up("dj_align.py")
fix_tts(f, "verdict", "這題我不打你贏了")
for p in [f.voice / "dj_verdict.wav", *f.voice.glob("cand/dj_verdict_*"), *f.voice.glob("cand_trunc/dj_verdict_*")]:
    p.unlink()
f.up("make_battle.py", "dj"); f.up("dj_align.py"); f.up("dj_pause.py", "verdict", "不答=0.5"); f.up("dj_align.py")
print("(control, expected to FAIL:)")
f.check("c0 upstream way (should fail)")

# F1. ASR fails on one of two lines -> rerun after fixing tts; is the line that passed recorded again?
f = Film("f1")
f.start()
f.manual_pause("verdict", "不答=0.5")
f.up("dj_align.py")
fix_tts(f, "open", "歡迎來到對絕現場")
fix_tts(f, "switch", "換下一位上廠")
f.control({"asr_fail_texts": ["換下一位上廠"]})
out = run(f, "open", "switch", "--pause", "switch", expect=2, label="f1 ASR fails on switch", show=True)
open_take = S.lookup_file(f.voice / "dj_open.wav")
ok(open_take is not None and open_take["text"] == "歡迎來到對絕現場", "f1 open passed in run 1", str(open_take))
fix_tts(f, "switch", "換下一位上常")
c_before = f.counters().get("make_ming_gen", 0)
out = run(f, "open", "switch", label="f1 rerun after fixing switch", show=True)
picks = f.read_json("asr_picks.json")
ok("dj_open" not in picks, "f1 open (already passed) not recorded again", f"asr_picks has {sorted(picks)}")
rec(f, "f1 end state")

# F2. --allow-review keeps the take a person heard; ALLOW_REVIEW in the shell does not slip through
f = Film("f2")
f.start()
fix_tts(f, "open", "歡迎來到對絕現場")
f.control({"asr_fail_texts": ["歡迎來到對絕現場"]})
run(f, "open", expect=2, label="f2 ASR fails", extra_env={"ALLOW_REVIEW": "1"})
heard = (f.voice / "dj_open.wav").read_bytes()
run(f, "open", "--allow-review", label="f2 --allow-review keeps heard take", extra_env={"ALLOW_REVIEW": "1"})
ok((f.voice / "dj_open.wav").read_bytes() == heard, "f2 kept exactly the heard take")
rec(f, "f2 end state")
picks = f.read_json("asr_picks.json")
ok(picks.get("dj_open", {}).get("needs_review") is True, "f2 asr_picks still says needs_review after approval (colab audio will block)")

# F2b. --allow-review on the first run (no failure yet) with multi-key
f = Film("f2b")
f.start()
fix_tts(f, "open", "歡迎來到對絕現場")
f.control({"asr_fail_texts": ["歡迎來到對絕現場"]})
run(f, "open", "--allow-review", label="f2b first run --allow-review")
rec(f, "f2b end state")

# F3. dj_align fails right after dj -> rerun continues without recording again
f = Film("f3")
f.start()
f.manual_pause("verdict", "不答=0.5")
f.up("dj_align.py")
fix_tts(f, "verdict", "這題我不打你贏了")
n = f.counters().get("dj_align", 0)
f.control({"fail": {"dj_align": [n + 1]}})
run(f, "verdict", "--pause", "verdict 不答=0.5", expect=2, label="f3 align fails")
g = gens(f)
run(f, "verdict", label="f3 rerun (no --pause again)")
ok(gens(f) == g, "f3 not recorded again")
rec(f, "f3 end state")

# F4. dj_pause fails on the 2nd line of a multi-line redo, after copying its originals
f = Film("f4")
f.start()
f.manual_pause("verdict", "不答=0.5"); f.up("dj_align.py")
f.manual_pause("switch", "下一位=0.4"); f.up("dj_align.py")
fix_tts(f, "verdict", "這題我不打你贏了"); fix_tts(f, "switch", "換下一位上常")
n = f.counters().get("dj_pause", 0)
f.control({"fail": {"dj_pause": [n + 2]}})
run(f, "switch", "verdict", "--pause", "verdict 不答=0.5", "--pause", "switch 下一位=0.4", expect=2, label="f4 2nd pause fails")
g = gens(f)
run(f, "switch", "verdict", label="f4 rerun")
ok(gens(f) == g, "f4 not recorded again")
rec(f, "f4 end state")

# F5. wrong word in --pause -> fix it on the rerun
f = Film("f5")
f.start()
fix_tts(f, "open", "歡迎來到對絕現場")
run(f, "open", "--pause", "open 不存在=0.3", expect=2, label="f5 bad word")
run(f, "open", "--pause", "open 現場=0.3", label="f5 fixed word")
f.plan["open"] = {"現場": 0.3}
rec(f, "f5 end state")

# F6. make_battle crashes mid-generation (ComfyUI error) -> rerun
f = Film("f6")
f.start()
f.manual_pause("verdict", "不答=0.5"); f.up("dj_align.py")
fix_tts(f, "verdict", "這題我不打你贏了")
n = f.counters().get("make_ming_gen", 0)
f.control({"fail": {"make_ming_gen": [n + 1]}})
run(f, "verdict", "--pause", "verdict 不答=0.5", expect=2, label="f6 dj crashes")
run(f, "verdict", label="f6 rerun without --pause")
rec(f, "f6 end state")

# F7. truncated candidates (cand_trunc) of the line are moved aside too
f = Film("f7")
f.control({"trunc": [["歡迎來到對決現場", 1], ["歡迎來到對決現場", 2]]})
f.start()
fix_tts(f, "open", "歡迎來到對絕現場")
run(f, "open")
left = sorted(p.name for p in f.voice.glob("cand*/dj_open_*") if S.lookup_file(p)["text"] != "歡迎來到對絕現場")
ok(not left, "f7 no old candidates left", str(left))
rec(f, "f7 end state")

# F8. interrupted between moving files and saving pending (simulate: files moved, no ledger) -> pause lost?
f = Film("f8")
f.start()
run(f, "verdict", "--pause", "verdict 不答=0.5")
f.plan["verdict"] = {"不答": 0.5}
fix_tts(f, "verdict", "這題我不打你贏了")
bk = f.dir.parent / "manual_bk"; bk.mkdir()
for p in [f.voice / "dj_verdict.wav", f.voice / "dj_verdict_orig.wav"]:
    shutil.move(str(p), bk / p.name)
out = run(f, "verdict", label="f8 rerun after an interrupted move", show=True)
f.check("f8 end state (pause should still be there)")

print("\nTOTAL", sum(results), "/", len(results))
