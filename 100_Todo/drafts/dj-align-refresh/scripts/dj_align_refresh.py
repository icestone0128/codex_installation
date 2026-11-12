#!/usr/bin/env python3
"""Refresh dj_align_orig.json after re-recording DJ lines of a rap battle film.

The upstream battle template's dj_pause.py copies out/voice/ming/dj_align.json to dj_align_orig.json once, the first
time any line gets a pause. From then on it cuts every pause from that copy and rewrites the whole dj_align.json from
it, updating only the line it was run on. A line that is re-recorded and re-aligned with dj_align.py therefore keeps its
old times in dj_align_orig.json, and the next dj_pause.py run on any line puts those old times back into dj_align.json.
This tool copies the new times of the re-recorded lines from dj_align.json into dj_align_orig.json, after a backup.

Usage: python3 dj_align_refresh.py <film folder> <key> [<key> ...] [--dry-run]
The film folder is relative to the current directory (pipeline/<name> from the upstream copy) or absolute. The keys
are the names under dj.lines in battle.json (open, verdict, ...); a dj_ prefix is accepted.
Standard library only, so it runs from any Python 3.9 or later, inside or outside the Voice environment.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# dj_align.json must be written at least this many seconds after a re-recorded line. dj_align.py loads a Whisper model
# first, so a real re-alignment lands well after the line; unpacking a zip pulled from Colab stamps every file with the
# moment it was written, so a stale alignment pulled together with the new line lands within a fraction of a second.
MIN_GAP = 2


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


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    dry = "--dry-run" in args
    args = [a for a in args if a != "--dry-run"]
    if len(args) < 2 or any(a.startswith("-") for a in args):
        return fail("用法：dj_align_refresh.py <片資料夾> <句子 key> [<句子 key> …] [--dry-run]，"
                    "例如在副本根目錄執行 dj_align_refresh.py pipeline/<片名> open verdict")
    film = Path(args[0]).expanduser()
    keys = list(dict.fromkeys(a[3:] if a.startswith("dj_") else a for a in args[1:]))
    if not film.is_dir():
        return fail(f"找不到片資料夾 {film}：相對路徑以目前目錄為準（在副本根目錄就是 pipeline/<片名>），也可以給絕對路徑")
    if not (film / "battle.json").is_file():
        return fail(f"{film} 裡沒有 battle.json，這個工具只處理饒舌對決的片")
    voice = film / "out" / "voice" / "ming"  # upstream dj_align.py and dj_pause.py work on this folder only
    align, orig = voice / "dj_align.json", voice / "dj_align_orig.json"
    if not orig.is_file():
        paused = sorted(p.name for p in voice.glob("dj_*_orig.wav"))
        if paused:
            # an older note told people to clear dj_align_orig.json; dj_pause.py would then copy already paused times
            return fail(f"dj_align_orig.json 不在，但 {'、'.join(paused)} 還在：這支片插過停頓、又清掉過 dj_align_orig.json。"
                        "下次插停頓前先把這幾句的原檔換回口白檔（dj_<key>_orig.wav 改名成 dj_<key>.wav，蓋掉插過停頓的那份），"
                        "重跑 dj_align.py，再把要的停頓全部重插，不然停頓會切在字中間")
        print("[dj_align_refresh] 沒有 dj_align_orig.json：這支片還沒插過停頓，下次跑 dj_pause.py 會從現在的 dj_align.json 複製，不用更新。")
        return 0
    if not align.is_file():
        return fail("找不到 dj_align.json：重念後先在 Voice 環境重跑 dj_align.py")
    new, why = read_object(align)
    if why:
        return fail(why)
    old, why = read_object(orig)
    if why:
        return fail(why)
    aligned_at = align.stat().st_mtime
    for key in keys:
        wav = voice / f"dj_{key}.wav"
        if not wav.is_file():
            return fail(f"找不到 {wav.name}：key 要寫 battle.json 裡 dj.lines 的名字（例如 open），而且這句要先重念好")
        if (voice / f"dj_{key}_orig.wav").is_file():
            return fail(f"dj_{key}_orig.wav 還在：那是這句插停頓前的舊聲音，dj_pause.py 會拿它來插。"
                        "先清掉它（Colab 用 forget，本機移到垃圾桶）再重念這句")
        if key not in new:
            return fail(f"dj_align.json 裡沒有 {key}：確認 key 和 battle.json 的 dj.lines 一致，再重跑 dj_align.py")
        if wav.stat().st_mtime > aligned_at - MIN_GAP:
            return fail(f"dj_align.json 不比 {wav.name} 新：重念後要先在 Voice 環境重跑 dj_align.py，再跑這個工具"
                        "（從 Colab 拿回來的檔時間都差不多，看不出對齊過沒有，也要在本機重跑一次）")
    changed = [key for key in keys if old.get(key) != new[key]]
    if not changed:
        print("[dj_align_refresh] dj_align_orig.json 裡這幾句已經是新的時間，不用更新。")
        return 0
    if dry:
        print(f"[dj_align_refresh] 試跑：會把 dj_align_orig.json 裡 {'、'.join(changed)} 的時間換成 dj_align.json 的，沒有寫入。")
        return 0
    backup = voice / f"dj_align_orig.json.bak-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    shutil.copyfile(orig, backup)
    for key in changed:
        old[key] = new[key]
    temp = orig.with_name(orig.name + ".tmp")
    temp.write_text(json.dumps(old, ensure_ascii=False, indent=0), encoding="utf-8")
    os.replace(temp, orig)
    print(f"[dj_align_refresh] 已更新 dj_align_orig.json 裡 {'、'.join(changed)} 的時間，舊檔備份在 {backup.name}。")
    print("[dj_align_refresh] 下一步：要插停頓的句子在 Voice 環境跑 dj_pause.py（每句各跑一次）。片裡插過兩句以上停頓時，"
          "每次跑完 dj_pause.py 都再跑一次 dj_align.py，讓 dj_align.json 對上每一句現在的聲音"
          "（上游 dj_pause.py 每次都用 dj_align_orig.json 改寫整份 dj_align.json）。這些都做完才跑 audio。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
