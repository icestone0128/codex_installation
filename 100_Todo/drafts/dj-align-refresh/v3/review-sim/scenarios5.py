import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import Film, S, files  # noqa: E402


def run(f, *args, extra_env=None):
    code, out = f.tool(*args, extra_env=extra_env)
    print(f"  $ dj_redo {' '.join(args)} -> exit {code}")
    print("    | " + "\n    | ".join(l for l in out.splitlines() if l.startswith(("[dj_redo] 重", "[dj_redo] 接著", "STOP"))))
    return code


def fix_tts(f, key, new):
    f.cfg["dj"]["tts"][key] = new
    f.write_cfg()


# V4. new voice; on the new voice one line fails ASR; user fixes it with dj_redo before --rebuild (doc order: dj, then --rebuild)
f = Film("v4")
f.start()
run(f, "verdict", "--pause", "verdict 不答=0.5")
print("  ledger before:", json.loads((f.voice / "pause_settings.json").read_text())["pauses"]["verdict"]["args"])
f.cfg["dj"]["voice_design"] = "female 40s"; f.write_cfg()
for p in [f.dir / "out" / "voice" / "ref_K.wav", *f.voice.glob("dj_*"), *f.voice.glob("cand/dj_*"), *f.voice.glob("cand_trunc/dj_*")]:
    p.unlink()
f.control({"asr_fail_texts": ["這題我不答你贏了"]})
r = f.up("make_battle.py", "dj", check=False)
print("  upstream dj on new voice exit", r.returncode)
f.control({})
fix_tts(f, "verdict", "這題我不答妳贏了")
run(f, "verdict")
print("  ledger after redo:", json.loads((f.voice / "pause_settings.json").read_text())["pauses"]["verdict"]["args"])
run(f, "--rebuild")
print("  verdict paused after rebuild:", (f.voice / "dj_verdict_orig.wav").exists())
