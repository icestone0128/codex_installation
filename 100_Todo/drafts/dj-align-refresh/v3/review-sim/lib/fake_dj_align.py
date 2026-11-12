"""Re-enactment of upstream dj_align.py: realign every line of battle.json dj.lines from out/voice/ming/dj_<key>.wav."""
import json
import re
import sys
from pathlib import Path

import simlib as S

HERE = Path(__file__).resolve().parent
CFG = json.loads((HERE / "battle.json").read_text(encoding="utf-8"))
M = HERE / "out" / "voice" / "ming"
if S.should_fail("dj_align"):
    raise SystemExit("FAILED (simulated dj_align crash)")
out = {}
for key, text in CFG["dj"]["lines"].items():
    a, sr = S.read_wav(M / f"dj_{key}.wav")
    out[key] = S.align(a, text, sr)
    print(key, len(out[key]), out[key][-1], flush=True)
(M / "dj_align.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
