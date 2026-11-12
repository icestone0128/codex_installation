#!/usr/bin/env python3
"""Refresh dj_align_orig.json after re-recording DJ lines of a rap battle film.

The upstream battle template's dj_pause.py copies out/voice/ming/dj_align.json to dj_align_orig.json once, the first
time any line gets a pause. From then on it cuts every pause from that copy and rewrites the whole dj_align.json from
it, updating only the line it was run on. A line that is re-recorded and re-aligned with dj_align.py therefore keeps its
old times in dj_align_orig.json, and the next dj_pause.py run on any line puts those old times back into dj_align.json.
This tool copies the new times of the re-recorded lines from dj_align.json into dj_align_orig.json, after a backup.

Usage: python3 dj_align_refresh.py <film folder> <key> [<key> ...] [--dry-run] [--aligned]
The film folder is relative to the current directory (pipeline/<name> from the upstream copy) or absolute. The keys
are the names under dj.lines in battle.json (open, verdict, ...); a dj_ prefix is accepted. --aligned skips only the
check that a line's times still look like the old take's (use it when dj_align.py was re-run and the new take happens to
be later at every word).
Standard library only, so it runs from any Python 3.9 or later, inside or outside the Voice environment.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import shutil
import struct
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Without an old copy to compare with, dj_align.json must be written at least this many seconds after the re-recorded
# line: dj_align.py loads a Whisper model first, while unpacking a zip pulled from Colab stamps both within a moment.
MIN_GAP = 2
# dj_pause.py rounds times to 0.01 s; a line whose times only moved later by steps (the pauses) is the old take.
TIME_SLACK = 0.02
# How far the last word of a line may end past the end of its untouched recording before its times count as paused ones.
END_SLACK = 0.15
# Which recording each refreshed line's times came from (sha256), next to the alignment files.
LEDGER = "dj_align_refresh.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fail(message: str) -> int:
    print(f"STOP：{message}")
    return 2


def read_object(path: Path) -> tuple[dict | None, str | None]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return None, f"讀不了 {path.name}：{exc}"
    if not isinstance(data, dict):
        return None, f"{path.name} 的格式不對（要是物件）"
    return data, None


def wav_seconds(path: Path) -> float | None:
    """Length of a RIFF/WAVE file from its fmt and data chunks (PCM or float), or None when it cannot be read."""
    try:
        with path.open("rb") as handle:
            if handle.read(4) != b"RIFF":
                return None
            handle.read(4)
            if handle.read(4) != b"WAVE":
                return None
            rate = block = None
            while True:
                head = handle.read(8)
                if len(head) < 8:
                    return None
                chunk, size = head[:4], struct.unpack("<I", head[4:])[0]
                if chunk == b"fmt ":
                    fmt = handle.read(size)
                    rate, block = struct.unpack("<I", fmt[4:8])[0], struct.unpack("<H", fmt[12:14])[0]
                elif chunk == b"data":
                    return size / (rate * block) if rate and block else None
                else:
                    handle.seek(size + (size & 1), 1)
                if chunk == b"fmt " and size & 1:
                    handle.read(1)
    except (OSError, struct.error):
        return None


def words(entry) -> list | None:
    """[[word, start, end], ...] as dj_align.py writes it, or None for anything else."""
    if not isinstance(entry, list):
        return None
    try:
        return [(str(w), float(s), float(e)) for w, s, e in entry]
    except (TypeError, ValueError):
        return None


def looks_like_old_take(new_entry, old_entry) -> bool:
    """True when a line in dj_align.json has the same words as its old copy, only unchanged or moved later by pauses."""
    new, old = words(new_entry), words(old_entry)
    if not new or not old or len(new) != len(old) or [w for w, _, _ in new] != [w for w, _, _ in old]:
        return False
    last = -TIME_SLACK
    for (_, ns, ne), (_, os_, oe) in zip(new, old):
        shift = ns - os_
        if shift < last - TIME_SLACK or abs((ne - oe) - shift) > TIME_SLACK:
            return False
        last = max(last, shift)
    return True


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    dry, aligned = "--dry-run" in args, "--aligned" in args
    args = [a for a in args if a not in ("--dry-run", "--aligned")]
    if len(args) < 2 or any(a.startswith("-") for a in args):
        return fail("用法：dj_align_refresh.py <片資料夾> <句子 key> [<句子 key> …] [--dry-run] [--aligned]，"
                    "例如在副本根目錄執行 dj_align_refresh.py pipeline/<片名> open verdict")
    film = Path(args[0]).expanduser()
    keys = list(dict.fromkeys(a[3:] if a.startswith("dj_") else a for a in args[1:]))
    if not film.is_dir():
        return fail(f"找不到片資料夾 {film}：相對路徑以目前目錄為準（在副本根目錄就是 pipeline/<片名>），也可以給絕對路徑")
    if not (film / "battle.json").is_file():
        return fail(f"{film} 裡沒有 battle.json，這個工具只處理饒舌對決的片")
    voice = film / "out" / "voice" / "ming"  # upstream dj_align.py and dj_pause.py work on this folder only
    align, orig = voice / "dj_align.json", voice / "dj_align_orig.json"
    if not align.is_file():
        return fail("找不到 dj_align.json：重念後先在 Voice 環境重跑 dj_align.py")
    new, why = read_object(align)
    if why:
        return fail(why)
    old = None
    if orig.is_file():
        old, why = read_object(orig)
        if why:
            return fail(why)
    ledger, _ = read_object(voice / LEDGER) if (voice / LEDGER).is_file() else ({}, None)
    ledger = ledger or {}
    # lines that still carry a pause: their entry in dj_align_orig.json must be the untouched take's times. Only a clear
    # case is caught: a pause shorter than the take's trailing silence leaves no trace here.
    for kept in sorted(voice.glob("dj_*_orig.wav")):
        key = kept.name[3:-len("_orig.wav")]
        seconds = wav_seconds(kept)
        times = words((old or {}).get(key)) if old is not None else None
        if old is None or (seconds is not None and times and times[-1][2] > seconds + END_SLACK):
            return fail(f"{kept.name} 還在，但 dj_align_orig.json " + ("不在" if old is None else f"裡 {key} 的時間比原檔還長，是插過停頓的時間")
                        + "：照舊版說明清掉過 dj_align_orig.json。下次插停頓前，先把插過停頓的每一句原檔換回口白檔"
                          "（本機把 dj_<key>_orig.wav 改名成 dj_<key>.wav，蓋掉插過停頓的那份），再把 dj_align_orig.json 移走"
                          "（Colab 用 forget，本機移到垃圾桶；只在本機移走的話，下一次 film 會把雲端那份拿回來），"
                          "重跑 dj_align.py，再把要的停頓全部重插，不然停頓會切在字中間")
    checked, done = [], []
    for key in keys:
        wav = voice / f"dj_{key}.wav"
        if not wav.is_file():
            return fail(f"找不到 {wav.name}：key 要寫 battle.json 裡 dj.lines 的名字（例如 open），而且這句要先重念好")
        if key not in new:
            return fail(f"dj_align.json 裡沒有 {key}：確認 key 和 battle.json 的 dj.lines 一致，再重跑 dj_align.py")
        record = ledger.get(key) if isinstance(ledger.get(key), dict) else {}
        kept = voice / f"dj_{key}_orig.wav"
        if kept.is_file():
            if record.get("wav") == digest(kept):  # refreshed from this recording, then given a pause by dj_pause.py
                done.append(key)
                continue
            return fail(f"dj_{key}_orig.wav 還在：那是這句插停頓前的舊聲音，dj_pause.py 會拿它來插。先清掉它（Colab 用 forget，"
                        "本機移到垃圾桶）；這句已經重念好、也重跑過 dj_align.py 的話，清掉後再跑一次這個工具就好，還沒重念的就清掉後重念")
        if record.get("wav") == digest(wav) and record.get("times") == new[key]:  # checked before; a Colab round trip changes nothing
            done.append(key)
            continue
        # both signs must say dj_align.py ran after the re-record: the times are not the old take's (dj_pause.py rewrites
        # dj_align.json, so its file time alone says nothing), and the alignment file is newer than the recording
        if old is not None and key in old and not aligned and looks_like_old_take(new[key], old[key]):
            return fail(f"dj_align.json 裡 {key} 的時間還是舊聲音的（和 dj_align_orig.json 一樣，或只多了停頓）："
                        "重念後要先在 Voice 環境重跑 dj_align.py，再跑這個工具。確定重跑過、新聲音剛好每個字都比舊的晚，才加 --aligned")
        if wav.stat().st_mtime > align.stat().st_mtime - MIN_GAP:
            return fail(f"dj_align.json 不比 {wav.name} 新：重念後要先在 Voice 環境重跑 dj_align.py，再跑這個工具"
                        "（從 Colab 拿回來的檔時間都差不多，看不出對齊過沒有；已經重跑過的話，再重跑一次 dj_align.py 就好）")
        checked.append(key)
    if done:
        print(f"[dj_align_refresh] {'、'.join(done)} 已經用現在的口白更新過，不用再更新。")
    changed = [key for key in checked if old is not None and old.get(key) != new[key]]
    if dry:
        print("[dj_align_refresh] 試跑：" + (f"會把 dj_align_orig.json 裡 {'、'.join(changed)} 的時間換成 dj_align.json 的，" if changed else "")
              + "沒有寫入。")
        return 0
    if changed:
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        backup = voice / f"dj_align_orig.json.bak-{stamp}"
        shutil.copyfile(orig, backup)
        for key in changed:
            old[key] = new[key]
        temp = orig.with_name(orig.name + ".tmp")
        temp.write_text(json.dumps(old, ensure_ascii=False, indent=0), encoding="utf-8")
        os.replace(temp, orig)
    if checked:
        ledger.update({key: {"wav": digest(voice / f"dj_{key}.wav"), "times": new[key]} for key in checked})
        temp = voice / (LEDGER + ".tmp")
        temp.write_text(json.dumps(ledger, ensure_ascii=False, indent=0), encoding="utf-8")
        os.replace(temp, voice / LEDGER)
    if old is None:
        if checked:
            print("[dj_align_refresh] 沒有 dj_align_orig.json：這支片還沒插過停頓，下次跑 dj_pause.py 會從現在的 dj_align.json 複製，"
                  f"不用更新；{'、'.join(checked)} 的 dj_align.json 看起來是重念後重跑出來的。")
        return 0
    if changed:
        print(f"[dj_align_refresh] 已更新 dj_align_orig.json 裡 {'、'.join(changed)} 的時間，舊檔備份在 {backup.name}。")
        print("[dj_align_refresh] 下一步：要插停頓的句子在 Voice 環境跑 dj_pause.py（每句各跑一次）。片裡插過兩句以上停頓時，"
              "每次跑完 dj_pause.py 都再跑一次 dj_align.py，讓 dj_align.json 對上每一句現在的聲音"
              "（上游 dj_pause.py 每次都用 dj_align_orig.json 改寫整份 dj_align.json）。這些都做完才跑 audio。")
    elif checked:
        print("[dj_align_refresh] dj_align_orig.json 裡這幾句已經是新的時間，不用更新。")
    return 0

if __name__ == "__main__":
    sys.exit(main())
