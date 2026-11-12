"""Re-enactment of upstream make_battle.py `dj` (DJ_TTS=ming) + tools/make_ming.py + breeze_tailfilter.py + asr_pick.py."""
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

import simlib as S

HERE = Path(__file__).resolve().parent
ARGS = sys.argv[1:]
CFG = json.loads((HERE / "battle.json").read_text(encoding="utf-8"))
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
DJ = CFG["dj"]
TIMING = OUT / "timing.json"
timing = json.loads(TIMING.read_text(encoding="utf-8")) if TIMING.exists() else {}
CTRL = S.load("control.json", {})


def voice_id():
    ref = OUT / "voice" / "ref_K.wav"
    info = S.lookup_file(ref)
    return info["voice"]


def trail(t):
    return t.rstrip("。！？!?…，,．. ") + "……"


def make_ming(spec):
    J = json.loads(spec.read_text(encoding="utf-8"))
    out = spec.parent / J["out_dir"]; (out / "cand").mkdir(parents=True, exist_ok=True)
    jobs = J["jobs"]; voice = voice_id()
    fail_gen = S.should_fail("make_ming_gen")

    def generate(job, k_from, k_to, ending=None):
        text = job["text"] if not ending else ending(job["text"])
        for k in range(k_from, k_to + 1):
            dst = out / "cand" / f"{job['name']}_s{k}.wav"
            if dst.exists() or (out / "cand_trunc" / dst.name).exists():
                continue
            a = S.gen_take(text, k, voice)
            S.register(a, {"text": text, "seed": k, "voice": voice, "name": job["name"]})
            S.write_wav(dst, a)
            if fail_gen:
                raise SystemExit("[ming] ComfyUI error (simulated)")

    def tailfilter():
        bad = out / "cand_trunc"; bad.mkdir(exist_ok=True)
        trunc = {tuple(x) for x in CTRL.get("trunc", [])}
        for f in sorted((out / "cand").glob("*.wav")):
            info = S.lookup_file(f) or {}
            if (S.chars(info.get("text", "")) and ("".join(S.chars(info["text"])), info["seed"]) in trunc):
                shutil.move(str(f), bad / f.name)

    def asr_ok(info, want):
        said = "".join(S.chars(info["text"]))
        if said in CTRL.get("asr_fail_texts", []):
            return False, "聽錯" + said
        return said == want, said

    def pick():
        res = {}
        for j in jobs:
            name = j["name"]; want = "".join(S.chars(j["text"])); rows = []
            for f in sorted((out / "cand").glob(f"{name}_s*.wav")):
                info = S.lookup_file(f)
                ok, asr = asr_ok(info, want)
                a, _ = S.read_wav(f)
                rows.append(dict(file=f.name, asr=asr, ok=ok, dur=round(len(a) / S.SR, 2)))
            if not rows:
                res[name] = dict(pick=None, n_ok=0, n=0, needs_review=True, cands=[])
                continue
            good = [r for r in rows if r["ok"]]
            if good:
                med = sorted(r["dur"] for r in good)[len(good) // 2]
                best = min(good, key=lambda r: abs(r["dur"] - med))
            else:
                best = min(rows, key=lambda r: abs(len(r["asr"]) - len(j["text"])))
            shutil.copyfile(out / "cand" / best["file"], out / f"{name}.wav")  # write_trimmed (already trimmed)
            res[name] = dict(pick=best["file"], n_ok=len(good), n=len(rows), needs_review=not good, cands=rows)
        (out / "asr_picks.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        return res

    for j in jobs:
        generate(j, 1, J.get("seeds", 4))
    tailfilter(); picks = pick()
    bad = [j for j in jobs if picks.get(j["name"], {}).get("needs_review")]
    if bad and J.get("extra_seeds", 4):
        for j in bad:
            generate(j, 101, 100 + J.get("extra_seeds", 4), ending=trail)
        tailfilter(); picks = pick()


def dj():
    vd = OUT / "voice"; vd.mkdir(exist_ok=True)
    if not (vd / "ref_K.wav").exists():
        voice = f"{DJ.get('voice_design', '')}#{DJ.get('voice_seed', 7)}"
        a = S.gen_take(DJ.get("voice_sample", "參考"), 0, voice)
        S.register(a, {"text": "ref", "seed": 0, "voice": voice})
        S.write_wav(vd / "ref_K.wav", a)
    mj = [dict(name=f"dj_{key}", text=DJ.get("tts", {}).get(key, text), ref_audio="voice/ref_K.wav", ref_text=DJ["voice_sample"])
          for key, text in DJ["lines"].items() if not (vd / "ming" / f"dj_{key}.wav").exists()]
    if not mj:
        return
    (OUT / "ming.json").write_text(json.dumps(dict(out_dir="voice/ming", seeds=4, extra_seeds=4, jobs=mj), ensure_ascii=False, indent=1),
                                   encoding="utf-8")
    make_ming(OUT / "ming.json")
    mp = json.loads((vd / "ming" / "asr_picks.json").read_text(encoding="utf-8"))
    bad = []
    for j in mj:
        p = mp.get(j["name"], {})
        best = next((c for c in p.get("cands", []) if c["file"] == p.get("pick")), {})
        print("pick", j["name"], j["text"], "→", p.get("pick"), best.get("asr", ""), flush=True)
        if p.get("needs_review"):
            bad.append(f"{j['name']}「{j['text']}」聽成「{best.get('asr', '')}」")
    if bad and os.environ.get("ALLOW_REVIEW") != "1":
        raise SystemExit("這幾句 Ming 候選聽寫都不對：" + "；".join(bad) + "（模擬上游訊息：刪 cand 再跑 dj；ALLOW_REVIEW=1 繼續）")


if __name__ == "__main__":
    want = [a for a in ARGS if not a.startswith("--")]
    assert want == ["dj"], want
    S.bump("make_battle")
    t0 = time.time(); dj()
    timing["dj"] = dict(sec=round(time.time() - t0, 1))
    TIMING.write_text(json.dumps(timing, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[stage] dj", flush=True)
