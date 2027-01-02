#!/usr/bin/env bash
set -euo pipefail

CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
PYTHON_TOOLS_HOME="${PYTHON_TOOLS_HOME:-$CODEX_HOME/python-tools}"
TAIGI_HOME="${TAIGI_HOME:-$PYTHON_TOOLS_HOME/taigi-teaching-agent}"
BIN_DIR="${BIN_DIR:-$PYTHON_TOOLS_HOME/bin}"
SOURCE_REPO="${SOURCE_REPO:-https://github.com/mathruffian-dot/taigi-teaching-agent.git}"
PYTHON_VERSION="${PYTHON_VERSION:-3.12}"
case "$TAIGI_HOME" in /*) ;; *) TAIGI_HOME="$PWD/$TAIGI_HOME" ;; esac
case "$BIN_DIR" in /*) ;; *) BIN_DIR="$PWD/$BIN_DIR" ;; esac

for tool in git uv ffmpeg; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "$tool is required. Install it first, then rerun this script." >&2
    exit 1
  fi
done

work="$(mktemp -d)"
trap 'rm -rf "$work" "$TAIGI_HOME/.venv.new"' EXIT
mkdir -p "$(dirname "$TAIGI_HOME")" "$BIN_DIR"

if [ -d "$TAIGI_HOME/.git" ]; then
  echo "Using existing repo: $TAIGI_HOME"
elif [ -e "$TAIGI_HOME" ]; then
  echo "Target exists but is not a git repo: $TAIGI_HOME" >&2
  echo "Move it aside or set TAIGI_HOME to another path." >&2
  exit 1
else
  git clone "$SOURCE_REPO" "$TAIGI_HOME"
fi

# Move to the latest upstream default branch; keep local edits untouched.
target=origin/HEAD
changed="$(git -C "$TAIGI_HOME" status --porcelain --untracked-files=no)"
if [ -n "$changed" ]; then
  echo "Tracked files have local changes; skipping upstream update: $TAIGI_HOME" >&2
  echo "$changed" >&2
  target=HEAD
else
  git -C "$TAIGI_HOME" fetch origin
  git -C "$TAIGI_HOME" remote set-head origin --auto >/dev/null
fi

cat > "$work/taigi_mac.py" <<'TAIGI_MAC_PY'
#!/usr/bin/env python3
"""Mac entry point for taigi-teaching-agent.

Upstream tags the romanisation, speaks sentences and lays out the documents.
This file decides what goes in and what may leave:
  - a lesson folder is built from the case file in one go, or not at all;
  - every file in it is listed with its hash, so anything added, removed or
    changed afterwards is noticed;
  - a folder is released only when the teacher's sheet matches it line by line.
Upstream files are never edited, so `git checkout` updates keep working.
"""
from __future__ import annotations

import argparse
import ast
import atexit
import contextlib
import copy
import datetime
import difflib
import hashlib
import html
import http.client
import json
import math
import os
import re
import runpy
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AUDIO_BASE = os.environ.get("TAIGI_AUDIO_BASE", "https://r2-assets.moedict.tw/audio/t")
DICT_BASE = os.environ.get("TAIGI_DICT_BASE", "https://www.moedict.tw/t")
RAW_DIR = "data/official_materials/raw"
MANIFEST = "產出清單.json"
DRAFT_SHEET = "00_未審核_教師審核單.md"
DONE_SHEET = "00_已審核_教師審核單.md"
DOCUMENTS = ("student_worksheet.docx", "teacher_guide.docx", "exam_paper.docx", "exam_answer_key.docx",
             "quiz_bank.json", "quiz_teacher_key.md", "teaching_slides.pptx", "interactive_website.html",
             "teacher_review_report.md")
SMALLEST = 18  # points, on slides
LONGEST = 160  # characters in one drafted sentence
EDITABLE = (".docx", ".pptx")  # layout may be adjusted by hand; the sheet then asks for a page-by-page look
FOR_STUDENTS = "student_worksheet.docx、exam_paper.docx、interactive_website.html（連同 audio、images）與 games"
WORD, SENTENCE, HUMAN = "辭典原檔", "意傳合成", "真人錄音"
SCORE_BUTTON = re.compile(r'\s*<button class="speak-eval-btn".*?</button>', re.S)
WEB_FONT = re.compile(r'\s*<link[^>]*fonts\.g(?:oogleapis|static)\.com[^>]*>')
# Chinese fonts lack the tone-8 mark, so letters come from a Latin font that has it. Tahoma keeps it
# apart from the dot of an i in bold and italic as well; Helvetica Neue does not.
PAGE_STYLE = ('<style>*{font-family:Tahoma,Arial,"Helvetica Neue","Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif'
              '!important}</style>\n</head>')
CREDITS = {WORD: "教育部《臺灣台語常用詞辭典》錄音（CC BY-ND 3.0 臺灣）", SENTENCE: "意傳科技語音合成", HUMAN: "真人錄音"}
WIDE = str.maketrans('<>&"', "＜＞＆＂")
SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
NOBODY = {"未審核", "尚未審核", "未審", "未填", "待填", "待補", "待審", "待定", "無", "沒有", "不詳", "none", "null", "n/a", "na", "tbd"}
FIELDS = {  # everything a case may hold; anything else would be left out of the material without a word
    "case": ("title", "grade", "duration_minutes", "curriculum", "vocabulary", "dialogues", "questions", "official_materials"),
    "curriculum": ("learning_performance", "learning_content"),
    "vocabulary": ("hanji", "zh_tw", "tailo_diacritic", "audio", "image"),
    "dialogues": ("role", "hanji", "zh_tw", "tailo_diacritic", "audio"),
    "questions": ("id", "question", "options", "answer_index", "explanation"),
}
CONTRACT = {
    "taigi/__main__.py": ["main"],
    "src/agent/content_checker.py": ["check_lesson_content"],
    "src/agent/outline_generator.py": ["TaigiOutlineGenerator.generate_outline",
                                       "TaigiOutlineGenerator._generate_via_mock"],
    "src/generators/game_generator.py": ["GAME_META", "GameGenerator.generate", "GameGenerator._collect_vocab",
                                         "GameGenerator._collect_dialogues"],
    "src/generators/material_generator.py": [
        f"MaterialGenerator.{name}" for name in
        ("__init__", "_attach_official_generation_assets", "_flatten_recommended_materials", "_generate_docx", "_generate_exam_docx",
         "_generate_quiz_bank", "_generate_pptx", "_generate_html", "_generate_review_report")],
    "src/rag/retriever.py": [
        f"TaigiRetriever.{name}" for name in
        ("retrieve_official_materials", "recommend_official_materials", "recommend_official_generation_assets")],
    "src/tailo/piauim.py": ["Piauim.__init__", "Piauim.piau"],
    "src/tts/generator.py": ["TaigiTTS._synthesize_ithuan", "TaigiTTS._synthesize_concatenative"],
    "scripts/analyze_official_materials.py": ["load_catalog", "extract_pdf_text", "main"],
}


class Stop(Exception):
    """A problem the user has to deal with; shown without a traceback."""


def say(text: str) -> None:
    print(text, file=sys.stderr)


def no_repeats(pairs: list) -> dict:
    found = {}
    for key, value in pairs:  # Python would keep the last one and say nothing
        if key in found:
            raise ValueError(f"同一層寫了兩次「{key}」，前一個會不見；合併成一個")
        found[key] = value
    return found


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=no_repeats)
    except FileNotFoundError:
        raise Stop(f"找不到 {path}") from None
    except (OSError, ValueError) as exc:
        raise Stop(f"讀不了 {path}：{exc}") from None


def write_json(path, data) -> None:
    try:
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
    except UnicodeEncodeError:
        raise Stop("內容有壞掉的字元（例如半個 emoji），沒有存檔") from None
    Path(path).write_bytes(body)


def nfc(text) -> str:
    return unicodedata.normalize("NFC", str(text))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def report(errors, notes=()) -> int:
    for text in errors:
        say(f"❌ {text}")
    for text in notes:
        say(f"👀 {text}")
    say(f"檢查結果：{len(errors)} 個錯誤，{len(notes)} 項要真人確認")
    return 1 if errors else 0


# ---------- upstream ----------
def contract_problems(root: Path = ROOT) -> list[str]:
    problems = []
    for rel, wanted in CONTRACT.items():
        path = root / rel
        if not path.exists():
            problems.append(f"{rel}：檔案不見了")
            continue
        names = set()
        for node in ast.parse(path.read_text(encoding="utf-8-sig")).body:
            if isinstance(node, ast.FunctionDef):
                names.add(node.name)
            elif isinstance(node, ast.Assign):
                names |= {t.id for t in node.targets if isinstance(t, ast.Name)}
            elif isinstance(node, ast.ClassDef):
                names |= {f"{node.name}.{sub.name}" for sub in node.body if isinstance(sub, ast.FunctionDef)}
        problems += [f"{rel}：找不到 {name}" for name in wanted if name not in names]
    return problems


def load_upstream() -> None:
    problems = contract_problems()
    if problems:
        raise Stop("上游改了介面，這個入口要先更新才能用：\n   " + "\n   ".join(problems))
    sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
    import requests
    original = requests.Session.request

    def request(self, *args, **kwargs):  # upstream turns certificate checks off for some hosts
        kwargs["verify"] = True
        return original(self, *args, **kwargs)
    requests.Session.request = request


def make_tagger(config: dict):
    """Romanisation from ithuan only: its fallback can return several readings at once."""
    from tailo.piauim import Piauim
    tagger = Piauim({"piauim": {**(config.get("piauim") or {}), "moedict_fallback": False}})
    tagger._cache_dir = tempfile.mkdtemp(prefix="taigi_tags_")  # upstream's own cache never expires
    atexit.register(shutil.rmtree, tagger._cache_dir, ignore_errors=True)
    return tagger


def tag(tagger, hanji: str) -> str:
    result = tagger.piau(hanji)
    if not result or not filled(result.get("kip")):
        raise Stop(f"意傳標音沒有回應：「{hanji}」。隔一陣子再跑，或在案例裡填 tailo_diacritic")
    return nfc(result["kip"])


# ---------- text and case checks ----------
def filled(value, number_ok: bool = False) -> bool:
    if number_ok and isinstance(value, (int, float)) and not isinstance(value, bool):
        return True
    return isinstance(value, str) and value.strip().lower() not in ("", "pending", "none", "null")


def hanji_count(text: str) -> int:
    return sum(unicodedata.name(ch, "").startswith("CJK") for ch in text)


def syllables(tailo: str) -> list[tuple[str, str]]:
    """(syllable, what follows it) pairs."""
    return re.findall(r"([A-Za-z][A-Za-z\u0300-\u036fⁿ]*)([^A-Za-z]*)", unicodedata.normalize("NFD", tailo))


def same_reading(a: str, b: str) -> bool:
    """Same syllables and the same neutral-tone marks (--); case, spaces and single hyphens are free."""
    return [(s.lower(), "--" in gap) for s, gap in syllables(a)] == [(s.lower(), "--" in gap) for s, gap in syllables(b)]


def has_latin(text: str) -> bool:
    return any(unicodedata.name(ch, "").startswith("LATIN") for ch in text)


def seed_words() -> dict[str, dict]:
    return {x["hanji"]: x for x in read_json(ROOT / "knowledge/dictionaries/vocabulary_db.json")}


def listed(case: dict, key: str, errors: list[str]) -> list[dict]:
    value = case.get(key)
    if not isinstance(value, list) or not value:
        errors.append(f"{key} 要是有內容的清單")
        return []
    return value


def all_text(value) -> str:
    if isinstance(value, dict):
        value = list(value.values())
    return "".join(map(all_text, value)) if isinstance(value, list) else value if isinstance(value, str) else ""


def unused_fields(label: str, item: dict, kind: str) -> list[str]:
    errors, known = [], FIELDS[kind]
    for key in item:
        if key in known or key == "tailo_numeric" and "tailo_diacritic" in known:  # upstream's samples have it; noted below
            continue
        if kind == "dialogues" and key == "image":
            errors.append(f"{label}不能放 image：只有詞彙的圖會印出來")
            continue
        low = key.lower()
        near = [name for name in known if low and (name.startswith(low) or low.startswith(name))]
        near = near or difflib.get_close_matches(low, known, 1)
        errors.append(f"{label}的 {key} 不會出現在教材上" + (f"，是不是要寫 {near[0]}？" if near else "；")
                      + f"可用的欄位：{'、'.join(known)}")
    return errors


def check_case(case, seeds, folder: Path) -> tuple[list[str], list[str]]:
    """Everything the documents print has to be in the case; nothing is filled in silently."""
    if not isinstance(case, dict):
        return ["案例要是一個 JSON 物件"], []
    errors, notes = unused_fields("案例", case, "case"), []
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", all_text(case)):
        errors.append("有看不見的控制字元或半個 emoji，Word 存不了：找出來刪掉（換行用 \\n）")
    for key in ("title", "grade"):
        if not filled(case.get(key)):
            errors.append(f"{key} 要填文字")
        elif re.search('[<>&"]', case[key]):
            errors.append(f'{key} 不能有 < > & 和半形的 "，改用全形')
    minutes = case.get("duration_minutes")
    if isinstance(minutes, bool) or not isinstance(minutes, int) or minutes <= 0:
        errors.append("duration_minutes 要填分鐘數")

    words, lines = listed(case, "vocabulary", errors), listed(case, "dialogues", errors)
    items = [(f"詞彙第 {i} 個", w, ("hanji", "zh_tw")) for i, w in enumerate(words, 1)]
    items += [(f"對話第 {i} 句", d, ("hanji", "zh_tw", "role")) for i, d in enumerate(lines, 1)]
    for label, item, needed in items:
        if isinstance(item, str) and "role" not in needed:
            if item not in seeds:
                errors.append(f"{label}「{item}」不在內建詞庫，要寫成物件並附 zh_tw")
            continue
        if not isinstance(item, dict):
            errors.append(f"{label}要寫成物件")
            continue
        errors += unused_fields(label, item, "dialogues" if "role" in needed else "vocabulary")
        if "tailo_numeric" in item and "tailo_diacritic" not in item:
            notes.append(f"{label}的 tailo_numeric 不會採用，讀音由程式標；要指定讀音就寫 tailo_diacritic")
        missing =[key for key in needed if not filled(item.get(key), number_ok=key == "role")]
        if missing == ["zh_tw"] and "role" not in needed and item["hanji"] in seeds:
            if "zh_tw" in item:
                errors.append(f"{label}的 zh_tw 要填文字；要用內建詞庫的翻譯就整欄拿掉")
            missing = []
        if missing:
            errors.append(f"{label}缺 {'、'.join(missing)}")
        if "role" not in needed and "/" in str(item.get("hanji")):
            errors.append(f"{label}「{item['hanji']}」含斜線：一筆只放一個詞，分成兩筆寫")
        if "tailo_diacritic" in item and not (filled(item["tailo_diacritic"]) and "/" not in item["tailo_diacritic"]):
            errors.append(f"{label}的 tailo_diacritic 要是一個讀音；不指定就整欄拿掉")
        for key, kinds in (("audio", (".mp3", ".wav", ".m4a")), ("image", (".jpg", ".jpeg", ".png", ".webp"))):
            if key in item and not (filled(item[key]) and item[key].lower().endswith(kinds)
                                    and (folder / item[key]).is_file()):
                errors.append(f"{label}的 {key} 找不到檔案，或不是 {'、'.join(kinds)}")

    for i, q in enumerate(listed(case, "questions", errors), 1):
        if not isinstance(q, dict):
            errors.append(f"第 {i} 題要寫成物件")
            continue
        errors += unused_fields(f"第 {i} 題", q, "questions")
        if "id" in q and not (q["id"] and filled(q["id"], number_ok=True)):
            errors.append(f"第 {i} 題的 id 要是文字或 0 以外的數字；不指定就整欄拿掉")
        errors += [f"第 {i} 題缺 {key}" for key in ("question", "explanation") if not filled(q.get(key))]
        options, answer = q.get("options"), q.get("answer_index")
        if not isinstance(options, list) or not all(filled(o, number_ok=True) for o in options):
            errors.append(f"第 {i} 題的 options 要是文字清單，不能有空白選項")
            continue
        if len(options) < 2 or len({str(o).strip() for o in options}) != len(options):
            errors.append(f"第 {i} 題的選項不到兩個，或有重複")
        if isinstance(answer, bool) or not isinstance(answer, int) or not 0 <= answer < len(options):
            errors.append(f"第 {i} 題的 answer_index 要是 0 到 {len(options) - 1} 的整數")
        if has_latin(" ".join(map(str, [q.get("question"), q.get("explanation"), *options]))):
            notes.append(f"第 {i} 題有羅馬字：題目裡的臺羅不會自動標，要逐字核對")

    if not isinstance(case.get("official_materials", False), bool):
        errors.append("official_materials 只能填 true 或 false")
    curriculum = case.get("curriculum")
    if "curriculum" in case:
        if not isinstance(curriculum, dict) or not all(
                isinstance(v, list) and all(filled(x) for x in v) for v in curriculum.values()):
            errors.append("curriculum 的每一欄都要是文字清單，不能有空白或 pending")
        if isinstance(curriculum, dict):
            errors += unused_fields("curriculum ", curriculum, "curriculum")
    if not (isinstance(curriculum, dict) and any(curriculum.get(k) for k in ("learning_performance", "learning_content"))):
        notes.append("沒有課綱依據：放行前要補上代碼與官方條文")
    return errors, notes


def cmd_case_check(argv) -> int:
    p = argparse.ArgumentParser(prog="case-check", description="產生教材前先檢查案例 JSON")
    p.add_argument("case")
    path = Path(p.parse_args(argv).case).resolve()
    case = read_json(path)
    errors, notes = check_case(case, seed_words(), path.parent)
    if not errors:
        load_upstream()
        from agent.content_checker import check_lesson_content
        notes += check_lesson_content(case)
    return report(errors, notes)


# ---------- sound ----------
def audible(path: Path) -> bool:
    """True when ffmpeg can decode the file and it is louder than background hiss."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace")
    peak = re.search(r"max_volume: (-?[\d.]+) dB", r.stderr)
    return r.returncode == 0 and bool(peak) and float(peak[1]) > -40


def fetch(url: str) -> bytes | None:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "taigi-mac"})
        with urllib.request.urlopen(request, timeout=20) as res:
            return res.read()
    except OSError:
        return None


def dictionary_word(word: str, tailo: str | None, target: Path) -> str | None:
    """Save the dictionary's own recording if it has this word with this reading; return the reading."""
    try:
        entries = json.loads(fetch(f"{DICT_BASE}/{urllib.parse.quote(word, safe='')}.json") or b"{}").get("h") or []
    except (ValueError, AttributeError):
        return None
    for entry in entries:
        reading = nfc(entry.get("T") or "").split("/")[0].strip()  # the recording is the first reading
        number = str(entry.get("_") or "")
        if not number.isdigit() or not reading or (tailo and not same_reading(reading, tailo)):
            continue
        target.write_bytes(fetch(f"{AUDIO_BASE}/{number.zfill(5)}.mp3") or b"")
        if audible(target):
            return reading
        target.unlink()
    return None


def speak(tts, text: str, tailo: str, target: Path) -> None:
    """One sentence from ithuan, or stop: no quieter substitute."""
    tts._synthesize_concatenative = lambda *args, **kwargs: False
    if not tts._synthesize_ithuan(text, str(target), tailo) or not audible(target):
        raise Stop(f"意傳沒有合成出聲音：「{text}」。隔一陣子再跑，或用 audio 指定真人錄音")


def cmd_tts(argv) -> int:
    p = argparse.ArgumentParser(prog="tts", description="念一句；加 --word 改用辭典的單詞錄音")
    p.add_argument("text")
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--tailo", help="指定讀音；不給就自動標")
    p.add_argument("--word", action="store_true")
    config_arg(p)
    a = p.parse_args(argv)
    out = Path(a.output).resolve()
    load_upstream()
    with tempfile.TemporaryDirectory() as tmp:
        if a.word:
            sound = Path(tmp) / "word.mp3"
            tailo = dictionary_word(a.text, a.tailo, sound)
            if not tailo:
                raise Stop(f"辭典沒有「{a.text}」的錄音，或讀音和指定的不同；拿掉 --word 改用意傳")
        else:
            from tts.generator import TaigiTTS
            sound = Path(tmp) / "sentence.wav"
            tailo = a.tailo or tag(make_tagger(read_json(a.config)), a.text)
            speak(TaigiTTS(a.config), a.text, tailo, sound)
        out.parent.mkdir(parents=True, exist_ok=True)
        if subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(sound), str(out)]).returncode:
            raise Stop(f"ffmpeg 寫不出 {out}")
    say(f"{WORD if a.word else SENTENCE}｜{tailo}｜{out}")
    return 0


def cmd_piau(argv) -> int:
    p = argparse.ArgumentParser(prog="piau", description="漢字標臺羅")
    p.add_argument("text")
    config_arg(p)
    a = p.parse_args(argv)
    load_upstream()
    print(tag(make_tagger(read_json(a.config)), a.text))
    return 0


# ---------- building a lesson folder ----------
def config_arg(p) -> None:
    p.add_argument("--config", default=str(ROOT / "config.json"), help=argparse.SUPPRESS)


def beside(out: Path, name: str) -> Path:
    """A new path in the history folder next to the lesson folder."""
    history = out.with_name(out.name + "_舊版")
    history.mkdir(exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    path, n = history / f"{stamp}_{name}", 1
    while path.exists():
        n += 1
        path = history / f"{stamp}-{n}_{name}"
    return path


def read_manifest(out: Path) -> dict:
    if not (out / MANIFEST).is_file():
        raise Stop(f"{out} 沒有 {MANIFEST}：不是教材資料夾，或是舊版產生的，用 generate 重新產生")
    data = read_json(out / MANIFEST)
    kinds = {"built": str, "notes": list, "audio": dict, "files": dict, "games": (list, type(None)), "credit": str}
    if not isinstance(data, dict) or not all(k in data and isinstance(data[k], kind) for k, kind in kinds.items()) or not all(
            isinstance(a, dict) and {"source", "text", "tailo"} <= a.keys() for a in data["audio"].values()):
        raise Stop(f"{MANIFEST} 壞了：用 generate 重新產生")
    return data


def reusable(out: Path) -> dict[tuple, tuple[str, Path]]:
    """Sentences already spoken with the same words and reading, so the free service is asked once."""
    try:
        old = read_manifest(out)
    except Stop:
        return {}
    return {(a["text"], a["tailo"]): (a["source"], out / rel) for rel, a in old["audio"].items()
            if a["source"] != HUMAN and (out / rel).is_file() and sha(out / rel) == old["files"].get(rel)}


def add_sound(gen, item: dict, given: str | None, folder: Path, new: Path, stem: str, word: bool, kept: dict) -> dict:
    text, tailo = item["hanji"], item["tailo_diacritic"]
    target = new / "audio" / f"{stem}.mp3"
    target.parent.mkdir(exist_ok=True)
    if given:
        source, target = HUMAN, target.with_suffix(Path(given).suffix.lower())
        shutil.copyfile(folder / given, target)
        if not audible(target):
            raise Stop(f"{given} 放不出聲音")
    elif (text, tailo) in kept:
        source, before = kept[text, tailo]
        target = target.with_suffix(before.suffix)
        shutil.copyfile(before, target)
    elif word and dictionary_word(text, tailo, target):
        source = WORD
    else:
        source, target = SENTENCE, target.with_suffix(".wav")
        speak(gen.tts, text, tailo, target)
    item["audio_file"] = f"audio/{target.name}"
    return {"source": source, "text": text, "tailo": tailo}


def add_picture(source: Path, target: Path) -> None:
    """Word only shows some kinds of JPEG, so every picture is saved again as a plain one."""
    from PIL import Image, ImageOps
    try:
        with Image.open(source) as picture:
            picture = ImageOps.exif_transpose(picture)
            if picture.mode.startswith("I"):  # 16-bit grey
                picture = picture.convert("I").point(lambda level: level * (1 / 256)).convert("L")
            if picture.mode in ("RGBA", "LA", "P"):
                picture = picture.convert("RGBA")
                picture = Image.alpha_composite(Image.new("RGBA", picture.size, "white"), picture)
            picture = picture.convert("RGB")
            picture.thumbnail((1600, 1600))
            target.parent.mkdir(exist_ok=True)
            picture.save(target, "JPEG", quality=92)
    except Exception as exc:  # Pillow raises several unrelated kinds for damaged or oversized files
        raise Stop(f"圖片讀不了：{source}（{exc}）") from None


def escaped(value):
    """The page template prints text as it is; it handles single quotes itself."""
    if isinstance(value, dict):
        return {k: escaped(v) for k, v in value.items()}
    if isinstance(value, list):
        return [escaped(v) for v in value]
    return html.escape(value, quote=False).replace('"', "&quot;") if isinstance(value, str) else value


def finish_page(path: Path, credit: str = "") -> None:
    text = path.read_text(encoding="utf-8")
    if text.count("</head>") != 1 or text.count("</body>") != 1:
        raise Stop(f"上游改了網頁範本：{path.name}")
    text = text.replace("</head>", PAGE_STYLE)
    if credit:
        text = text.replace("</body>", f'<p style="text-align:center;font-size:14px;padding:16px">{html.escape(credit)}</p>\n</body>')
    path.write_text(text, encoding="utf-8")


def credit_line(audio: dict, readings: set[str]) -> str:
    used = {a["source"] for a in audio.values()}
    sounds = "、".join(text for source, text in CREDITS.items() if source in used)
    return (f"語音來源：{sounds}。" if sounds else "") + (f"臺羅標音：{'、'.join(sorted(readings))}。" if readings else "")


def fits(lines: list[str], size: int, shape) -> bool:
    """Whether the lines, wrapped, stay inside the box. Text widths are estimates on the wide side."""
    width, height = shape.width / 12700 - 15, shape.height / 12700 - 7  # in points, less the inner margins
    rows = 0
    for line in lines:
        wide = sum(1 if unicodedata.east_asian_width(c) in "WF" else 0.6 for c in line if not unicodedata.combining(c))
        rows += max(1, math.ceil(wide * size * 1.05 / width))
    return rows * size * 1.35 <= height


def next_page(items: list[list[str]], most: int, size: int, shape) -> tuple[int, int]:
    """How many items this page takes and in what size: smaller text first, then fewer items."""
    for count in range(min(most, len(items)), 0, -1):
        for points in range(size, SMALLEST - 1, -1):
            if fits([line for item in items[:count] for line in item], points, shape):
                return count, points
    raise Stop(f"「{items[0][0][:20]}…」太長，縮到 {SMALLEST} 點一頁投影片還是放不下，請縮短或拆成短句")


def complete_slides(path: Path, data: dict, official: bool) -> None:
    """Upstream prints the first few items on one slide each, unwrapped; show everything, inside the box."""
    from pptx import Presentation
    from pptx.oxml.ns import qn
    from pptx.util import Pt
    deck = Presentation(str(path))
    order = deck.slides._sldIdLst
    titled = {slide.shapes[0].text_frame.text: slide for slide in deck.slides if slide.shapes and slide.shapes[0].has_text_frame}
    curriculum = data["curriculum"]
    wanted = {  # items per page at most, text size, items
        "學習目標與課綱連結": (6, 18, [[c] for c in curriculum["learning_performance"] + curriculum["learning_content"]]),
        "核心詞彙": (6, 21, [[f"{v['hanji']}｜{v['tailo_diacritic']}｜{v['zh_tw']}"] for v in data["vocabulary"]]),
        "情境會話": (4, 18, [[f"{d['role']}：{d['hanji']}", f"  {d['tailo_diacritic']}"] for d in data["dialogues"]]),
        "課堂測驗": (3, 18, [[f"{i}. {q['question']}", f"   答案：{q['options'][q['answer_index']]}"]
                         for i, q in enumerate(data["questions"], 1)]),
    }
    if not {*wanted, "官方教材參考"} <= titled.keys():
        raise Stop("上游改了簡報的版面，這個入口要先更新")
    if not official:
        entry = order[list(deck.slides).index(titled["官方教材參考"])]
        deck.part.drop_rel(entry.rId)
        order.remove(entry)
        for shape in deck.slides[0].shapes:
            if shape.has_text_frame and "官方教材" in shape.text_frame.text:
                shape.text_frame.paragraphs[0].runs[0].text = "教師審核後使用。"
    cover, *others = deck.slides
    name, run = cover.shapes[0], cover.shapes[0].text_frame.paragraphs[0].runs[0]
    run.text = " ".join(data["title"].split())
    run.font.size = Pt(next_page([[run.text]], 1, 34, name)[1])
    for slide in others:
        title = slide.shapes[0].text_frame.text
        most, size, items = wanted.get(title, (6, 18, []))
        items = items or [[p.text] for p in slide.shapes[-1].text_frame.paragraphs]
        items = [[part for line in item for part in line.splitlines() or [""]] for item in items]  # a paragraph per line
        page = 1
        while items:
            if page > 1:
                more = deck.slides.add_slide(deck.slide_layouts[6])
                for shape in slide.shapes:
                    more.shapes._spTree.append(copy.deepcopy(shape._element))
                entry = order[-1]
                order.remove(entry)
                order.insert(list(deck.slides).index(slide) + 1, entry)
                slide = more
                slide.shapes[0].text_frame.paragraphs[0].runs[0].text = f"{title}（{page}）"
            count, points = next_page(items, most, size, slide.shapes[-1])
            frame = slide.shapes[-1].text_frame
            first = copy.deepcopy(frame.paragraphs[0]._p)
            for extra in [*first.findall(qn("a:br")), *first.findall(qn("a:r"))[1:]]:  # it may hold a line break itself
                first.remove(extra)
            color = frame.paragraphs[0].font.color
            for paragraph in list(frame.paragraphs):
                paragraph._p.getparent().remove(paragraph._p)
            for line in (line for item in items[:count] for line in item):
                frame._txBody.append(copy.deepcopy(first))
                run = frame.paragraphs[-1].runs[0]
                run.text, run.font.size = line, Pt(points)
                if color.type:  # upstream styles the paragraph only, which not every program honours
                    run.font.color.rgb = color.rgb
            items, page = items[count:], page + 1
    for shape in (shape for slide in deck.slides for shape in slide.shapes if shape.has_text_frame):
        shape.text_frame.word_wrap = True
        for run in (run for paragraph in shape.text_frame.paragraphs for run in paragraph.runs):
            run.font.name = "Tahoma"  # has every tone mark; Chinese text needs a font of its own
            latin = run._r.rPr.find(qn("a:latin"))
            latin.addnext(latin.makeelement(qn("a:ea"), {"typeface": "Microsoft JhengHei"}))
    deck.save(str(path))


def build(case: dict, folder: Path, new: Path, config: Path, media: bool, kept: dict) -> None:
    from agent.content_checker import check_lesson_content
    from generators.material_generator import MaterialGenerator
    gen, tagger, seeds = MaterialGenerator(str(config)), make_tagger(read_json(config)), seed_words()
    audio, readings = {}, set()

    def finish(item: dict, stem: str, word: bool) -> dict:
        given, picture = item.pop("audio", None), item.pop("image", None)
        item.pop("tailo_numeric", None)
        if not item.get("tailo_diacritic"):
            item["tailo_diacritic"] = tag(tagger, item["hanji"])
            readings.add("意傳科技")
        item["tailo_diacritic"] = nfc(item["tailo_diacritic"])
        item.update(review_status="draft", audio_file="", image_file="")
        if media:
            entry = add_sound(gen, item, given, folder, new, stem, word, kept)
            audio[item["audio_file"]] = entry
            if picture:
                item["image_file"] = f"images/{stem}.jpg"
                add_picture(folder / picture, new / item["image_file"])
        return item

    words = [{"hanji": w} if isinstance(w, str) else dict(w) for w in case["vocabulary"]]
    for w in words:
        seed = seeds.get(w["hanji"]) or {}
        if "zh_tw" not in w:
            w["zh_tw"] = seed["zh_tw"]
            if "tailo_diacritic" not in w:
                w["tailo_diacritic"] = seed["tailo_diacritic"]
                readings.add("教育部《臺灣台語常用詞辭典》")
    given = case.get("curriculum") or {}
    data = {
        **case,
        "vocabulary": [finish(w, f"vocab_{i:02d}", True) for i, w in enumerate(words, 1)],
        "dialogues": [finish(dict(d), f"dialogue_{i:02d}", False) for i, d in enumerate(case["dialogues"], 1)],
        "curriculum": {k: given.get(k) or [] for k in ("learning_performance", "learning_content")},
        "generation_options": {"skip_media": not media},
    }
    official = case.get("official_materials") is True  # matched by keyword only, so off unless asked for
    wanted = {"outputs": ["worksheet", "slides", "interactive", "quiz"], "limit_per_output": 3}
    data["official_materials"] = gen.retriever.retrieve_official_materials(case["title"], limit=5) if official else []
    data["official_material_recommendations"] = (
        gen.retriever.recommend_official_materials(case["title"], **wanted) if official else {})
    data["official_generation_assets"] = (
        gen.retriever.recommend_official_generation_assets(case["title"], **wanted) if official else {})
    gen._attach_official_generation_assets(data)
    write_json(new / "lesson_structure.json", data)
    for step in ("docx", "exam_docx", "quiz_bank", "pptx", "html", "review_report"):
        getattr(gen, f"_generate_{step}")(escaped(data) if step == "html" else data, str(new))
    absent = [name for name in DOCUMENTS if not (new / name).is_file()]
    if absent:
        raise Stop(f"上游沒有產生 {'、'.join(absent)}")
    complete_slides(new / "teaching_slides.pptx", data, official)

    page = new / "interactive_website.html"
    text = WEB_FONT.sub("", SCORE_BUTTON.sub("", page.read_text(encoding="utf-8")))
    if text.count("evaluateSpeech(") > 1:  # the definition itself is one
        raise Stop("互動網頁還有模擬評分（分數是亂數），上游可能改了範本")
    page.write_text(text, encoding="utf-8")
    credit = credit_line(audio, readings)
    finish_page(page, credit)

    notes = check_case(case, seeds, folder)[1] + check_lesson_content(data)
    for item in data["vocabulary"] + data["dialogues"]:
        if hanji_count(item["hanji"]) != len(syllables(item["tailo_diacritic"])):
            notes.append(f"漢字與臺羅的音節數不同：{item['hanji']}｜{item['tailo_diacritic']}")
    if len(words) > 5:
        notes.append(f"考卷的詞彙書寫只出前 5 個詞，沒有出：{'、'.join(w['hanji'] for w in words[5:])}")
    shown = gen._flatten_recommended_materials(data) + data["official_slide_seeds"] + data["official_interactive_assets"]
    notes += [f"學生網頁與簡報會列出官方教材「{title}」：確認和主題有關"
              for title in dict.fromkeys(str(x.get("title") or x.get("heading") or "") for x in shown)]
    write_manifest(new, {"notes": notes, "audio": audio, "credit": credit, "games": None})


def write_manifest(out: Path, about: dict, keep: dict | None = None) -> None:
    """keep: hashes recorded earlier, so a document edited by hand still counts as edited."""
    files, _ = walk(out)
    files.pop(MANIFEST, None)
    write_json(out / MANIFEST, {
        **about, "built": datetime.date.today().isoformat(),
        "files": {rel: (keep or {}).get(rel) or sha(path) for rel, path in files.items()}})


def hold_signals() -> None:
    """From here on the folder is being swapped: finish, whatever is pressed."""
    for number in SIGNALS:
        signal.signal(number, signal.SIG_IGN)


def cmd_generate(argv) -> int:
    p = argparse.ArgumentParser(prog="generate", description="依案例 JSON 產生整套教材")
    p.add_argument("--case", required=True)
    p.add_argument("--output", required=True, help="專案裡的草稿資料夾；重跑時舊的會移到「…_舊版」")
    p.add_argument("--no-media", action="store_true", help="不做聲音與插圖")
    config_arg(p)
    a = p.parse_args(argv)
    path, out = Path(a.case).resolve(), Path(a.output).resolve()
    case = read_json(path)
    errors, _ = check_case(case, seed_words(), path.parent)
    if errors:
        return report(errors)
    if out.exists() and not (out / "lesson_structure.json").is_file() and (out.is_file() or any(out.iterdir())):
        raise Stop(f"{out} 已經有別的內容，換一個資料夾")
    load_upstream()
    out.parent.mkdir(parents=True, exist_ok=True)
    new = Path(tempfile.mkdtemp(prefix=f".{out.name}.", dir=out.parent))
    try:
        build(case, path.parent, new, Path(a.config).resolve(), not a.no_media, reusable(out))
        new.chmod(0o755)
        hold_signals()
        old = beside(out, "產出") if out.exists() else None
        if old:
            out.rename(old)
        try:
            new.rename(out)
        except OSError:
            if old:
                old.rename(out)
            raise
        if old:
            say(f"前一版移到 {old}")
    finally:
        shutil.rmtree(new, ignore_errors=True)
    return cmd_verify([str(out)])


def match_blocks(lesson: dict, sentences: list[dict]) -> list[dict]:
    """The sentence game prints the romanisation of the lesson, not a fresh tag."""
    printed = {nfc(d["hanji"]): d["tailo_diacritic"] for d in lesson["dialogues"]}
    good = []
    for sentence in sentences:
        parts = syllables(printed[nfc(sentence["hanji"])])
        if len(parts) != sum(hanji_count(b["hanji"]) for b in sentence["blocks"]):
            say(f"組句遊戲略過「{sentence['hanji']}」：漢字和臺羅對不齊")
            continue
        for block in sentence["blocks"]:
            mine = [parts.pop(0) for _ in range(hanji_count(block["hanji"]))]
            joined = "".join(s + (gap if set(gap) == {"-"} else " ") for s, gap in mine)
            block["tailo"] = nfc(joined.strip(" -"))
        good.append(sentence)
    return good


def one_of_each(words: list[dict], reading: str, tell: bool = False) -> list[dict]:
    """The games pair words by their characters or their reading alone, so neither may repeat."""
    seen, kept = set(), []
    for word in words:
        keys = {nfc(word["hanji"]), nfc(word[reading]).lower()}
        if keys & seen:
            if tell:
                say(f"遊戲略過「{word['hanji']}」（{word[reading]}）：漢字或讀音和前面的詞相同")
            continue
        seen |= keys
        kept.append(word)
    return kept


def cmd_games(argv) -> int:
    p = argparse.ArgumentParser(prog="games", description="用教材的詞彙、句子與聲音做遊戲頁")
    p.add_argument("--lesson", required=True)
    config_arg(p)
    a = p.parse_args(argv)
    out = Path(a.lesson).resolve()
    errors, _, _ = inspect(out)
    if errors:
        return report(errors)
    lesson, manifest = read_json(out / "lesson_structure.json"), read_manifest(out)
    if len(one_of_each([v for v in lesson["vocabulary"] if v.get("audio_file")], "tailo_diacritic")) < 3:
        raise Stop("遊戲需要至少 3 個有聲音、漢字和讀音都不重複的詞彙")
    load_upstream()
    import generators.game_generator as game_module
    for meta in game_module.GAME_META.values():
        meta["tailo"] = ""  # upstream's own romanised game names are misspelled
    maker = game_module.GameGenerator(a.config)
    import tailo.piauim as tagger_module
    tagger = make_tagger(read_json(a.config))
    tagger_module.Piauim = lambda *args: tagger  # upstream makes its own, with default settings
    collect_words, collect, used = maker._collect_vocab, maker._collect_dialogues, []

    def plain(value):  # the game pages print text as it is, in two different ways
        return json.loads(json.dumps(value, ensure_ascii=False), object_hook=lambda d: {
            k: v.translate(WIDE) if isinstance(v, str) else v for k, v in d.items()})
    maker._collect_vocab = lambda *args, **kwargs: plain(one_of_each(collect_words(*args, **kwargs), "tailo", tell=True))

    def collect_dialogues(*args, **kwargs):
        used.extend(plain(match_blocks(lesson, collect(*args, **kwargs))))
        return used
    maker._collect_dialogues = collect_dialogues
    new = Path(tempfile.mkdtemp(prefix=".games.", dir=out.parent))
    try:
        maker.generate(str(out), None, str(new))
        for page in new.glob("*.html"):
            finish_page(page, manifest["credit"] if page.name == "index.html" else "")
        new.chmod(0o755)
        hold_signals()
        shutil.rmtree(out / "games", ignore_errors=True)
        new.rename(out / "games")
    finally:
        shutil.rmtree(new, ignore_errors=True)
    write_manifest(out, {**manifest, "games": ["／".join(f"{b['hanji']} {b['tailo']}" for b in s["blocks"]) for s in used]}, keep={rel: mark for rel, mark in manifest["files"].items() if not rel.startswith("games/")})
    return cmd_verify([str(out)])


# ---------- the gate ----------
def walk(out: Path) -> tuple[dict[str, Path], list[str]]:
    """Every file except the two sheets and the lock files Word and Finder leave behind."""
    files, errors = {}, []
    for folder, dirs, names in os.walk(out):
        for name in dirs + names:
            path = Path(folder) / name
            rel = nfc(path.relative_to(out).as_posix())
            if path.is_symlink():
                errors.append(f"{rel} 是捷徑（symlink），要放實際的檔案")
            elif path.is_file() and rel not in (DRAFT_SHEET, DONE_SHEET) and name != ".DS_Store" and not (
                    name.startswith("~$") and name.endswith(EDITABLE) and path.stat().st_size < 1024):
                files[rel] = path
    return dict(sorted(files.items())), errors


def inspect(out: Path) -> tuple[list[str], list[str], list[str]]:
    """(errors, notes, documents edited by hand)"""
    manifest = read_manifest(out)
    files, errors = walk(out)
    files.pop(MANIFEST)
    errors += [f"少了 {rel}" for rel in manifest["files"] if rel not in files]
    errors += [f"多了 {rel}：不是產生出來的，移到別的地方" for rel in files if rel not in manifest["files"]]
    changed = [rel for rel, path in files.items() if manifest["files"].get(rel, sha(path)) != sha(path)]
    errors += [f"{rel} 被改過：改案例再重新產生，不要直接改" for rel in changed if not rel.endswith(EDITABLE)]
    if "lesson_structure.json" in changed or "lesson_structure.json" not in files:
        raise Stop("lesson_structure.json 被改過或不見了：改案例，用 generate 重新產生")
    lesson = read_json(out / "lesson_structure.json")
    for item in lesson["vocabulary"] + lesson["dialogues"]:
        rel = item.get("audio_file")
        if rel and (manifest["audio"].get(rel) or {}).get("source") not in (WORD, SENTENCE, HUMAN):
            errors.append(f"{rel} 來源不明：重新產生")
    return errors, manifest["notes"], [rel for rel in changed if rel.endswith(EDITABLE)]


def review_sheet(out: Path) -> str:
    """What the teacher signs. Built from the folder alone, so it can be rebuilt and compared."""
    lesson, manifest = read_json(out / "lesson_structure.json"), read_manifest(out)
    _, notes, edited = inspect(out)
    files, _ = walk(out)
    mark = hashlib.sha256("\n".join(f"{rel} {sha(p)}" for rel, p in files.items()).encode()).hexdigest()[:16]
    codes = [c for k in ("learning_performance", "learning_content") for c in lesson["curriculum"][k]]
    sections = [("漢字、臺羅與華語", [
        f"{label} {i}｜{x['hanji']}｜{x['tailo_diacritic']}｜{x['zh_tw']}"
        for label, key in (("詞彙", "vocabulary"), ("對話", "dialogues")) for i, x in enumerate(lesson[key], 1)])]
    sections.append(("題目、答案與題目裡的臺羅", [
        f"第 {i} 題｜{q['question']}｜{'／'.join(map(str, q['options']))}｜答案：{q['options'][q['answer_index']]}｜{q['explanation']}"
        for i, q in enumerate(lesson["questions"], 1)]))
    sections.append(("聲音：逐檔聽聲母、入聲尾、本調與連讀變調", [
        f"{rel}｜{a['source']}｜{a['text']}｜{a['tailo']}" for rel, a in manifest["audio"].items()]
        or ["這份沒有聲音，不需審聽"]))
    if manifest["games"] is not None:
        sections.append(("遊戲頁：每個遊戲玩過一次", [f"組句 {i}｜{line}" for i, line in enumerate(manifest["games"], 1)]
            + ["遊戲的漢字、臺羅、聲音與畫面上的說明文字都對"]))
    sections.append(("年級、課綱、版面、來源與授權", [
        f"年級：{lesson['grade']}｜{lesson['duration_minutes']} 分鐘",
        *(f"課綱條文和官方版本一致：{c}" for c in codes),
        *(f"手動改過，已逐頁看過：{rel}" for rel in edited),
        *(f"已處理：{n}" for n in notes),
        "Word、簡報與網頁打開看過，沒有缺字、方框或空白欄位",
        "已標示語音、辭典與官方教材來源；公開或收費用途已取得需要的授權"]))
    lines = [f"# 教師審核單：{lesson['title']}", "**審核完成前，這個資料夾的檔案不要發給學生。**",
             "由審核教師逐項確認才打勾；AI 只能照教師的回覆代填。",
             "要修改的地方直接寫在那一行後面；處理完重新產生，再審新的審核單。",
             f"內容指紋：{mark}", "審核教師（代號即可）：", "審核日期："]
    for i, (title, rows) in enumerate(sections, 1):
        lines += [f"## {i}. {title}", *(f"- [ ] {row}" for row in rows)]
    return "\n\n".join(nfc(" ".join(line.split())) for line in lines).replace("\n\n- [", "\n- [") + "\n"


def sheet_problems(out: Path, sheet: Path) -> list[str]:
    try:
        got = [nfc(" ".join(line.split())) for line in sheet.read_text(encoding="utf-8-sig").splitlines()]
    except UnicodeDecodeError:
        return [f"{sheet.name} 要存成 UTF-8"]
    got = [line for line in got if line]
    wanted = [line for line in review_sheet(out).splitlines() if line]
    if next(line for line in wanted if line.startswith("內容指紋：")) not in got:
        return ["審核之後內容改過：重跑 verify，審新的審核單"]
    problems = []
    for line in wanted:
        if line.startswith("- [ ] "):
            body = line[6:]
            found = next((g for g in got if re.fullmatch(r"[-*] \[[ xXvV✓✔]\] " + re.escape(body), g)), None)
            if not found:
                problems.append(f"這一項不見了、被改過或後面有附註：{body}")
            elif found[3] == " ":
                problems.append(f"還沒勾：{body}")
        elif line in ("審核教師（代號即可）：", "審核日期："):
            found = next((g for g in got if g.startswith(line)), None)
            value = found[len(line):].strip() if found else ""
            if line == "審核日期：":
                built, today = read_manifest(out)["built"], datetime.date.today().isoformat()
                try:
                    good = built <= datetime.date.fromisoformat(value.replace("/", "-")).isoformat() <= today
                except ValueError:
                    good = False
                if not good:
                    problems.append(f"審核日期要寫成 {today} 這種格式，而且在產生教材（{built}）之後、今天以前")
            elif not re.search(r"[^\W_]", value) or value.strip("()（）[]【】 ").lower() in NOBODY:
                problems.append("沒有填審核教師")
        else:
            found = line if line in got else None
            if not found:
                problems.append(f"審核單的這一行被改過：{line}")
        if found:
            got.remove(found)
    if not any(read_json(out / "lesson_structure.json")["curriculum"].values()):
        problems.append("沒有課綱依據：在案例補 curriculum，重新產生")
    return problems + [f"審核單多了一行，處理完再拿掉：{line}" for line in got]


def cmd_verify(argv) -> int:
    p = argparse.ArgumentParser(prog="verify", description="檢查教材資料夾，內容變了就換一張新的審核單")
    p.add_argument("folder")
    out = Path(p.parse_args(argv).folder).resolve()
    draft, done = out / DRAFT_SHEET, out / DONE_SHEET
    try:
        errors, notes, edited = inspect(out)
    except Stop:
        if done.exists():
            done.rename(beside(out, DONE_SHEET))
        raise
    current = next(line for line in review_sheet(out).splitlines() if line.startswith("內容指紋："))
    for sheet in (done, draft):
        if not sheet.exists():
            continue
        if sheet == done:
            stale = draft.exists() or bool(errors or sheet_problems(out, done))
        else:
            stale = current not in nfc(sheet.read_bytes().decode("utf-8", "replace"))
        if stale:
            sheet.rename(beside(out, sheet.name))
            say(f"{sheet.name} 和現在的內容對不上，已移到 {out.name}_舊版")
    if done.exists():
        say(f"已審核：{done}")
    else:
        if not draft.exists():
            draft.write_text(review_sheet(out), encoding="utf-8")
        say(f"教師審核單：{draft}")
    return report(errors, notes + [f"手動改過 {rel}：要逐頁再看一次" for rel in edited])


def cmd_release(argv) -> int:
    p = argparse.ArgumentParser(prog="release", description="審核單逐行符合才標成已審核")
    p.add_argument("folder")
    out = Path(p.parse_args(argv).folder).resolve()
    errors, _, _ = inspect(out)
    errors += [f"{rel} 放不出聲音" for rel in read_manifest(out)["audio"] if not audible(out / rel)]
    draft = out / DRAFT_SHEET
    if (out / DONE_SHEET).exists():
        errors.append(f"已經有 {DONE_SHEET}，先跑 verify 確認它還有效")
    elif not draft.exists():
        errors.append("沒有審核單，先跑 verify")
    else:
        errors += sheet_problems(out, draft)
    if report(errors):
        return 1
    draft.rename(out / DONE_SHEET)
    say(f"可以放行：{out / DONE_SHEET}")
    say(f"可以發給學生的：{FOR_STUDENTS}。其餘含解答或內部紀錄；簡報的測驗頁有答案，只在課堂放映")
    return 0


# ---------- drafting with a local model ----------
def cmd_draft(argv) -> int:
    p = argparse.ArgumentParser(prog="draft", description="用本機 Ollama 模型起草案例 JSON")
    p.add_argument("topic")
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--grade", default="國中七年級")
    p.add_argument("--minutes", type=int, default=45)
    config_arg(p)
    a = p.parse_args(argv)
    out = Path(a.output).resolve()
    if out.exists():
        raise Stop(f"{out} 已經存在")
    settings = read_json(a.config).get("ollama") or {}
    url = (settings.get("url") or "http://localhost:11434").rstrip("/")
    try:
        models = [m["name"] for m in json.loads(fetch(url + "/api/tags") or b"{}").get("models") or []]
        models = [m for m in models if isinstance(m, str) and m]
    except (ValueError, AttributeError, KeyError, TypeError):
        models = []
    if not models:
        raise Stop("本機沒有 Ollama 模型。改由 Agent 寫案例 JSON")
    model = str(settings.get("model") or "SARC-Taigi-LLM-12b:latest")
    if not any(m.startswith(model.split(":")[0]) for m in models):
        say(f"👀 沒有 {model.split(':')[0]}，會改用一般模型寫臺語，用字要審得更仔細")
    load_upstream()
    from agent.outline_generator import TaigiOutlineGenerator
    writer = TaigiOutlineGenerator(a.config)
    writer.ollama_url, writer.configured_model, writer._get_available_models = url, model, lambda: models  # no nulls

    def refuse(*args, **kwargs):  # upstream would return a canned lesson about something else
        raise Stop("模型沒有寫出合格的大綱。再試一次，或改由 Agent 寫案例 JSON")
    writer._generate_via_mock = refuse
    seeds = seed_words()
    try:
        outline = writer.generate_outline(a.topic, a.grade, duration_minutes=a.minutes)
        parts = {key: outline.get(key) or [] for key in ("vocabulary", "dialogues", "questions")}
        if not all(isinstance(part, list) for part in parts.values()):
            raise TypeError("a list was expected")
        words = [w if isinstance(w, str) else w.get("hanji", "") for w in parts["vocabulary"]]
        lines = [{k: d.get(k, "") for k in ("role", "hanji", "zh_tw")} for d in parts["dialogues"]]
        case = {"title": outline.get("title") or a.topic, "grade": a.grade, "duration_minutes": a.minutes,
                "curriculum": {"learning_performance": [], "learning_content": []},
                "vocabulary": [w if w in seeds else {"hanji": w, "zh_tw": ""} for w in words],
                "dialogues": lines, "questions": parts["questions"]}
    except (AttributeError, KeyError, TypeError, ValueError) as exc:  # a list where an object belongs, and the like
        raise Stop("模型回傳的格式不對：詞彙、對話、題目都要是清單，對話的每一句要是物件。再試一次，或改由 Agent 寫案例 JSON") from exc
    out.parent.mkdir(parents=True, exist_ok=True)
    write_json(out, case)
    say(f"草稿：{out}。下面列的補好，再跑 case-check")
    report(*check_case(case, seeds, out.parent))
    wrong = [f"模型沒有寫 {key}，要自己補" for key, part in parts.items() if not part]
    wrong += [f"對話第 {i} 句超過 {LONGEST} 個字，要拆成短句" for i, d in enumerate(lines, 1) if len(str(d["hanji"])) > LONGEST]
    for text in wrong:
        say(f"❌ {text}")
    return 1 if wrong else 0


# ---------- environment ----------
def cmd_doctor(argv) -> int:
    load_upstream()
    os.chdir(ROOT)  # upstream creates its default output folder in the current directory
    sys.argv = ["taigi", "doctor", *argv]
    try:
        runpy.run_module("taigi", run_name="__main__", alter_sys=True)
        code = 0
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else 1
    good = fetch(f"{AUDIO_BASE}/02425.mp3") is not None
    say(("✅" if good else "⚠️") + f" 辭典音檔主機：{AUDIO_BASE}")
    return code


# ---------- official materials ----------
def official_items(root: Path = ROOT) -> list[tuple[dict, Path]]:
    """The catalog stores Windows paths; turn them into real ones and refuse anything outside raw/."""
    base = (root / RAW_DIR).resolve()
    items = []
    for item in read_json(root / "data/official_materials/catalog.json"):
        local = (item.get("local_path") or "").replace("\\", "/")
        if not local:
            continue
        path = (root / local).resolve()
        if base not in path.parents or not str(item.get("attachment_url") or "").startswith("https://"):
            say(f"略過可疑的項目：{item.get('title')}")
            continue
        items.append((item, path))
    return items


def download_pdf(url: str, path: Path, most: float) -> str:
    """Save one PDF of at most this many MB; the answer starts with 已下載, 太大 or 失敗."""
    part = path.with_suffix(".part")
    try:
        request = urllib.request.Request(urllib.parse.quote(url, safe=":/?&=%#+,;@!$'()*~"), headers={"User-Agent": "taigi-mac"})
        with urllib.request.urlopen(request, timeout=60) as res:
            size, got = int(res.headers.get("Content-Length") or 0), 0
            if size > most * 1e6:
                return f"太大略過（{size / 1e6:.1f} MB）"
            path.parent.mkdir(parents=True, exist_ok=True)
            with part.open("wb") as f:
                while chunk := res.read(1 << 16):
                    if not got and not chunk.startswith(b"%PDF"):
                        return "失敗（不是 PDF）"
                    got += len(chunk)
                    if got > most * 1e6:
                        return f"太大略過（網站沒有寫大小，超過 {most:g} MB 就停）"
                    f.write(chunk)
        if not got or size and got != size:
            return "失敗（沒有下載完整）"
        os.replace(part, path)
        return f"已下載（{got / 1e6:.1f} MB）"
    except (OSError, ValueError, http.client.HTTPException) as exc:
        return f"失敗（{getattr(exc, 'reason', None) or exc or type(exc).__name__}）"
    finally:
        part.unlink(missing_ok=True)


def at_least_one(text: str) -> int:
    if not text.isdecimal() or int(text) < 1:
        raise argparse.ArgumentTypeError("要是 1 以上的整數")
    return int(text)


def cmd_official(argv) -> int:
    p = argparse.ArgumentParser(prog="official", description="官方教材 PDF：預設只列清單")
    p.add_argument("--download", action="store_true")
    p.add_argument("--analyze", action="store_true", help="抽文字並建立素材庫")
    p.add_argument("--limit", type=at_least_one, default=0, help="成功下載 N 份就停（失敗 N 份也停）；已有的與太大略過的不算。只列清單時是前 N 份")
    p.add_argument("--max-mb", type=float, default=50, help="單份大小上限，預設 50")
    a = p.parse_args(argv)
    items = official_items()
    allowed = {path for _, path in items}
    items = items[:a.limit] if a.limit and not a.download else items
    count = {"已下載": 0, "太大": 0, "失敗": 0}
    for item, path in items:
        if a.limit and a.limit in (count["已下載"], count["失敗"]):
            break
        state = "已有" if path.exists() else "未下載"
        if a.download and not path.exists():
            state = download_pdf(item["attachment_url"], path, a.max_mb)
            count[next(kind for kind in count if state.startswith(kind))] += 1
            time.sleep(0.5)
        print(f"{state}｜{item.get('title')}｜{path.name}｜{item['attachment_url']}")
    have, failed = sum(path.exists() for _, path in items), count["失敗"]
    say(f"共 {len(items)} 份，本機有 {have} 份；這次下載 {count['已下載']} 份，太大略過 {count['太大']} 份，失敗 {failed} 份")
    if a.analyze:
        if not have:
            raise Stop("還沒有下載任何 PDF，先加 --download")
        load_upstream()
        sys.path.insert(0, str(ROOT / "scripts"))
        import analyze_official_materials as analysis
        rows = [{**x, "local_path": (x.get("local_path") or "").replace("\\", "/") or None} for x in analysis.load_catalog()]
        extract, texts, unreadable = analysis.extract_pdf_text, {}, []
        for row in rows:  # upstream reads any path the catalog names, and stops at the first file it cannot open
            path = ROOT / (row["local_path"] or "")
            if path.resolve() not in allowed:
                row["local_path"] = None
            elif path.is_file():
                try:
                    texts[path] = extract(path)
                except Exception as exc:
                    unreadable.append(f"{row.get('title')}（{path.name}，{type(exc).__name__}）")
                    row["local_path"] = None
        if unreadable:
            say(f"👀 {len(unreadable)} 份打不開，可能損壞或有密碼，已略過：{'、'.join(unreadable)}")
        analysis.load_catalog, analysis.extract_pdf_text = lambda: rows, lambda path: texts[path]
        analysis.main()
        index = read_json(ROOT / "data/official_materials/analysis/pdf_text_index.json")
        blank = [str(x.get("title")) for x in index if not x.get("han_char_count", 1) and not x.get("romanized_token_count", 1)]
        if blank:
            say(f"👀 {len(blank)} 份整份是圖片，抽不到文字，素材庫不會有內容：{'、'.join(blank)}")
        if len(blank) == len(index):
            raise Stop("沒有一份抽得到文字，素材庫沒有重建。要先用 OCR 工具轉出文字層，或換別份 PDF")
        for name in ("build_official_snippet_index", "build_official_material_bank", "build_official_generation_packs"):
            runpy.run_path(str(ROOT / f"scripts/{name}.py"), run_name="__main__")
    return 1 if failed and not (a.limit and count["已下載"] == a.limit) else 0  # got as many as asked for


# ---------- self test: no network ----------
def rehearse(tmp: Path) -> str:
    """Make a whole lesson and its games with upstream's code; every sound and reading is supplied."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=duration=1", str(tmp / "a.wav")], check=True)
    write_json(tmp / "config.json", {"piauim": {"ithuan_url": "http://127.0.0.1:9"}, "tts": {}})
    words = [("多謝", "to-siā"), ("公園", "kong-hn̂g"), ("天氣", "thinn-khì")]
    write_json(tmp / "case.json", {
        "title": "試做", "grade": "七年級", "duration_minutes": 45, "curriculum": {"learning_content": ["Aa-Ⅳ-1 羅馬拼音"]},
        "vocabulary": [{"hanji": h, "zh_tw": h, "tailo_diacritic": t, "audio": "a.wav"} for h, t in words * 3][:7],
        "dialogues": [{"role": "甲", "hanji": "多謝。", "zh_tw": "謝。", "tailo_diacritic": "To-siā.", "audio": "a.wav"}] * 5,
        "questions": [{"question": f"問 {i}？", "options": ["一", "二"], "answer_index": 0, "explanation": "說明"} for i in range(4)]})
    config = ["--config", str(tmp / "config.json")]
    try:
        with contextlib.redirect_stdout(open(os.devnull, "w", encoding="utf-8")):
            made = cmd_generate(["--case", str(tmp / "case.json"), "--output", str(tmp / "out"), *config])
            return "" if made == 0 and cmd_games(["--lesson", str(tmp / "out"), *config]) == 0 else "檢查沒有通過"
    except Exception as exc:
        return f"{type(exc).__name__}：{exc}"


def cmd_selftest(argv) -> int:
    argparse.ArgumentParser(prog="selftest", description="離線自我測試，含試做一份教材").parse_args(argv)
    problems = contract_problems()
    line = {"role": "甲", "hanji": "多謝。", "zh_tw": "謝謝。"}
    case = {"title": "測試", "grade": "七年級", "duration_minutes": 45, "vocabulary": ["多謝"], "dialogues": [line],
            "questions": [{"question": "意思？", "options": ["謝謝", "再見"], "answer_index": 0, "explanation": "說明"}],
            "curriculum": {"learning_performance": [], "learning_content": ["Aa-Ⅳ-1 羅馬拼音"]}}
    seeds = {"多謝": {}}
    checks = [("上游介面", not problems), ("正常的案例通過", check_case(case, seeds, Path()) == ([], [])),
              ("缺欄位會擋", all(check_case({**case, key: None}, seeds, Path())[0] for key in case if key != "curriculum")),
              ("讀音比對", same_reading("Kin-á-ji̍t", "kin-á ji̍t") and not same_reading("kiânn", "hâng"))]
    with tempfile.TemporaryDirectory() as tmp:
        out, sound = Path(tmp) / "lesson", Path(tmp) / "a.wav"
        for volume, wanted in (("0.5", True), ("0", False)):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=duration=1", "-af",
                            f"volume={volume}", str(sound)], check=True)
            checks.append(("有聲音" if wanted else "靜音會擋", audible(sound) is wanted))
        out.mkdir()
        for name in DOCUMENTS:
            (out / name).write_text("x", encoding="utf-8")
        write_json(out / "lesson_structure.json", {
            **case, "vocabulary": [], "dialogues": [{**line, "tailo_diacritic": "To-siā."}]})
        write_manifest(out, {"notes": [], "audio": {}, "credit": "", "games": None})
        stderr, sys.stderr = sys.stderr, open(os.devnull, "w", encoding="utf-8")
        try:
            made, early = cmd_verify([str(out)]), cmd_release([str(out)])
            sheet = out / DRAFT_SHEET
            blank = sheet.read_text(encoding="utf-8")
            signed = (blank.replace("[ ]", "[x]").replace("（代號即可）：", "（代號即可）：T1")
                      .replace("審核日期：", "審核日期：" + datetime.date.today().isoformat()))
            sheet.write_text(signed.replace("｜謝謝。", "｜謝謝。 要改"), encoding="utf-8")
            noted = cmd_release([str(out)])
            sheet.write_text(signed, encoding="utf-8")
            extra = out / "extra.txt"
            extra.write_text("x", encoding="utf-8")
            added = cmd_release([str(out)])
            extra.unlink()
            passed = cmd_release([str(out)])
        finally:
            sys.stderr.close()
            sys.stderr = stderr
        checks += [("沒審核不能放行", (made, early) == (0, 1)), ("有附註不能放行", noted == 1),
                   ("多了檔案不能放行", added == 1), ("審完可以放行", passed == 0)]
        if not problems:
            stderr, sys.stderr = sys.stderr, open(os.devnull, "w", encoding="utf-8")
            try:
                trouble = rehearse(Path(tmp))
            finally:
                sys.stderr.close()
                sys.stderr = stderr
            checks.append(("用上游程式試做一份教材與遊戲頁", not trouble))
            problems += [trouble] if trouble else []
    for name, good in checks:
        print(("ok   " if good else "FAIL ") + name)
    for text in problems:
        print("     " + text)
    return 0 if all(good for _, good in checks) else 1


COMMANDS = {
    "doctor": cmd_doctor, "selftest": cmd_selftest, "draft": cmd_draft, "case-check": cmd_case_check,
    "generate": cmd_generate, "games": cmd_games, "verify": cmd_verify, "release": cmd_release,
    "piau": cmd_piau, "tts": cmd_tts, "official": cmd_official,
}


def main() -> int:
    argv = sys.argv[1:]
    if not argv or argv[0] not in COMMANDS:
        print("用法：taigi-teaching-agent <指令> [參數]；每個指令都可以加 --help\n"
              "  環境：doctor、selftest\n  教材：draft、case-check、generate、games\n"
              "  關卡：verify、release\n  臺羅與聲音：piau、tts\n  官方教材：official")
        return 0 if argv in ([], ["-h"], ["--help"]) else 2
    def stop_now(*_):
        raise KeyboardInterrupt
    for number in SIGNALS:
        signal.signal(number, stop_now)
    try:
        return COMMANDS[argv[0]](argv[1:])
    except Stop as exc:
        say(f"❌ {exc}")
        return 1
    except KeyboardInterrupt:
        say("已中斷；沒有換掉任何教材")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
TAIGI_MAC_PY

cat > "$work/fit_av.py" <<'FIT_AV_PY'
#!/usr/bin/env python3
"""Can faster-whisper open a sound file in this venv? If not because of PyAV, go back to a PyAV that fits.

Upstream's local speech recognition (src/stt/generator.py) hands faster-whisper a file path, and faster-whisper
opens it with PyAV. faster-whisper passes PyAV an argument that PyAV dropped in 19.0 (found 2027-01-02; mended
upstream, not released then), and after that no file can be read. No version is fixed here: as long as that is
what fails, PyAV goes back one major version at a time, in this venv only. The first install after the mended
release keeps the newest. Run with the venv's own python; needs `uv`. Exit 0: a file is read; 1: it is not.
"""
import subprocess
import sys

# One second of silence has to come back as one second of samples.
READ_CHECK = ("import io, wave\nfrom faster_whisper.audio import decode_audio\nb = io.BytesIO()\nw = wave.open(b, 'wb')\n"
              "w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(bytes(32000)); w.close(); b.seek(0)\n"
              "assert len(decode_audio(b)) == 16000, 'faster-whisper reads a sound file wrong'\n")
STEPS = 4


def python(code):
    """(exit code, stdout, stderr) of a fresh interpreter of this venv: a package that was just replaced is loaded anew."""
    done = subprocess.run([sys.executable, "-I", "-B", "-c", code], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=600)
    return done.returncode, done.stdout.strip(), done.stderr.strip()


def go_back(major):
    return subprocess.run(["uv", "pip", "install", "--python", sys.executable, f"av<{major}"]).returncode == 0


def main():
    why = ""
    for step in range(STEPS + 1):
        code, _, err = python(READ_CHECK)
        if code == 0:
            print("faster-whisper reads a sound file" + (f" (after going back {step} major version(s) of PyAV)." if step else "."))
            return 0
        why = (err.splitlines() or [f"exit {code}"])[-1]
        if step == STEPS or "unexpected keyword argument" not in err:
            break
        code, major, _ = python("import av; print(av.__version__.split('.')[0])")
        if code != 0 or not major.isdigit():
            break
        print(f"PyAV {major} does not fit this faster-whisper (no sound file can be opened); going back one major version.", flush=True)
        if not go_back(major):
            why = f"uv could not install a PyAV below {major}"
            break
    print(f"faster-whisper cannot read a sound file in this venv: {why[:300]}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
FIT_AV_PY

# Prepare everything beside the working installation: the new upstream in a
# scratch folder, its packages in a new venv. Any failure up to the switch
# below leaves the current version as it is.
cd "$TAIGI_HOME"
rm -rf .venv.new
uv venv --relocatable --python "$PYTHON_VERSION" .venv.new
mkdir "$work/upstream"
git archive "$target" | tar -x -C "$work/upstream"
if ! uv pip install --upgrade -r "$work/upstream/requirements.txt" --python "$TAIGI_HOME/.venv.new/bin/python"; then
  echo "The packages could not be installed; nothing was replaced." >&2
  exit 1
fi
# Local speech recognition is not one of the checked routes of this tool (see the guide), so a venv that cannot
# read a sound file is said loudly but does not stop the install.
if ! .venv.new/bin/python "$work/fit_av.py"; then
  echo "WARN: local speech recognition (faster-whisper) will not work in this venv; everything else is unaffected." >&2
fi
cp "$work/taigi_mac.py" "$work/upstream/taigi_mac.py"
if ! .venv.new/bin/python "$work/upstream/taigi_mac.py" selftest; then
  echo "The latest upstream does not fit this installer; nothing was replaced." >&2
  exit 1
fi
cat > "$work/wrapper" <<TAIGI_WRAPPER
#!/usr/bin/env bash
exec "$TAIGI_HOME/.venv/bin/python" "$TAIGI_HOME/taigi_mac.py" "\$@"
TAIGI_WRAPPER
chmod +x "$work/wrapper"

# The switch: local moves only, not interruptible. If git refuses, nothing has moved yet.
trap '' INT TERM
git -c advice.detachedHead=false checkout --detach "$target"
rm -rf .venv.old
[ ! -e .venv ] || mv .venv .venv.old
mv .venv.new .venv
cp "$work/taigi_mac.py" taigi_mac.py
[ -f config.json ] || cp config.example.json config.json
cp "$work/wrapper" "$BIN_DIR/taigi-teaching-agent"
rm -rf .venv.old
trap - INT TERM
echo "Source commit: $(git rev-parse --short HEAD)"

"$BIN_DIR/taigi-teaching-agent" doctor || echo "doctor found problems; see above." >&2
"$BIN_DIR/taigi-teaching-agent" piau "今仔日天氣真好" ||
  echo "Installed, but the tagging service did not answer. Try: taigi-teaching-agent piau 今仔日" >&2

echo "Taigi Teaching Agent installed."
echo "Command: $BIN_DIR/taigi-teaching-agent --help"
