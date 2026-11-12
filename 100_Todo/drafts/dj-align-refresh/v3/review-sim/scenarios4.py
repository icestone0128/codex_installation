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


# P1. remove the pause of a paused line during a redo
f = Film("p1")
f.start()
f.manual_pause("verdict", "不答=0.5"); f.up("dj_align.py")
f.manual_pause("end", "留言=0.4"); f.up("dj_align.py")
fix_tts(f, "verdict", "這題我不打你贏了")
run(f, "verdict", "--pause", "verdict")
f.plan["verdict"] = {}
rec(f, "p1 pause removed")
f.manual_pause("end", "記得=0.3"); f.up("dj_align.py")
rec(f, "p1 manual re-pause of end after")

# P2. a new line (no recording yet) is in battle.json while redoing another line, and that new line fails ASR
f = Film("p2")
f.start()
f.lines["intro2"] = "現在開始"
f.cfg["dj"]["lines"] = f.lines; f.write_cfg()
f.plan["intro2"] = {}
f.control({"asr_fail_texts": ["現在開始"]})
fix_tts(f, "open", "歡迎來到對絕現場")
out = run(f, "open", expect=2, label="p2 run stops because the extra line failed", show=True)
out = run(f, "open", expect=None, label="p2 rerun", show=True)
picks = f.read_json("asr_picks.json")
ok(picks.get("dj_intro2", {}).get("needs_review") is True or not (f.voice / "dj_intro2.wav").exists(),
   "p2 failed extra line still flagged (or absent) after rerun", f"asr_picks keys={sorted(picks)}")

# P3. resume after ASR fail, user ALSO changed the --pause on the rerun (given overrides pending plan)
f = Film("p3")
f.start()
f.manual_pause("verdict", "不答=0.5"); f.up("dj_align.py")
fix_tts(f, "verdict", "這題我不打你贏了")
f.control({"asr_fail_texts": ["這題我不打你贏了"]})
run(f, "verdict", "--pause", "verdict 不答=0.5", expect=2, label="p3 ASR fail")
f.control({})
fix_tts(f, "verdict", "這題我不答妳贏了")
run(f, "verdict", "--pause", "verdict 你贏=0.6", label="p3 rerun with a different pause")
f.plan["verdict"] = {"你贏": 0.6}
rec(f, "p3 end state")

# P4. resume after dj stage when the user then gives --allow-review although the take passed meanwhile? (no-op)
# P5. pending from a redo, then user tries a different key set -> blocked; abandoning per message (delete pending) is safe?
f = Film("p5")
f.start()
f.manual_pause("verdict", "不答=0.5"); f.up("dj_align.py")
fix_tts(f, "verdict", "這題我不打你贏了")
f.control({"asr_fail_texts": ["這題我不打你贏了"]})
run(f, "verdict", "--pause", "verdict 不答=0.5", expect=2, label="p5 ASR fail")
out = run(f, "open", expect=2, label="p5 other key blocked", show=True)
led = json.loads((f.voice / "pause_settings.json").read_text())
led.pop("pending"); (f.voice / "pause_settings.json").write_text(json.dumps(led))
f.control({})
out = run(f, "verdict", expect=None, label="p5 after abandoning pending, redo verdict without --pause", show=True)

# P6. dry-run of a redo prints the plan and moves nothing
f = Film("p6")
f.start()
f.manual_pause("verdict", "不答=0.5"); f.up("dj_align.py")
before = files(f.voice)
run(f, "verdict", "--pause", "verdict 不答=0.5", "--dry-run", show=True)
ok(files(f.voice) == before and not (f.dir.parent / ".dj_redo_backup").exists(), "p6 dry-run touched nothing")

# P7. Ctrl-C style: tool killed during make_battle (pending stage dj saved), rerun with --allow-review although no failure
f = Film("p7")
f.start()
fix_tts(f, "open", "歡迎來到對絕現場")
n = f.counters().get("make_ming_gen", 0)
f.control({"fail": {"make_ming_gen": [n + 1]}})
run(f, "open", expect=2, label="p7 crash in dj")
out = run(f, "open", "--allow-review", label="p7 rerun with --allow-review after a crash (no take exists)", expect=None, show=True)
f.check("p7 state")

print("\nTOTAL", sum(results), "/", len(results))
