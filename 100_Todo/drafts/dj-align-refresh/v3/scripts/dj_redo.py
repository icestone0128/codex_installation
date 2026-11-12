#!/usr/bin/env python3
"""Re-record DJ lines of a rap battle film and redo their alignment and pauses, in order, in one run.

The upstream battle template keeps DJ timing in two files under out/voice/ming. dj_align.py writes dj_align.json from the
recordings. dj_pause.py copies dj_align.json to dj_align_orig.json once (the first pause in the film), keeps each paused
line's untouched take as dj_<key>_orig.wav, cuts every pause from those two, and rewrites the whole dj_align.json from
dj_align_orig.json with only the line it was run on moved. Re-recording a line by hand therefore leaves old times in
dj_align_orig.json, and pausing lines in the wrong order cuts in the middle of words. This tool runs the steps itself:

  1. move the lines' recordings, candidates and pause originals aside (to .dj_redo_backup/<film>/<time>/ next to the film);
  2. run make_battle.py dj, which records the missing lines and checks them by ear (ASR);
  3. run dj_align.py, then put every unpaused line's times into dj_align_orig.json (the new lines included);
  4. run dj_pause.py for each line that should have a pause, and dj_align.py again after each one (dj_pause.py rewrites
     dj_align.json from dj_align_orig.json, which would put the other paused lines' unpaused times back).

The settings and the progress live in out/voice/ming/pause_settings.json. A line's remembered pause is used only while
its recording is still the one this tool left; a pause changed by hand since then has to be given again. A run that
stops halfway is finished by running the same command again: an approved take (--allow-review) or a take that already
passed is kept, and a failed pause step does not record the line again. --rebuild puts pauses back from the settings:
it repairs a film whose dj_align_orig.json was cleared or rebuilt by hand (every paused line goes back to its untouched
take, dj_align_orig.json is set aside, dj_align.py runs, every pause is cut again), and pauses a new DJ voice again.

Usage:
  python3 dj_redo.py <film folder> <key> [<key> ...] [--pause "KEY 字=秒 ..."]... [--python VOICE_PYTHON] [--allow-review] [--dry-run]
  python3 dj_redo.py <film folder> --rebuild [--pause "KEY 字=秒 ..."]... [--python VOICE_PYTHON] [--dry-run]
--pause "verdict 下毒=0.3 是誰=0.55" sets a line's pauses (the same words dj_pause.py takes); --pause "verdict" means none.
It runs on the computer that has the Voice environment (the local runtime): the upstream scripts need it. Standard
library only, so the tool itself runs from any Python 3.9 or later.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

LEDGER = "pause_settings.json"  # not dj_*: the note for a new DJ voice clears out/voice/ming/dj_*
# How far a paused line's last word may end past the end of its untouched take before its times count as paused ones.
END_SLACK = 0.15


class Stop(Exception):
    pass


def say(text: str) -> None:
    print(f"[dj_redo] {text}", flush=True)


def digest(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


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
                    if size & 1:
                        handle.read(1)
                elif chunk == b"data":
                    return size / (rate * block) if rate and block else None
                else:
                    handle.seek(size + (size & 1), 1)
    except (OSError, struct.error):
        return None


def read_object(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Stop(f"讀不了 {path.name}：{exc}") from exc
    if not isinstance(data, dict):
        raise Stop(f"{path.name} 的格式不對（要是物件）")
    return data


def write_object(path: Path, data: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=0), encoding="utf-8")
    os.replace(temp, path)


def parse_pause(spec: str) -> tuple[str, list[str]]:
    """"verdict 下毒=0.3 是誰=0.55" -> ("verdict", ["下毒=0.3", "是誰=0.55"]); "verdict" -> ("verdict", [])."""
    parts = spec.split()
    if not parts:
        raise Stop("--pause 要寫成 \"KEY 字=秒 …\"；不要停頓就只寫 KEY")
    key = parts[0][3:] if parts[0].startswith("dj_") else parts[0]
    for item in parts[1:]:
        word, _, sec = item.partition("=")
        try:
            ok = bool(word) and float(sec) > 0
        except ValueError:
            ok = False
        if not ok:
            raise Stop(f"--pause 的 {item} 看不懂：要寫成 字=秒（那句裡要停頓的字，和停幾秒）")
    return key, parts[1:]


def default_python() -> Path:
    root = Path(os.environ.get("AI_ROOT", r"C:\AI"))
    venv = root / "Voice" / "venv"
    return venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


class Film:
    def __init__(self, folder: Path, python: Path, allow_review: bool, dry: bool):
        self.dir, self.python, self.allow_review, self.dry = folder.resolve(), python.resolve(), allow_review, dry
        self.voice = self.dir / "out" / "voice" / "ming"
        self.align, self.orig = self.voice / "dj_align.json", self.voice / "dj_align_orig.json"
        # outside the film folder, so `colab film` does not upload the backups again and again
        self.backup = self.dir.parent / ".dj_redo_backup" / self.dir.name / dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        self.ledger = read_object(self.voice / LEDGER) if (self.voice / LEDGER).is_file() else {}
        if not isinstance(self.ledger.get("pauses"), dict):
            self.ledger["pauses"] = {}

    def lines(self) -> dict:
        lines = read_object(self.dir / "battle.json").get("dj", {}).get("lines", {})
        return lines if isinstance(lines, dict) else {}

    def wav(self, key: str) -> Path:
        return self.voice / f"dj_{key}.wav"

    def kept(self, key: str) -> Path:
        return self.voice / f"dj_{key}_orig.wav"

    def paused(self) -> list[str]:
        return sorted(p.name[3:-len("_orig.wav")] for p in self.voice.glob("dj_*_orig.wav"))

    def remembered(self, key: str) -> list[str] | None:
        """The pause this tool last left on the line, while the line is still the recording it left; else None."""
        entry = self.ledger["pauses"].get(key)
        if isinstance(entry, dict) and isinstance(entry.get("args"), list) and entry.get("wav") == digest(self.wav(key)):
            return list(entry["args"])
        return None

    def candidates(self, key: str) -> list[Path]:
        pick = re.compile(rf"dj_{re.escape(key)}_s\d+")  # cand/<name>_s<seed>.wav; open must not take open_beats
        return [p for folder in ("cand", "cand_trunc") for p in sorted((self.voice / folder).glob(f"dj_{key}_*"))
                if pick.match(p.stem)]

    def set_aside(self, path: Path) -> None:
        if path.exists():
            target = self.backup / path.relative_to(self.dir)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(path), str(target))

    def keep_copy(self, path: Path) -> None:
        if path.exists():
            target = self.backup / path.relative_to(self.dir)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)

    def run(self, *args: str, what: str, review: bool = False) -> int:
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
        env.pop("ALLOW_REVIEW", None)  # only --allow-review lets a failed ASR check through
        if review:
            env["ALLOW_REVIEW"] = "1"
        say(f"{what}：{self.python} {' '.join(args)}")
        return subprocess.run([str(self.python), *args], cwd=str(self.dir), env=env).returncode

    def step(self, *args: str, what: str) -> None:
        code = self.run(*args, what=what)
        if code != 0:
            raise Stop(f"{what}沒有跑完（結束代碼 {code}），原因在上面。改好再跑同一個 dj_redo 指令，會從這一步接著做")

    def realign(self) -> None:
        self.step("dj_align.py", what="重新對齊")

    def sync_untouched(self) -> None:
        """Every line without a pause gets its current times in dj_align_orig.json, where dj_pause.py cuts from."""
        if self.orig.is_file():
            old, new = read_object(self.orig), read_object(self.align)
            for key, times in new.items():
                if not self.kept(key).is_file():
                    old[key] = times
            write_object(self.orig, old)

    def pause_all(self, plan: dict[str, list[str]]) -> None:
        for key, args in sorted(plan.items()):
            if args:
                self.step("dj_pause.py", key, *args, what=f"幫 {key} 插停頓")
                self.realign()  # dj_pause.py put the other paused lines' unpaused times back into dj_align.json

    def remember(self, plan: dict[str, list[str]]) -> None:
        for key, args in plan.items():
            self.ledger["pauses"][key] = {"args": args, "wav": digest(self.wav(key))}
        self.ledger.pop("pending", None)
        self.save()

    def save(self) -> None:
        write_object(self.voice / LEDGER, self.ledger)


def check_ready(film: Film, keys: list[str], rebuild: bool) -> None:
    if not (film.dir / "battle.json").is_file():
        raise Stop(f"{film.dir} 裡沒有 battle.json，這個工具只處理饒舌對決的片")
    if os.environ.get("DJ_TTS", "ming") != "ming":
        raise Stop("這支工具只處理 Ming 念的 DJ 口白（dj_align.py、dj_pause.py 只看 out/voice/ming）；BreezyVoice 的片照 rap-battle 說明重念")
    for script in ("make_battle.py", "dj_align.py", "dj_pause.py"):
        if not (film.dir / script).is_file():
            raise Stop(f"片資料夾裡沒有 {script}：這支片不是從饒舌對決範本建的，或範本太舊")
    if not film.python.is_file():
        raise Stop(f"找不到 Voice 環境的 Python：{film.python}。在有本機 runtime 的電腦上跑，或用 --python 指定"
                   "（AI_ROOT 下的 Voice/venv 裡的 python）")
    unknown = [key for key in keys if key not in film.lines()]
    if unknown:
        raise Stop(f"battle.json 的 dj.lines 裡沒有 {'、'.join(unknown)}：key 要寫那裡的名字（例如 open、verdict）")
    if not rebuild:
        old = read_object(film.orig) if film.orig.is_file() else None
        for key in film.paused():
            seconds = wav_seconds(film.kept(key))
            times = (old or {}).get(key)
            last = times[-1][2] if isinstance(times, list) and times and isinstance(times[-1], list) and len(times[-1]) == 3 else None
            if old is None or (seconds is not None and isinstance(last, (int, float)) and last > seconds + END_SLACK):
                raise Stop(f"dj_{key}_orig.wav 還在，但 dj_align_orig.json " + ("不在" if old is None else f"裡 {key} 的時間比原檔還長")
                           + "：這支片照舊版說明清掉或重建過 dj_align_orig.json，插過停頓的句子時間已經亂了。先跑一次 --rebuild，"
                             "每一句插過停頓的句子都要給 --pause（工具會把它們換回原檔、重新對齊、全部重插）")


def resolve_pauses(film: Film, keys: list[str], given: dict[str, list[str]]) -> dict[str, list[str]]:
    """The pause for each line: given now, else what this tool left on it (if nobody changed it since), else none if unpaused."""
    plan, missing = {}, []
    for key in keys:
        known = film.remembered(key)
        if key in given:
            plan[key] = given[key]
        elif known is not None:
            plan[key] = known
        elif film.kept(key).is_file():
            missing.append(key)
        else:
            plan[key] = []
    if missing:
        raise Stop(f"{'、'.join(missing)} 有停頓，但不是這個工具上次留下的樣子（第一次用，或之後手動改過）：用 --pause 給現在要的設定，"
                   f"例如 --pause \"{missing[0]} 字=秒\"（寫那句要停頓的字和秒數）；這次不要停頓就寫 --pause \"{missing[0]}\"")
    return plan


def redo(film: Film, keys: list[str], given: dict[str, list[str]]) -> None:
    extra = [key for key in given if key not in keys]
    if extra:
        raise Stop(f"--pause 只能給這次重念的句子（{'、'.join(extra)} 不在裡面）；只想改別句的停頓，就在 Voice 環境直接跑 dj_pause.py，"
                   "再跑一次 dj_align.py")
    check_ready(film, keys, rebuild=False)
    pending = film.ledger.get("pending") if isinstance(film.ledger.get("pending"), dict) else None
    if pending and (pending.get("mode") != "redo" or pending.get("keys") != sorted(keys)):
        raise Stop(f"上一次 dj_redo（{pending.get('mode')}：{' '.join(pending.get('keys') or []) or '全部'}）還沒做完：先用一樣的參數再跑一次把它做完。"
                   f"要放棄它，把 {LEDGER} 裡的 pending 那一項刪掉（舊檔在 .dj_redo_backup 裡）")
    if pending:
        plan = {k: list(v) for k, v in pending["plan"].items()}
        plan.update({k: v for k, v in given.items()})
        stage = pending.get("stage", "dj")
        say(f"接著做上一次沒做完的：{'、'.join(keys)}（停在{'重念' if stage == 'dj' else '重念之後'}）")
    else:
        plan, stage = resolve_pauses(film, keys, given), "start"
    say("重念：" + "、".join(keys) + "；停頓：" + "；".join(f"{k} {' '.join(v) or '不插'}" for k, v in plan.items()))
    if film.dry:
        say("試跑，沒有動任何檔。")
        return
    keep_takes = stage == "dj" and film.allow_review  # the take a person listened to stays
    if stage in ("start", "dj") and not keep_takes:
        for key in keys:
            for path in [film.wav(key), film.kept(key), *film.candidates(key)]:
                film.set_aside(path)
        film.keep_copy(film.align)
        film.keep_copy(film.orig)
        say(f"舊檔移到 {film.backup}")
    if stage in ("start", "dj"):
        film.ledger["pending"] = {"mode": "redo", "keys": sorted(keys), "plan": plan, "stage": "dj"}
        film.save()
        code = film.run("make_battle.py", "dj", what="重念 DJ 口白", review=film.allow_review)
        picks = read_object(film.voice / "asr_picks.json") if (film.voice / "asr_picks.json").is_file() else {}
        failed = [k for k in keys if isinstance(picks.get(f"dj_{k}"), dict) and picks[f"dj_{k}"].get("needs_review")]
        missing = [k for k in keys if not film.wav(k).is_file()]
        if code != 0 or missing or (failed and not film.allow_review):
            raise Stop("重念沒有過" + (f"（{'、'.join(missing or failed)}）" if missing or failed else f"（結束代碼 {code}）")
                       + "。上面是上游的訊息，不要照它手動刪 cand 或加 ALLOW_REVIEW：改 battle.json 的 dj.tts 後再跑同一個 dj_redo 指令"
                         "（會再清一次這幾句重念）；人實際聽過、確定只是聽寫聽錯，就在同一個指令加 --allow-review，會留下剛念好的這一版")
        film.ledger["pending"]["stage"] = "aligned"
        film.save()
    film.realign()
    film.sync_untouched()
    film.pause_all({k: plan[k] for k in keys})
    film.remember({k: plan[k] for k in keys})
    say("做完了：" + "、".join(keys) + " 已重念、重新對齊" + ("、重插停頓" if any(plan[k] for k in keys) else "")
        + f"。舊檔在 {film.backup if film.backup.exists() else '（這次沒有移檔）'}。接著跑 audio；H3 拍過的 DJ 鏡要重拍，見 rap-battle 說明。")


def rebuild(film: Film, given: dict[str, list[str]]) -> None:
    check_ready(film, [], rebuild=True)
    lines = film.lines()
    unknown = [key for key in given if key not in lines]
    if unknown:
        raise Stop(f"battle.json 的 dj.lines 裡沒有 {'、'.join(unknown)}")
    pending = film.ledger.get("pending") if isinstance(film.ledger.get("pending"), dict) else None
    if pending and pending.get("mode") != "rebuild":
        raise Stop(f"上一次 dj_redo（重念 {' '.join(pending.get('keys') or [])}）還沒做完：先用一樣的參數把它做完，再跑 --rebuild")
    if pending:
        plan = {**{k: list(v) for k, v in pending["plan"].items()}, **given}
    else:
        paused = film.paused()
        missing = [key for key in paused if key not in given and film.remembered(key) is None]
        if missing:
            raise Stop(f"{'、'.join(missing)} 有停頓，但不是這個工具上次留下的樣子：--rebuild 要知道每一句現在的設定，用 --pause 給"
                       f"（例如 --pause \"{missing[0]} 字=秒\"）")
        # lines with no pause original now (a new voice cleared them) are paused again from the settings
        saved = {k: list(v["args"]) for k, v in film.ledger["pauses"].items()
                 if k in lines and isinstance(v, dict) and isinstance(v.get("args"), list) and k not in paused}
        plan = {**saved, **{k: film.remembered(k) or [] for k in paused}, **given}
    absent = [key for key, args in plan.items() if args and not film.wav(key).is_file()]
    if absent:
        raise Stop(f"{'、'.join(absent)} 還沒有口白檔：先跑 dj 把每一句念好，再跑 --rebuild")
    say("重建：" + ("；".join(f"{k} {' '.join(v) or '不插'}" for k, v in sorted(plan.items())) or "沒有要插的停頓")
        + "。只有這裡列出的停頓會插回去，沒有紀錄、這次也沒給的不會自己回來")
    if film.dry:
        say("試跑，沒有動任何檔。")
        return
    if not pending:
        film.ledger["pending"] = {"mode": "rebuild", "plan": plan}  # a rebuild that stops halfway keeps every setting
        film.save()
    for key in film.paused():  # back to the untouched take
        film.set_aside(film.wav(key))
        film.keep_copy(film.kept(key))
        shutil.move(str(film.kept(key)), str(film.wav(key)))
    film.keep_copy(film.align)
    film.set_aside(film.orig)
    if film.backup.exists():
        say(f"舊檔移到 {film.backup}")
    film.realign()
    film.pause_all(plan)
    film.remember(plan)
    say("做完了：照上面列的設定重插停頓。接著跑 audio；H3 拍過的 DJ 鏡要重拍，見 rap-battle 說明。")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dj_redo.py", description="重念饒舌對決的 DJ 口白，並依序重新對齊、重插停頓。")
    parser.add_argument("film")
    parser.add_argument("keys", nargs="*")
    parser.add_argument("--pause", action="append", default=[])
    parser.add_argument("--python", type=Path, default=None)
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--allow-review", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        folder = Path(args.film).expanduser()
        if not folder.is_dir():
            raise Stop(f"找不到片資料夾 {folder}：相對路徑以目前目錄為準（在副本根目錄就是 pipeline/<片名>），也可以給絕對路徑")
        keys = list(dict.fromkeys(k[3:] if k.startswith("dj_") else k for k in args.keys))
        given = dict(parse_pause(spec) for spec in args.pause)
        if args.rebuild == bool(keys):
            raise Stop("要嘛列出要重念的句子，要嘛只跑 --rebuild（兩個不能一起）")
        film = Film(folder, (args.python or default_python()).expanduser(), args.allow_review, args.dry_run)
        if args.rebuild:
            rebuild(film, given)
        else:
            redo(film, keys, given)
    except Stop as why:
        print(f"STOP：{why}", flush=True)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
