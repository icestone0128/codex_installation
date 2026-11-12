"""Independent re-enactment of the upstream battle template's DJ audio steps, standard library only.

Audio model: each spoken character is a sine burst; silence between characters. The aligner finds the bursts and reports
each character's end 0.03 s early (like a real forced aligner). tail_end() finds the real end of a burst, like upstream.
"""
import array
import json
import math
import os
import re
import wave
import zlib
from pathlib import Path

SR = 16000
HOP = 0.01
PUNCT = r"[，。！？；：、《》「」\s…,.!?]"


def sim_dir():
    return Path(os.environ["SIM_DIR"])


def load(name, default):
    p = sim_dir() / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def save(name, data):
    (sim_dir() / name).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def bump(counter):
    c = load("counters.json", {})
    c[counter] = c.get(counter, 0) + 1
    save("counters.json", c)
    return c[counter]


def should_fail(counter):
    n = bump(counter)
    return n in load("control.json", {}).get("fail", {}).get(counter, [])


def chars(text):
    return [c for c in re.sub(PUNCT, "", re.sub(r"\[[^\]]*\]", "", text))]


def read_wav(path):
    with wave.open(str(path), "rb") as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2
        a = array.array("h")
        a.frombytes(w.readframes(w.getnframes()))
        return a, w.getframerate()


def write_wav(path, samples, sr=SR):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(samples.tobytes())


def gen_take(text, seed, voice):
    """A Ming take: deterministic from (text, seed, voice). Returns samples."""
    h = zlib.crc32(f"{text}|{seed}|{voice}".encode("utf-8"))
    freq = 150 + h % 997 / 3.0
    amp = 5000 + (h >> 7) % 5000
    out = array.array("h", [0] * int(0.08 * SR))
    cs = chars(text)
    for i, _ in enumerate(cs):
        d = 0.15 + 0.01 * ((h + i * 7) % 8)
        n = int(round(d * SR))
        out.extend(int(amp * math.sin(2 * math.pi * freq * (k + 1) / SR)) or 1 for k in range(n))
        if i < len(cs) - 1:
            out.extend([0] * int(round((0.07 + 0.01 * (((h >> 3) + i) % 3)) * SR)))
    out.extend([0] * int(0.15 * SR))
    return out


def register(samples, info):
    import hashlib
    reg = load("registry.json", {})
    key = hashlib.sha256(samples.tobytes()).hexdigest()
    if key in reg and reg[key] != info:
        print("REGISTRY COLLISION", reg[key], info, flush=True)
    reg[hashlib.sha256(samples.tobytes()).hexdigest()] = info
    save("registry.json", reg)


def lookup_file(path):
    import hashlib
    a, _ = read_wav(path)
    return load("registry.json", {}).get(hashlib.sha256(a.tobytes()).hexdigest())


def bursts(samples, sr=SR):
    """[(start_s, end_s)] of non-zero runs, merging gaps shorter than 30 ms."""
    res, start, last, gap = [], None, None, int(0.03 * sr)
    for i, v in enumerate(samples):
        if v != 0:
            if start is None:
                start = i
            elif i - last > gap:
                res.append((start, last))
                start = i
            last = i
    if start is not None:
        res.append((start, last))
    return [(s / sr, (e + 1) / sr) for s, e in res]


def align(samples, text, sr=SR):
    """Like dj_align.py's stable-ts call: one word per character, end reported 0.03 s early."""
    clean = re.sub(r"[，。！？；：、《》「」\s]", " ", text)
    cs = [c for c in clean if c.strip()]
    bs = bursts(samples, sr)
    out = []
    for i, c in enumerate(cs):
        if i < len(bs):
            s, e = bs[i]
        else:  # a real aligner squeezes leftover characters at the end
            s = e = bs[-1][1] if bs else 0.0
        out.append([c, round(s, 2), round(max(s, e - 0.03), 2)])
    return out


def levels(m, sr):
    h, w = int(HOP * sr), int(0.02 * sr)
    res = []
    for i in range(0, max(1, len(m) - w), h):
        seg = m[i:i + w]
        rms = math.sqrt(sum((v / 32768.0) ** 2 for v in seg) / max(1, len(seg)))
        res.append(20 * math.log10(rms + 1e-9))
    return res


def tail_end(m, sr, t, limit=0.5, floor=-42.0):
    a = max(0, int((t - 0.05) * sr)); b = min(len(m), int((t + limit) * sr))
    seg = m[a:b]
    if len(seg) < int(0.1 * sr):
        return t
    lv = levels(seg, sr)
    vf = [x > -30 for x in lv]  # stand-in for pyin's voiced flag
    n = min(len(vf), len(lv))
    for i in range(n - 3):
        if not vf[i] and all(lv[i + k] < floor for k in range(3)):
            if any(vf[k] and lv[k] > -48 for k in range(i + 3, min(n, i + 16))):
                continue
            return (a + i * HOP * sr) / sr
    return (a + min(range(n), key=lambda i: lv[i]) * HOP * sr) / sr


def pause(x, sr, entry, after):
    """Port of dj_pause.py's cut: x = untouched take, entry = al_o[KEY]. Returns (new samples, new entry)."""
    words = [w for w in entry if w[0].strip()]
    txt = "".join(w[0] for w in words)
    cuts = []
    for phrase, sec in after.items():
        pos = txt.index(phrase) + len(phrase)
        n = 0
        for w in words:
            n += len(w[0])
            if n >= pos:
                cuts.append((w[2], sec, w[0])); break
    cuts.sort()
    parts, last = [], 0
    for t, sec, w in cuts:
        c = int(tail_end(x, sr, t, limit=min(.5, sec - .08)) * sr)
        parts.append(x[last:c]); parts.append(array.array("h", [0] * int(sec * sr))); last = c
    parts.append(x[last:])
    out = array.array("h")
    for p in parts:
        out.extend(p)
    new = []
    for w in entry:
        add = sum(sec for t, sec, _ in cuts if w[1] >= t - .02)
        new.append([w[0], round(w[1] + add, 2), round(w[2] + add, 2)])
    return out, new


def parse_after(args):
    return {a.split("=")[0]: float(a.split("=")[1]) for a in args}
