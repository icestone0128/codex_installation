"""Re-enactment of upstream dj_pause.py (same file handling, same cut and shift rules)."""
import json
import shutil
import sys
from pathlib import Path

import simlib as S

M = Path(__file__).resolve().parent / "out" / "voice" / "ming"
if len(sys.argv) < 3:
    sys.exit(__doc__)
KEY = sys.argv[1]
AFTER = {a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[2:]}
src, orig = M / f"dj_{KEY}.wav", M / f"dj_{KEY}_orig.wav"
if not orig.exists():
    shutil.copy(src, orig)
al_p, al_o = M / "dj_align.json", M / "dj_align_orig.json"
if not al_o.exists():
    shutil.copy(al_p, al_o)
if S.should_fail("dj_pause"):
    raise SystemExit("Traceback (simulated librosa crash)")
x, sr = S.read_wav(orig)
al = json.loads(al_o.read_text(encoding="utf-8"))
y, new = S.pause(x, sr, al[KEY], AFTER)
S.write_wav(src, y, sr)
al[KEY] = new
al_p.write_text(json.dumps(al, ensure_ascii=False, indent=0), encoding="utf-8")
print("長度", round(len(x) / sr, 2), "→", round(len(y) / sr, 2))
