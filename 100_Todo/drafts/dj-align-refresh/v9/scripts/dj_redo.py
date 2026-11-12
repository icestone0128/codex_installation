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
     dj_align.json from dj_align_orig.json, which would put the other paused lines' unpaused times back). The tool
     writes dj_align_orig.json and dj_<key>_orig.wav itself, whole, before dj_pause.py runs, so an interrupted copy
     never leaves half a file for dj_pause.py to cut from.

The settings and the progress live in out/voice/ming/pause_settings.json, written before each step that changes files.
When a line is re-recorded, its remembered pause is used only while its recording is still the one this tool left;
when the recording changed since (a pause moved by hand, a new voice), the pause has to be given again, and the old
setting is shown. --rebuild is the exception: it cuts every recorded setting again, on whatever recording is there. A run that
stops halfway is finished by running the same command again (after changing dj.tts when the ASR check failed or every
candidate was cut short; the reference voice must be the same): lines that passed the check are kept (while their files
are unchanged) and only the others are recorded again; a failed pause step records nothing again. The ASR notes of the other lines are kept in the progress before upstream rewrites asr_picks.json; an asr_picks.json that upstream left half written is set aside, the other lines' notes go back, and this run's lines count as not recorded. --allow-review
is only for a run that stopped at the ASR check, after a person listened to the takes that failed it: it keeps exactly
those takes and records nothing. --abandon gives an unfinished run up: every file it changed in out/voice/ming goes back to
how it was before the run (the backups it made are checked first; after a new DJ voice nothing of the old voice comes
back, the takes and candidates it can tell by their digests this run recorded with the old voice are set aside, and the
ones of these lines it cannot tell stay where they are and are listed), and its settings are put back.
A run records which reference voice (out/voice/ref_K.wav, by its digest) each line was recorded with; a partial re-record
stops while a line left as it is was recorded with another voice. Lines it never recorded are judged by file times only, which a whole out/
unpacked by colab film at once hides; --same-voice skips that time check when the reference is known to be the same
(put back by copying, which makes it look new). --rebuild puts pauses back from
the settings: it repairs a film whose dj_align_orig.json was cleared or rebuilt by hand (every paused line goes back to
its untouched take, dj_align_orig.json is set aside, dj_align.py runs, every pause is cut again), and pauses a new DJ
voice again.

Usage:
  python3 dj_redo.py <film folder> <key> [<key> ...] [--pause "KEY 字=秒 ..."]... [--python VOICE_PYTHON] [--allow-review] [--same-voice] [--dry-run]
  python3 dj_redo.py <film folder> --rebuild [--pause "KEY 字=秒 ..."]... [--python VOICE_PYTHON] [--dry-run]
  python3 dj_redo.py <film folder> --abandon [--dry-run]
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
PICKS = "asr_picks.json"
UNSETTLED = "pending"  # the "wav" of a pause setting given to a run that has not finished: never matches a recording
# How far a paused line's last word may end past the end of its untouched take before its times count as paused ones.
END_SLACK = 0.15
GIVE_UP = "要放棄這一輪、把檔案放回開始前的樣子，就用 --abandon"


class Stop(Exception):
    pass


def say(text: str) -> None:
    print(f"[dj_redo] {text}", flush=True)


def digest(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
    except OSError as exc:
        raise Stop(f"讀不了 {path.name}（{exc}）：關掉開著它的程式再跑同一個指令") from exc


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
    try:
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=0), encoding="utf-8")
        os.replace(temp, path)
    except OSError as exc:
        raise Stop(f"{path.name} 寫不進去（{exc}）：多半是磁碟滿了或檔案被其他程式開著。處理好再跑同一個指令") from exc


def copy_whole(source: Path, target: Path) -> None:
    """Copy through a temporary file, so an interrupted copy never leaves half a file under the real name."""
    temp = target.with_name(target.name + ".tmp")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, temp)
        os.replace(temp, target)
    except OSError as exc:
        raise Stop(f"{source.name} 複製成 {target.name} 失敗（{exc}）：多半是磁碟滿了或檔案被其他程式開著。處理好再跑同一個指令") from exc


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
        # abspath, not resolve: a venv's bin/python is a link, and following it would leave the venv
        self.dir, self.python = folder.resolve(), Path(os.path.abspath(str(python)))
        self.allow_review, self.dry = allow_review, dry
        self.voice = self.dir / "out" / "voice" / "ming"
        self.align, self.orig, self.picks = self.voice / "dj_align.json", self.voice / "dj_align_orig.json", self.voice / PICKS
        # outside the film folder, so `colab film` does not upload the backups again and again
        self.backup = self.dir.parent / ".dj_redo_backup" / self.dir.name / dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        try:
            self.ledger = read_object(self.voice / LEDGER) if (self.voice / LEDGER).is_file() else {}
        except Stop as why:
            raise Stop(f"{why}。pause_settings.json 壞了（工具都是寫好暫存檔才換上，多半是手動改過或磁碟出錯）：改回正確的 JSON 再跑；"
                       "救不回來就把它移到別處再跑，工具會忘記記下的停頓與還沒做完的一輪（那一輪開始前的舊檔在片資料夾旁的 "
                       ".dj_redo_backup/，插過停頓的句子要重新給 --pause）") from why
        for part in ("pauses", "approved", "voices"):
            if not isinstance(self.ledger.get(part), dict):
                self.ledger[part] = {}

    def pending(self) -> dict | None:
        pending = self.ledger.get("pending")
        return pending if isinstance(pending, dict) else None

    def lines(self) -> dict:
        lines = read_object(self.dir / "battle.json").get("dj", {}).get("lines", {})
        return lines if isinstance(lines, dict) else {}

    def wav(self, key: str) -> Path:
        return self.voice / f"dj_{key}.wav"

    def kept(self, key: str) -> Path:
        return self.voice / f"dj_{key}_orig.wav"

    def rel(self, path: Path) -> str:
        return path.relative_to(self.dir).as_posix()

    def paused(self) -> list[str]:
        return sorted(p.name[3:-len("_orig.wav")] for p in self.voice.glob("dj_*_orig.wav"))

    def paused_lines(self) -> list[str]:
        """Paused lines still in battle.json: a renamed or removed line's original is left alone, dj_align.py skips it."""
        lines = self.lines()
        return [key for key in self.paused() if key in lines]

    def saved(self, key: str) -> list[str] | None:
        """The pause setting recorded for the line, whatever its recording is now."""
        entry = self.ledger["pauses"].get(key)
        return list(entry["args"]) if isinstance(entry, dict) and isinstance(entry.get("args"), list) else None

    def remembered(self, key: str) -> list[str] | None:
        """The pause this tool last left on the line, while the line is still the recording it left; else None."""
        entry = self.ledger["pauses"].get(key)
        if isinstance(entry, dict) and isinstance(entry.get("args"), list) and entry.get("wav") == digest(self.wav(key)):
            return list(entry["args"])
        return None

    def untouched(self, key: str) -> Path:
        """The line's take as it was recorded: its pause original when it has one."""
        return self.kept(key) if self.kept(key).is_file() else self.wav(key)

    def voice_of(self, key: str) -> str | None:
        """The reference voice (its digest) this tool recorded the line with, while the line is still that take."""
        entry = self.ledger["voices"].get(key)
        if isinstance(entry, dict) and entry.get("take") and entry.get("take") == digest(self.untouched(key)):
            return entry.get("ref")
        return None

    def note_voices(self) -> None:
        """Every line's take goes with the reference voice now: the run recorded its lines with it, and the others passed
        the voice check when it began."""
        ref = digest(self.dir / "out" / "voice" / "ref_K.wav")
        self.ledger["voices"] = {k: {"ref": ref, "take": digest(self.untouched(k))} for k in self.lines() if self.wav(k).is_file()}

    def notes_now(self) -> dict:
        """asr_picks.json, or {} when there is none."""
        if not self.picks.is_file():
            return {}
        try:
            return read_object(self.picks)
        except Stop as why:
            raise Stop(f"{why}。asr_picks.json 壞了（多半是上游寫聽寫結果時被中斷）：把它移到別處再跑同一個指令。"
                       "移走後已經念好的句子沒有聽寫紀錄，不確定有沒有過聽寫的句子就一起列進來重念") from why

    def candidates(self, key: str) -> list[Path]:
        pick = re.compile(rf"dj_{re.escape(key)}_s\d+")  # cand/<name>_s<seed>.wav; open must not take open_beats
        return [p for folder in ("cand", "cand_trunc") for p in sorted((self.voice / folder).glob(f"dj_{key}_*"))
                if pick.match(p.stem)]

    def store(self, path: Path, move: bool) -> None:
        if not path.exists():
            return
        target = self.backup / path.relative_to(self.dir)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            if move:
                shutil.move(str(path), str(target))
            else:
                shutil.copyfile(path, target)
        except OSError as exc:
            raise Stop(f"{path.name} {'移' if move else '複製'}不了（{exc}）：多半是播放器或其他程式正開著它。關掉後再跑同一個指令，"
                       "會從這一步接著做") from exc

    def set_aside(self, path: Path) -> None:
        self.store(path, move=True)

    def keep_copy(self, path: Path) -> None:
        self.store(path, move=False)

    def begin(self, mode: str, keys: list[str], plan: dict[str, list[str]], files: list[Path],
              approved: list[str] | None = None) -> dict:
        """The progress of a new run, saved once before anything changes: what every file it may touch was, the settings,
        and the takes a person approved (saved with the rest, so a stop right after this keeps them)."""
        pending = {"mode": mode, "plan": plan, "backups": [], "kept": {}, "passed": {}, "failed": {},
                   "approved": list(approved or []), "before": {self.rel(p): digest(p) for p in files},
                   "ref": digest(self.dir / "out" / "voice" / "ref_K.wav"), "had_settings": (self.voice / LEDGER).is_file(),
                   "settings": {part: {k: self.ledger[part].get(k) for k in keys} for part in ("pauses", "approved")}}
        if mode == "redo":
            pending.update(keys=sorted(keys), stage="start")
            for key in keys:  # given up by hand halfway, the line then asks for its pause again instead of losing it
                self.ledger["pauses"][key] = {"args": plan[key], "wav": UNSETTLED}
        self.ledger["pending"] = pending
        self.save()
        return pending

    def note_backup(self) -> None:
        pending = self.pending()
        if pending is not None and str(self.backup) not in pending["backups"]:
            pending["backups"].append(str(self.backup))
            self.save()

    def run(self, *args: str, what: str) -> int:
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
        env.pop("ALLOW_REVIEW", None)  # set in the shell, it would let a take nobody heard through
        say(f"{what}：{self.python} {' '.join(args)}")
        try:
            return subprocess.run([str(self.python), *args], cwd=str(self.dir), env=env).returncode
        except OSError as exc:
            raise Stop(f"沒辦法執行 Voice 環境的 Python（{exc}）：確認 {self.python} 能跑（或用 --python 指定），再跑同一個指令，會從這一步接著做") from exc

    def step(self, *args: str, what: str) -> None:
        code = self.run(*args, what=what)
        if code != 0:
            raise Stop(f"{what}沒有跑完（結束代碼 {code}），原因在上面。改好再跑同一個 dj_redo 指令，會從這一步接著做；{GIVE_UP}")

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

    def ensure_kept(self, key: str) -> None:
        """The line's untouched take as dj_<key>_orig.wav, written whole by this run before dj_pause.py cuts from it."""
        made = self.pending().setdefault("kept", {})
        if self.kept(key).is_file():
            if made.get(key) and made.get(key) == digest(self.kept(key)):
                return
            raise Stop(f"dj_{key}_orig.wav 已經在，但不是這一輪留下的原檔，不知道它是不是完整的原始錄音。{GIVE_UP}")
        made[key] = digest(self.wav(key))
        self.save()  # before the copy: a run stopped right after it still knows the original is its own
        copy_whole(self.wav(key), self.kept(key))

    def pause_all(self, plan: dict[str, list[str]]) -> None:
        todo = [(key, args) for key, args in sorted(plan.items()) if args]
        if todo and not self.orig.is_file():
            others = [key for key in self.paused_lines() if key not in plan]
            if others:
                raise Stop(f"dj_align_orig.json 不見了，{'、'.join(others)} 的停頓沒辦法照原本的時間重切。{GIVE_UP}，再跑 --rebuild")
            write_object(self.orig, read_object(self.align))  # what dj_pause.py would copy, but never half written
        for key, args in todo:
            self.ensure_kept(key)
            code = self.run("dj_pause.py", key, *args, what=f"幫 {key} 插停頓")
            if code != 0:
                raise Stop(f"幫 {key} 插停頓沒有跑完（結束代碼 {code}），原因在上面。最常見的是 --pause 寫的字不在這句裡（上游只說 substring not found）："
                           f"照 battle.json 裡這句的字，用 --pause \"{key} 字=秒\" 給正確的設定，再跑同一個指令；其他原因改好後照原樣再跑；{GIVE_UP}")
            self.realign()  # dj_pause.py put the other paused lines' unpaused times back into dj_align.json

    def restore_notes(self) -> None:
        """Put back the ASR notes of lines this run did not record: upstream rewrites asr_picks.json with its own lines."""
        notes = (self.pending() or {}).get("notes") or {}
        current = self.notes_now()
        back = {name: kept["note"] for name, kept in notes.items()
                if name not in current and isinstance(kept, dict) and kept.get("wav")
                and kept.get("wav") == digest(self.voice / f"{name}.wav")}
        if back:
            write_object(self.picks, {**current, **back})

    def remember(self, plan: dict[str, list[str]], approved: list[str]) -> None:
        for key, args in plan.items():
            now = digest(self.wav(key))
            self.ledger["pauses"][key] = {"args": args, "wav": now}
            if key in approved:
                self.ledger["approved"][key] = now  # a person heard this take; `colab film … audio` needs ALLOW_REVIEW=1
            else:
                self.ledger["approved"].pop(key, None)
        self.ledger.pop("pending", None)
        self.save()

    def save(self) -> None:
        write_object(self.voice / LEDGER, self.ledger)


def check_ready(film: Film, keys: list[str], rebuild: bool, detect_old: bool = True) -> None:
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
    if not rebuild and not (film.dir / "out" / "voice" / "ref_K.wav").is_file():
        raise Stop("out/voice/ref_K.wav 不在：上游 dj 會用 Breeze TTS 2 重新設計參考音，只有這次重念的句子會換成新聲音。"
                   "先放回原本的 ref_K.wav；要換 DJ 聲音就照 rap-battle 說明整片重念")
    if not rebuild and detect_old:
        try:
            old = read_object(film.orig) if film.orig.is_file() else None
        except Stop as why:
            raise Stop(f"{why}。dj_align_orig.json 壞了（多半是手動插停頓時被中斷）：先跑一次 --rebuild，"
                       "每一句插過停頓的句子都要給 --pause（工具會把它們換回原檔、重新對齊、全部重插）") from why
        for key in film.paused_lines():
            seconds = wav_seconds(film.kept(key))
            times = (old or {}).get(key)
            last = times[-1][2] if isinstance(times, list) and times and isinstance(times[-1], list) and len(times[-1]) == 3 else None
            if old is None or (seconds is not None and isinstance(last, (int, float)) and last > seconds + END_SLACK):
                raise Stop(f"dj_{key}_orig.wav 還在，但 dj_align_orig.json " + ("不在" if old is None else f"裡 {key} 的時間比原檔還長")
                           + "：這支片照舊版說明清掉或重建過 dj_align_orig.json，插過停頓的句子時間已經亂了。先跑一次 --rebuild，"
                             "每一句插過停頓的句子都要給 --pause（工具會把它們換回原檔、重新對齊、全部重插）")


def resolve_pauses(film: Film, keys: list[str], given: dict[str, list[str]]) -> dict[str, list[str]]:
    """The pause for each line: given now, else what this tool left on it (if its recording is unchanged), else none
    when the line has neither a pause original nor a recorded pause. Anything else has to be given."""
    plan, missing = {}, []
    for key in keys:
        known = film.remembered(key)
        if key in given:
            plan[key] = given[key]
        elif known is not None:
            plan[key] = known
        elif film.kept(key).is_file() or film.saved(key):
            missing.append(key)
        else:
            plan[key] = []
    if missing:
        old = [f"{key} 上次記下的是「{' '.join(film.saved(key))}」，照舊就寫 --pause \"{key} {' '.join(film.saved(key))}\""
               for key in missing if film.saved(key)]
        raise Stop(f"{'、'.join(missing)} 的停頓不是這個工具上次留下的樣子（第一次用、之後手動改過，或口白已經換過）："
                   f"用 --pause 給現在要的設定，例如 --pause \"{missing[0]} 字=秒\"（寫那句要停頓的字和秒數）；"
                   f"這次不要停頓就寫 --pause \"{missing[0]}\"" + ("。" + "；".join(old) if old else ""))
    return plan


def describe(pending: dict) -> str:
    return f"重念 {' '.join(pending.get('keys') or [])}" if pending.get("mode") == "redo" else "--rebuild"


def unfinished(pending: dict) -> str:
    return f"上一次 dj_redo（{describe(pending)}）還沒做完：先用一樣的參數再跑一次把它做完；{GIVE_UP}"


def failure(result: dict, good: list[str], code: int | None) -> Stop:
    failed, missing, early, cut = result["failed"], result["missing"], result["early"], result["cut"]
    if not (failed or missing or early or cut):
        return Stop(f"上游沒有正常結束（結束代碼 {code}），原因在上面；這幾句都念好、也過了聽寫，不用改 dj.tts："
                    f"處理好再跑同一個指令，會接著對齊、插停頓；{GIVE_UP}")
    why = "；".join(part for part in (f"沒過聽寫：{'、'.join(failed)}" if failed else "",
                                      f"候選全被判句尾截斷：{'、'.join(cut)}" if cut else "",
                                      f"上游在補抽做完之前就停了：{'、'.join(early)}" if early else "",
                                      f"沒有念完或沒有聽寫結果：{'、'.join(missing)}" if missing else "") if part)
    advice = []
    if failed or cut:
        advice.append("沒過聽寫或全被截斷的句子，改 battle.json 的 dj.tts（截斷的可以把句尾改成「……」或換個說法；同一句同一個 seed 會念出同一版，"
                      "照原樣重跑不會變）後再跑同一個 dj_redo 指令，只會重念沒過的句子"
                      + ("；人實際聽過那幾句、確定只是聽寫聽錯，就在同一個指令加 --allow-review，會留下剛念好的這一版"
                         if failed and not (cut or early or missing) else ""))
    if early or missing:
        advice.append("補抽沒做完或沒念完的句子，多半是上游中途出錯（例如 ComfyUI 沒起來、顯存不夠，原因在上面）："
                      "處理好再照原樣跑同一個指令，會重念這幾句，不用改 dj.tts")
    return Stop("重念沒有過（" + why + "）。上面是上游的訊息，不要照它手動刪 cand 或加 ALLOW_REVIEW。" + "。".join(advice)
                + (f"（{'、'.join(good)} 已經通過，留著）" if good else "") + f"；{GIVE_UP}")


def next_steps(film: Film) -> str:
    """What comes after a finished run: pauses still to put back, lines nobody passed, takes a person kept."""
    lines = film.lines()
    picks = film.notes_now()
    heard = film.ledger["approved"]

    def kept_by_person(key: str) -> bool:
        return bool(heard.get(key)) and heard.get(key) == digest(film.wav(key))

    waiting = sorted(k for k in lines if film.saved(k) and not film.kept(k).is_file())
    unpassed = sorted(k for k in lines if isinstance(picks.get(f"dj_{k}"), dict) and picks[f"dj_{k}"].get("needs_review")
                      and not kept_by_person(k))
    person = sorted(k for k in lines if kept_by_person(k))
    steps = []
    if waiting:
        steps.append(f"{'、'.join(waiting)} 記著停頓，卻沒有插停頓的原檔（多半是換過 DJ 聲音）：先用同一支工具對這個片資料夾跑 --rebuild 把停頓插回去")
    if unpassed:
        steps.append(f"{'、'.join(unpassed)} 還沒過聽寫、也沒有人放行：照 rap-battle 說明處理（改 dj.tts 重念，或人聽過後放行）")
    steps.append("再跑 audio" if steps else "接著跑 audio")
    if person:
        steps.append(f"{'、'.join(person)} 是人聽過留下的那一版：用 colab film 跑 audio 時要帶 --env ALLOW_REVIEW=1"
                     "（含 dj 時先單獨跑 dj、不帶它；本機跑 audio 不用）")
    return "。".join(steps) + "；H3 拍過的 DJ 鏡要重拍，見 rap-battle 說明。"


def settle(film: Film) -> dict:
    """After make_battle.py dj (or after a run that stopped during it): sort this run's lines, then put back the other
    lines' ASR notes. Their old notes were taken out before recording, so a note is new. A line whose check failed counts
    as failed only when upstream finished its second round for it (it re-draws seeds 101-104 before giving up)."""
    pending = film.pending()
    try:
        picks = film.notes_now()
    except Stop:
        # upstream stopped while writing the notes: this run's lines count as not recorded, the others' notes come back
        film.note_backup()
        film.set_aside(film.picks)
        say(f"asr_picks.json 只寫了一半（上游寫聽寫結果時被中斷），移到 {film.backup}；這一輪的句子當作沒念完，其他句的聽寫結果放回去")
        picks = {}
    noted = film.picks.stat().st_mtime if film.picks.is_file() else None

    def fresh(path: Path) -> bool:
        # upstream writes every take before asr_picks.json, also in its second round, which rewrites the takes that
        # passed: a file written after the notes was not checked
        return noted is not None and path.stat().st_mtime <= noted

    def second_round_done(key: str) -> bool:
        for seed in range(101, 105):
            takes = [p for p in (film.voice / "cand" / f"dj_{key}_s{seed}.wav", film.voice / "cand_trunc" / f"dj_{key}_s{seed}.wav")
                     if p.is_file()]
            if not takes or not fresh(takes[0]):
                return False
        return True

    made = pending.setdefault("made", {})
    for key in list(pending.get("todo") or []):
        for path in (film.wav(key), *film.candidates(key)):
            if path.is_file():
                made[film.rel(path)] = digest(path)
    result = {"failed": {}, "missing": [], "early": [], "cut": []}
    for key in list(pending.get("todo") or []):
        note, wav = picks.get(f"dj_{key}"), film.wav(key)
        if not isinstance(note, dict) or (wav.is_file() and not fresh(wav)):
            result["missing"].append(key)
        elif not note.get("needs_review"):
            if wav.is_file():
                pending["passed"][key] = digest(wav)
            else:
                result["missing"].append(key)
        elif not second_round_done(key):
            result["early"].append(key)
        elif wav.is_file():
            result["failed"][key] = digest(wav)
        else:
            result["cut"].append(key)  # upstream's "no candidate" note: every take was cut short
    pending.update(result, stage="dj")
    pending.pop("todo", None)
    film.save()
    film.restore_notes()  # after the results are saved: rewriting asr_picks.json changes its time
    return result


def require_recordings(film: Film, rebuild: bool) -> None:
    """dj_align.py aligns every line in battle.json, so every one needs a recording (or, for --rebuild, its original)."""
    absent = [k for k in film.lines() if not film.wav(k).is_file() and not (rebuild and film.kept(k).is_file())]
    if absent:
        raise Stop(f"{'、'.join(absent)} 還沒有口白檔，dj_align.py 要每一句都有："
                   + ("先跑 dj 把每一句念好（候選全被判句尾截斷的句子要先改 dj.tts），再跑 --rebuild" if rebuild else
                      f"先把它們從 battle.json 的 dj.lines 暫時拿掉，用同一個指令做完這一輪，再加回來重念；{GIVE_UP}"))


def redo(film: Film, keys: list[str], given: dict[str, list[str]], same_voice: bool = False) -> None:
    extra = [key for key in given if key not in keys]
    if extra:
        raise Stop(f"--pause 只能給這次重念的句子（{'、'.join(extra)} 不在裡面）；只想改別句的停頓，就在 Voice 環境直接跑 dj_pause.py，"
                   "再跑一次 dj_align.py")
    pending = film.pending()
    if pending and (pending.get("mode") != "redo" or pending.get("keys") != sorted(keys)):
        raise Stop(unfinished(pending))
    # an unfinished run is checked by its own progress, not by how a film left by the old note looks
    check_ready(film, keys, rebuild=False, detect_old=pending is None)
    ref = film.dir / "out" / "voice" / "ref_K.wav"
    if pending and "ref" in pending and digest(ref) != pending.get("ref"):
        raise Stop("參考音 out/voice/ref_K.wav 在這一輪開始之後換過了（換了 DJ 聲音）：這一輪念好的舊聲音不能和新聲音混用。"
                   "用 --abandon 放棄這一輪（舊聲音的檔不會放回），再照 rap-battle 說明的換聲音順序整片重念")
    if not pending:
        now = digest(ref)
        known = {k: film.voice_of(k) for k in film.lines() if k not in keys and film.wav(k).is_file()}
        other = [k for k, voice in known.items() if voice is not None and voice != now]
        if other:
            raise Stop(f"{'、'.join(other)} 是用另一個參考音念的（這個工具念的時候記下的參考音，和現在的 out/voice/ref_K.wav 不同）："
                       "參考音換過，只重念部分句子會一句換一個聲音。要換聲音就照 rap-battle 說明整片重念（清掉 dj_*），不換就把原本的 ref_K.wav 放回去")
        # lines this tool never recorded: upstream designs the reference first and records the lines after it, so a
        # reference newer than lines that stay as they are was redesigned without them (the slack covers a whole out/
        # unpacked by colab film at once, which also hides a reference redesigned on the cloud machine)
        stale = [k for k, voice in known.items() if voice is None and not same_voice
                 and film.wav(k).stat().st_mtime < ref.stat().st_mtime - 120]
        if stale:
            raise Stop(f"out/voice/ref_K.wav 比 {'、'.join(stale)} 的口白新（兩分鐘以上）：參考音多半重新設計過，這幾句還是舊聲音，只重念部分句子會一句換一個聲音。"
                       "要換聲音就照 rap-battle 說明整片重念（清掉 dj_*）；不換就把原本的 ref_K.wav 放回去。"
                       "已經放回原本那一個（例如用複製的方式放回，檔案時間才變新），確定是同一個聲音，就在同一個指令加 --same-voice")
    if pending:
        plan = {k: list(v) for k, v in pending["plan"].items()}
        plan.update(given)
        stage = pending.get("stage", "start")
        say(f"接著做上一次沒做完的：{'、'.join(keys)}")
        if stage == "recording" and film.dry:
            say("上一次停在重念：真的跑時會先讀聽寫結果，再決定哪些要重念")
        elif stage == "recording":  # stopped while recording or right after: finish the bookkeeping first
            result = settle(film)
            stage = "dj"
            if result["failed"] or result["cut"]:
                stop = failure(result, [k for k in keys if k in pending["passed"]], None)
                if film.allow_review:  # these results were never reported, so nobody heard these takes yet
                    stop = Stop("這次的 --allow-review 不算：上一次在報告聽寫結果之前就停了，下面這幾句剛念好的那一版還沒有人聽過。"
                                "先聽過，確定只是聽寫聽錯，再加 --allow-review 跑同一個指令。" + str(stop))
                raise stop
        passed = {k for k, h in pending.get("passed", {}).items() if h and h == digest(film.wav(k))}
        failed = pending.get("failed") if isinstance(pending.get("failed"), dict) else {}
        approved = list(pending.get("approved") or [])
    else:
        if film.allow_review:
            raise Stop("--allow-review 只用在 dj_redo 上一次停在「重念沒有過」、人已經聽過剛念好的那幾句之後（同一個指令再跑一次時加上）。"
                       "第一次跑不要加：新念的句子還沒有人聽過")
        plan, stage, passed, failed, approved = resolve_pauses(film, keys, given), "start", set(), {}, []
    todo = [k for k in keys if k not in passed]
    if stage in ("start", "dj"):
        others = [k for k in film.lines() if k not in keys and not film.wav(k).is_file()]
        if others:
            raise Stop(f"battle.json 裡 {'、'.join(others)} 還沒有口白檔：make_battle.py dj 會順便念它們，這個工具卻不會檢查它們有沒有過聽寫。"
                       + ("把它們也加進這次要重念的句子" if not pending else
                          f"先把它們從 battle.json 的 dj.lines 暫時拿掉，用同一個指令做完這一輪，再加回來和要重念的句子一起跑；{GIVE_UP}"))
    say("重念：" + ("、".join(todo) if stage in ("start", "dj") and not film.allow_review and todo else "（沒有）")
        + ("；已經通過、留著：" + "、".join(sorted(passed)) if passed else "")
        + "；停頓：" + "；".join(f"{k} {' '.join(plan[k]) or '不插'}" for k in keys))
    if film.dry:
        say("試跑，沒有動任何檔。")
        return
    if pending:
        film.restore_notes()  # a run stopped after upstream rewrote asr_picks.json gets the other lines' notes back
    if pending and given:
        pending["plan"] = plan
        film.save()
    if stage in ("start", "dj"):
        if film.allow_review:
            unheard = [k for k in todo if not failed.get(k) or failed.get(k) != digest(film.wav(k))]
            if unheard:
                raise Stop(f"{'、'.join(unheard)} 不是上一次停在聽寫沒過的那一版（沒有念出來、念到一半停了，或之後換過檔）："
                           "--allow-review 只能留下人聽過的那一版。先不加 --allow-review 再跑同一個指令")
            approved = sorted(todo)
            say("照 --allow-review 留下人聽過的這幾句，不重念：" + ("、".join(approved) or "（沒有）"))
        else:
            current = film.notes_now()  # before a new run begins: a broken file stops it with nothing changed
            if not pending:
                files = [p for key in keys for p in (film.wav(key), film.kept(key), *film.candidates(key))]
                pending = film.begin("redo", keys, plan, files + [film.align, film.orig, film.picks])
            film.note_backup()
            skip = {f"dj_{k}" for k in todo}
            notes = {name: {"note": note, "wav": digest(film.voice / f"{name}.wav")}
                     for name, note in current.items() if name not in skip and (film.voice / f"{name}.wav").is_file()}
            for path in (film.picks, film.align, film.orig):
                film.keep_copy(path)
            if skip & current.keys():
                # only results written after this point count: upstream writes each take first and asr_picks.json last,
                # and a run that stops while moving files must not find these lines' old results either
                write_object(film.picks, {name: note for name, note in current.items() if name not in skip})
            pending.update(stage="recording", todo=todo, plan=plan, notes=notes)
            film.save()  # before anything moves or upstream rewrites asr_picks.json
            for key in todo:
                for path in [film.wav(key), film.kept(key), *film.candidates(key)]:
                    film.set_aside(path)
            say(f"舊檔移到 {film.backup}")
            code = film.run("make_battle.py", "dj", what="重念 DJ 口白")
            result = settle(film)
            if code != 0 or any(result.values()):
                raise failure(result, [k for k in keys if k in film.pending()["passed"]], code)
            approved = []
        film.pending().update(stage="aligned", approved=approved)
        film.save()
    made = film.pending().get("kept") or {}
    for key in keys:
        if made.get(key) and made.get(key) == digest(film.kept(key)):
            # an earlier attempt of this run already wrote the untouched take: cut from it again, whatever an
            # interrupted cut left in dj_<key>.wav, or drop it when the line no longer gets a pause
            film.note_backup()
            copy_whole(film.kept(key), film.wav(key))
            if not plan[key]:
                film.set_aside(film.kept(key))
    require_recordings(film, rebuild=False)
    film.realign()
    film.sync_untouched()
    film.pause_all({k: plan[k] for k in keys})
    backups = list(film.pending().get("backups") or [])
    film.note_voices()
    film.remember({k: plan[k] for k in keys}, approved)
    say("做完了：" + "、".join(keys) + " 的口白、對齊" + ("與停頓" if any(plan[k] for k in keys) else "") + "都好了"
        + (f"。這一輪開始前的舊檔在 {backups[0]}" if backups else "") + "。" + next_steps(film))


def rebuild(film: Film, given: dict[str, list[str]]) -> None:
    pending = film.pending()
    if pending and pending.get("mode") != "rebuild":
        raise Stop(unfinished(pending) + "，之後再跑 --rebuild")
    check_ready(film, [], rebuild=True)
    lines = film.lines()
    unknown = [key for key in given if key not in lines]
    if unknown:
        raise Stop(f"battle.json 的 dj.lines 裡沒有 {'、'.join(unknown)}")
    if pending:
        plan = {**{k: list(v) for k, v in pending["plan"].items()}, **given}
        approved = list(pending.get("approved") or [])
    else:
        paused = film.paused_lines()
        missing = [key for key in paused if key not in given and film.remembered(key) is None]
        if missing:
            raise Stop(f"{'、'.join(missing)} 有停頓，但不是這個工具上次留下的樣子：--rebuild 要知道每一句現在的設定，用 --pause 給"
                       f"（例如 --pause \"{missing[0]} 字=秒\"）")
        # lines with no pause original now (a new voice cleared them) are paused again from the settings
        saved = {k: film.saved(k) for k in lines if k not in paused and film.saved(k) is not None}
        plan = {**saved, **{k: film.remembered(k) or [] for k in paused}, **given}
        # a take a person approved stays approved once its pauses are cut again
        approved = sorted(k for k, h in film.ledger["approved"].items() if h and h == digest(film.wav(k)))
    require_recordings(film, rebuild=True)
    say("重建：" + ("；".join(f"{k} {' '.join(v) or '不插'}" for k, v in sorted(plan.items())) or "沒有要插的停頓")
        + "。只有這裡列出的停頓會插回去，沒有紀錄、這次也沒給的不會自己回來")
    if film.dry:
        say("試跑，沒有動任何檔。")
        return
    if not pending:
        keys = sorted(set(plan) | set(film.paused_lines()))
        # a rebuild that stops halfway keeps every setting, the approvals included
        pending = film.begin("rebuild", keys, plan, [p for k in keys for p in (film.wav(k), film.kept(k))] + [film.align, film.orig],
                             approved)
    elif given:
        pending["plan"] = plan
        film.save()
    film.note_backup()
    for key in sorted(plan):
        if not film.kept(key).is_file():
            film.keep_copy(film.wav(key))  # paused for the first time here: dj_pause.py will overwrite it
    for key in film.paused_lines():  # back to the untouched take; copied first, so a failure leaves the line as it was
        film.keep_copy(film.kept(key))
        film.set_aside(film.wav(key))
        try:
            shutil.move(str(film.kept(key)), str(film.wav(key)))
        except OSError as exc:
            raise Stop(f"dj_{key}_orig.wav 換不回 dj_{key}.wav（{exc}）：關掉開著它的程式，再跑同一個指令") from exc
    film.keep_copy(film.align)
    film.set_aside(film.orig)
    if film.backup.exists():
        say(f"舊檔移到 {film.backup}")
    film.realign()
    film.pause_all(plan)
    backups = list(film.pending().get("backups") or [])
    film.remember(plan, [k for k in approved if k in plan])
    say("做完了：照上面列的設定重插停頓" + (f"。這一輪開始前的舊檔在 {backups[0]}" if backups else "") + "。" + next_steps(film))


def put_settings_back(film: Film, pending: dict) -> None:
    """The run's settings as they were before it, and no settings file left behind when there was none."""
    settings = pending.get("settings") if isinstance(pending.get("settings"), dict) else {}
    for part in ("pauses", "approved"):
        for key, value in (settings.get(part) or {}).items():
            if value is None:
                film.ledger[part].pop(key, None)
            else:
                film.ledger[part][key] = value
    film.ledger.pop("pending", None)
    if pending.get("had_settings") is False and not any(film.ledger[part] for part in ("pauses", "approved", "voices")) \
            and set(film.ledger) <= {"pauses", "approved", "voices"}:
        film.set_aside(film.voice / LEDGER)
    else:
        film.save()


def old_voice_files(film: Film, pending: dict, before: dict) -> tuple[list[Path], list[Path]]:
    """This run's takes, untouched takes and candidates, split in two: the ones recorded with the reference voice it
    began with, told by their digests (the ones it noted, and the ones it found before it began), and the ones it cannot
    tell. File times are not used: copying a folder that keeps them (Finder, Explorer, cp -p, rsync -a), changing
    permissions or unpacking rewrites them, and a take of the new voice would pass for an old one. What it cannot tell is
    a take recorded with the new voice, or one upstream wrote while this tool was stopped mid-recording (nothing noted)."""
    made = pending.get("made") if isinstance(pending.get("made"), dict) else {}
    found, unknown = [], []
    for key in pending.get("keys") or []:
        own = {(pending.get(part) or {}).get(key) for part in ("passed", "failed", "kept")} - {None}
        for path in (film.wav(key), film.kept(key), *film.candidates(key)):
            if not path.is_file():
                continue
            now, rel = digest(path), film.rel(path)
            (found if now in own or now in (before.get(rel), made.get(rel)) else unknown).append(path)
    return found, unknown


def abandon(film: Film) -> None:
    pending = film.pending()
    if not pending:
        raise Stop("沒有還沒做完的 dj_redo，不用放棄")
    before = pending.get("before") if isinstance(pending.get("before"), dict) else {}
    backups = [Path(b) for b in pending.get("backups") or []]
    leftovers = [p for p in sorted(film.voice.glob("*.tmp")) if film.rel(p) not in before]  # left by an interrupted write
    if "ref" in pending and digest(film.dir / "out" / "voice" / "ref_K.wav") != pending.get("ref"):
        # the DJ voice changed after this run began: its old-voice files must not come back over the new voice, and
        # what it recorded with the old voice goes too (it would pass for a line already recorded)
        old, unknown = old_voice_files(film, pending, before)
        say(f"放棄上一次 dj_redo（{describe(pending)}）：參考音 out/voice/ref_K.wav 在這一輪之後換過了（換了 DJ 聲音），舊聲音的檔不放回；"
            f"這一輪用舊聲音念出來的口白與候選，認得出來的（{len(old)} 個）移開，停頓設定放回開始前的樣子")
        if unknown:
            say(f"這幾句有 {len(unknown)} 個檔認不出是哪個聲音念的，留在原處沒動：{'、'.join(film.rel(p) for p in unknown)}。"
                "換聲音之後已經用新聲音念過這幾句，它們就是新聲音，留著；沒有念過、或不確定（例如上一輪重念到一半時這個工具被關掉），"
                "就照 rap-battle 說明換聲音的順序，清掉 out/voice/ming 的 dj_* 再整片重念")
        if film.dry:
            say("試跑，沒有動任何檔。")
            return
        for path in old + leftovers:
            film.set_aside(path)
        put_settings_back(film, pending)
        say("放棄完成" + (f"；這一輪開始前的舊檔留在 {backups[0]}" if backups else "")
            + (f"；這一輪用舊聲音念出來的檔移到 {film.backup}" if old else ""))
        return
    back, lost = [], []
    for rel, was in sorted(before.items()):
        path = film.dir / rel
        if digest(path) == was:
            continue
        source = next((b / rel for b in backups if was and digest(b / rel) == was), None)
        if was and source is None:
            lost.append(rel)
        back.append((path, source))
    if lost:
        raise Stop(f"找不到這幾個檔在這一輪開始前的版本：{'、'.join(lost)}（備份資料夾被移走或改過）。沒有動任何檔；"
                   f"還是可以用原本的指令（{describe(pending)}）把這一輪做完")
    made = [c for key in (pending.get("keys") or []) for c in film.candidates(key) if film.rel(c) not in before] + leftovers
    restored = sum(1 for _, source in back if source is not None)
    say(f"放棄上一次 dj_redo（{describe(pending)}）：放回 {restored} 個檔、移開 {len(back) - restored + len(made)} 個這一輪做出來的檔，"
        "停頓設定也放回開始前的樣子")
    if film.dry:
        say("試跑，沒有動任何檔。")
        return
    for path, source in back:
        film.set_aside(path)  # what the run left goes to this backup
        if source is not None:
            copy_whole(source, path)
    for path in made:
        film.set_aside(path)
    put_settings_back(film, pending)
    say("放棄完成，檔案回到這一輪開始前的樣子" + (f"；這一輪做出來的檔移到 {film.backup}" if film.backup.exists() else ""))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dj_redo.py", description="重念饒舌對決的 DJ 口白，並依序重新對齊、重插停頓。")
    parser.add_argument("film")
    parser.add_argument("keys", nargs="*")
    parser.add_argument("--pause", action="append", default=[])
    parser.add_argument("--python", type=Path, default=None)
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--abandon", action="store_true")
    parser.add_argument("--allow-review", action="store_true")
    parser.add_argument("--same-voice", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        folder = Path(args.film).expanduser()
        if not folder.is_dir():
            raise Stop(f"找不到片資料夾 {folder}：相對路徑以目前目錄為準（在副本根目錄就是 pipeline/<片名>），也可以給絕對路徑")
        keys = list(dict.fromkeys(k[3:] if k.startswith("dj_") else k for k in args.keys))
        given = dict(parse_pause(spec) for spec in args.pause)
        if sum((args.rebuild, args.abandon, bool(keys))) != 1:
            raise Stop("要嘛列出要重念的句子，要嘛只跑 --rebuild 或 --abandon（不能一起）")
        if (args.rebuild or args.abandon) and (args.allow_review or args.same_voice):
            raise Stop(f"{'--allow-review' if args.allow_review else '--same-voice'} 只用在重念句子時，--rebuild 不念任何句子，--abandon 也不念")
        if args.abandon and given:
            raise Stop("--abandon 不接 --pause：它只把上一輪改過的檔和設定放回去")
        film = Film(folder, (args.python or default_python()).expanduser(), args.allow_review, args.dry_run)
        if args.abandon:
            abandon(film)
        elif args.rebuild:
            rebuild(film, given)
        else:
            redo(film, keys, given, args.same_voice)
    except Stop as why:
        print(f"STOP：{why}", flush=True)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
