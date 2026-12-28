"""Integration tests for taigi_mac.py against a stand-in upstream and a local web server.

Run with an interpreter that has `requests`, `python-pptx` and `Pillow`, e.g. from the repo root:
  python-tools-python -m unittest discover -s 200_Reference/scripts/taigi-teaching-agent/tests

TAIGI_UPSTREAM=<installed tool folder> runs the same tests on the real upstream code. Either way only
the local web server is reached: any other host is refused, written down, and fails the test. The
page tests need `playwright` with its Chromium and are skipped without it. The stub folder keeps the upstream interface names only
(MIT, mathruffian-dot/taigi-teaching-agent).
"""
import atexit
import datetime
import hashlib
import http.server
import importlib.util
import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import unittest
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
UPSTREAM = os.environ.get("TAIGI_UPSTREAM")
PYTHON = str(Path(UPSTREAM) / ".venv/bin/python") if UPSTREAM else sys.executable
if not UPSTREAM and not all(importlib.util.find_spec(name) for name in ("requests", "pptx", "PIL")):
    raise SystemExit("These tests need `requests`, `python-pptx` and `Pillow`; run them with python-tools-python.")
TODAY = datetime.date.today().isoformat()
INSTALLER = HERE.parent / "install_taigi_teaching_agent.sh"
DRAFT, DONE, MANIFEST = "00_未審核_教師審核單.md", "00_已審核_教師審核單.md", "產出清單.json"


def helper_path() -> Path:
    """The program under test is the copy the installer writes; HELPER points at a draft instead."""
    if os.environ.get("HELPER"):
        return Path(os.environ["HELPER"])
    body = INSTALLER.read_text(encoding="utf-8").split("<<'TAIGI_MAC_PY'\n", 1)[1].split("\nTAIGI_MAC_PY\n", 1)[0]
    target = Path(tempfile.mkdtemp(prefix="taigi_mac_")) / "taigi_mac.py"
    target.write_text(body + "\n", encoding="utf-8")
    atexit.register(shutil.rmtree, target.parent, ignore_errors=True)
    return target


HELPER = helper_path()
SOUNDS = Path(tempfile.mkdtemp(prefix="taigi_sounds_"))
atexit.register(shutil.rmtree, SOUNDS, ignore_errors=True)
for name, volume in (("loud.mp3", "0.5"), ("other.mp3", "0.4"), ("silent.mp3", "0"), ("human.wav", "0.5"),
                     ("hiss.wav", "0.0001"), ("silent.wav", "0")):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=duration=1", "-af", f"volume={volume}",
                    str(SOUNDS / name)], check=True)
sound = lambda name: (SOUNDS / name).read_bytes()
WORDS = {"多謝": [("2425", "to-siā")], "公園": [("5001", "kong-hn̂g/kong-uân")], "行": [("5005", "kiânn"), ("5006", "hâng")]}
READ = {"今仔日": "kin-á-ji̍t", "天氣": "thinn-khì", "真好": "tsin-hó", "公園": "kong-hn̂g", "多謝": "to-siā", "咱來去": "lán lâi-khì",
        "行": "kiânn"}
MODE: dict = {}


def tagged(text: str) -> dict:
    kip, blocks, i = [], [], 0
    while i < len(text):
        word = next((w for w in READ if text.startswith(w, i)), text[i])
        reading = READ.get(word, word)
        kip.append(reading)
        blocks.append(f"{'-'.join(word)}｜{reading}")
        i += len(word)
    return {"KIP": " ".join(kip), "分詞": " ".join(blocks)}


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        size = int(self.headers.get("Content-Length") or 0)
        sent = urllib.parse.parse_qs(self.rfile.read(size).decode()) if size else {}
        url = urllib.parse.urlsplit(self.path)
        path = urllib.parse.unquote(url.path)
        MODE["log"].append(path)
        body = None
        if path == "/tau" and not MODE.get("tau_down"):
            body = json.dumps(tagged(sent["taibun"][0])).encode()
        elif path == "/bangtsam":
            text = urllib.parse.unquote(url.query)
            MODE["spoken"].append(text.partition("=")[2])
            if MODE.get("hang_on") and MODE["hang_on"] in text:
                time.sleep(20)
            body = None if MODE.get("ithuan_down") else sound(MODE.get("ithuan", "loud.mp3"))
        elif path.startswith("/dict/"):
            entries = WORDS.get(path[6:-5])
            body = json.dumps({"h": [{"_": n, "T": t} for n, t in entries]}).encode() if entries else None
        elif path.startswith("/audio/"):
            body = MODE.get("audio") or (sound("other.mp3") if "5006" in path else sound("loud.mp3"))
        elif path == "/api/tags":
            body = json.dumps({"models": [{"name": n} for n in MODE.get("models", [])]}).encode()
        elif path == "/api/chat" and MODE.get("outline"):
            body = json.dumps({"message": {"content": json.dumps(MODE["outline"])}}).encode()
        self.send_response(200 if body else 500)
        self.end_headers()
        if body and self.command != "HEAD":
            self.wfile.write(body)
    do_HEAD = do_POST = do_GET

    def log_message(self, *a):
        pass


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.root, self.project = self.tmp / "tool", self.tmp / "專案"
        if UPSTREAM:
            self.root.mkdir()
            for name in ("src", "taigi", "scripts", "knowledge", "data"):
                (self.root / name).symlink_to(Path(UPSTREAM).resolve() / name)
        else:
            shutil.copytree(HERE / "stub", self.root)
        shutil.copy(HELPER, self.root / "taigi_mac.py")
        (self.root / "config.json").write_text(json.dumps({
            "tts": {"ithuan_url": self.url + "/bangtsam", "ithuan_interval_sec": 0},
            "piauim": {"ithuan_url": self.url + "/tau"},
            "ollama": {"url": self.url, "model": "SARC-Taigi-LLM-12b:latest"}}))
        (self.tmp / "site").mkdir()  # upstream waits 65 seconds before its second try
        self.outside = self.tmp / "outside.log"
        (self.tmp / "site/sitecustomize.py").write_text(
            "import socket, time\nreal = time.sleep\ntime.sleep = lambda s: real(min(s, 0.01))\nlookup = socket.getaddrinfo\n"
            "def local_only(host, *a, **k):\n    if host not in ('127.0.0.1', 'localhost'):\n"
            f"        open({str(self.outside)!r}, 'a').write(str(host) + '\\n')\n        raise OSError('tests stay on this machine')\n"
            "    return lookup(host, *a, **k)\nsocket.getaddrinfo = local_only\n")
        (self.tmp / "t").mkdir()
        self.project.mkdir()
        self.out = self.project / "out"
        MODE.clear()
        MODE.update(log=[], spoken=[])

    def tearDown(self):
        reached = self.outside.read_text() if self.outside.exists() else ""
        left = [p.name for p in (self.tmp / "t").iterdir() if p.name.startswith("taigi_tags_")]
        shutil.rmtree(self.tmp)
        self.assertEqual((reached, left), ("", []))

    def env(self):
        return {**os.environ, "TAIGI_AUDIO_BASE": self.url + "/audio", "TAIGI_DICT_BASE": self.url + "/dict",
                "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(self.tmp / "site"), "TMPDIR": str(self.tmp / "t")}

    def cli(self, *args):
        r = subprocess.run([PYTHON, str(self.root / "taigi_mac.py"), *map(str, args)], cwd=self.project, env=self.env(),
                           capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=90)
        self.assertNotIn("Traceback", r.stderr)
        return r.returncode, r.stdout + r.stderr

    def ok(self, *args):
        code, log = self.cli(*args)
        self.assertEqual(code, 0, log)
        return log

    def bad(self, *args, says=""):
        code, log = self.cli(*args)
        self.assertEqual(code, 1, log)
        self.assertIn(says, log)
        return log

    def case(self, **over):
        data = {"title": "測試", "grade": "國中七年級", "duration_minutes": 45,
                "vocabulary": ["今仔日", {"hanji": "天氣", "zh_tw": "天氣"}, {"hanji": "公園", "zh_tw": "公園"}],
                "dialogues": [{"role": "甲", "hanji": "今仔日天氣真好。", "zh_tw": "今天天氣真好。"},
                              {"role": "乙", "hanji": "咱來去公園。", "zh_tw": "我們去公園吧。"}],
                "questions": [{"question": "去哪裡？", "options": ["公園", "學校"], "answer_index": 0, "explanation": "乙說的。"}],
                "curriculum": {"learning_content": ["Aa-Ⅳ-1 羅馬拼音"]}, **over}
        (self.project / "case.json").write_text(
            json.dumps({k: v for k, v in data.items() if v is not ...}, ensure_ascii=False), encoding="utf-8")

    def generate(self, *args):
        return self.ok("generate", "--case", "case.json", "--output", "out", *args)

    def lesson(self):
        return json.loads((self.out / "lesson_structure.json").read_text(encoding="utf-8"))

    def manifest(self):
        return json.loads((self.out / MANIFEST).read_text(encoding="utf-8"))

    def sign(self, edit=lambda t: t, who="T1", day=TODAY):
        sheet = self.out / DRAFT
        text = sheet.read_text(encoding="utf-8").replace("- [ ]", "- [x]")
        text = text.replace("（代號即可）：", "（代號即可）：" + who).replace("審核日期：", "審核日期：" + day)
        sheet.write_text(edit(text), encoding="utf-8")

    def slides(self):
        """The text of every slide, read by the interpreter under test."""
        code = ("import json,sys\nfrom pptx import Presentation\nprint(json.dumps([[s.text_frame.text for s in p.shapes if s.has_text_frame]"
                " for p in Presentation(sys.argv[1]).slides]))")
        r = subprocess.run([PYTHON, "-c", code, str(self.out / "teaching_slides.pptx")], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)

    def assert_swapped_in_whole(self):
        self.assertEqual([p.name for p in self.project.iterdir() if p.name.startswith(".")], [])


class Generate(Base):
    def test_full_run(self):
        self.case()
        self.generate()
        lesson, audio = self.lesson(), self.manifest()["audio"]
        self.assertEqual([v["audio_file"] for v in lesson["vocabulary"]],
                         ["audio/vocab_01.wav", "audio/vocab_02.wav", "audio/vocab_03.mp3"])
        self.assertEqual([a["source"] for a in audio.values()], ["意傳合成", "意傳合成", "辭典原檔", "意傳合成", "意傳合成"])
        self.assertEqual(lesson["curriculum"]["learning_performance"], [])
        self.assertEqual({x["review_status"] for x in lesson["vocabulary"]}, {"draft"})
        html = (self.out / "interactive_website.html").read_text(encoding="utf-8")
        self.assertIn("audio/vocab_03.mp3", html)
        self.assertEqual((html.count("evaluateSpeech("), "googleapis" in html), (1, False))
        self.assert_swapped_in_whole()
        self.assertFalse((self.project / "output").exists())

    def test_reading_decides_the_recording(self):
        self.case(vocabulary=[{"hanji": "行", "zh_tw": "走", "tailo_diacritic": "kiânn"},
                              {"hanji": "行", "zh_tw": "行業", "tailo_diacritic": "hâng"},
                              {"hanji": "行", "zh_tw": "品行", "tailo_diacritic": "hīng"}])
        self.generate()
        words = self.lesson()["vocabulary"]
        self.assertEqual([w["tailo_diacritic"] for w in words], ["kiânn", "hâng", "hīng"])
        sounds = [(self.out / w["audio_file"]).read_bytes() for w in words]
        self.assertEqual(sounds[:2], [sound("loud.mp3"), sound("other.mp3")])
        self.assertTrue(words[2]["audio_file"].endswith(".wav"))  # the dictionary has no such reading
        self.assertIn("hīng", MODE["spoken"])

    def test_teacher_correction_reaches_text_and_voice(self):
        self.case(dialogues=[{"role": "甲", "hanji": "今仔日天氣真好。", "zh_tw": "好。", "tailo_diacritic": "Kin-á-li̍t thinn-khì tsin hó."}])
        self.generate()
        self.assertEqual(self.lesson()["dialogues"][0]["tailo_diacritic"], "Kin-á-li̍t thinn-khì tsin hó.")
        self.assertIn("Kin-á-li̍t thinn-khì tsin hó.", MODE["spoken"])

    def test_no_sound_means_no_folder(self):
        for mode, says in (({"ithuan_down": True}, "意傳沒有合成出聲音"), ({"ithuan": "silent.mp3"}, "意傳沒有合成出聲音"),
                           ({"tau_down": True}, "意傳標音沒有回應")):
            self.case()
            MODE.update(mode)
            self.bad("generate", "--case", "case.json", "--output", "out", says=says)
            self.assertFalse(self.out.exists())
            self.assert_swapped_in_whole()
            for key in mode:
                del MODE[key]

    def test_unusable_dictionary_file_falls_back_to_ithuan(self):
        for body in (b"<!doctype html>" + b"please log in " * 200, sound("silent.mp3")):
            MODE["audio"] = body
            self.case()
            self.generate()
            self.assertEqual(self.manifest()["audio"]["audio/vocab_03.wav"]["source"], "意傳合成")
            shutil.rmtree(self.out)

    def test_human_recording(self):
        shutil.copy(SOUNDS / "human.wav", self.project / "teacher.wav")
        self.case(vocabulary=[{"hanji": "天氣", "zh_tw": "天氣"}],
                  dialogues=[{"role": "甲", "hanji": "多謝你。", "zh_tw": "謝謝你。", "audio": "teacher.wav"}])
        self.generate()
        self.assertEqual(self.manifest()["audio"]["audio/dialogue_01.wav"]["source"], "真人錄音")
        self.assertIn("真人錄音｜多謝你。", (self.out / DRAFT).read_text(encoding="utf-8"))
        for name in ("hiss.wav", "silent.wav"):
            shutil.copy(SOUNDS / name, self.project / "teacher.wav")
            self.bad("generate", "--case", "case.json", "--output", "out", says="放不出聲音")

    def test_pictures_are_saved_the_way_word_needs(self):
        make = ("import sys\nfrom PIL import Image\n"
                "Image.new('CMYK', (9, 9), (0, 200, 0, 0)).save('cmyk.jpg')\nImage.new('RGB', (9, 9), 'red').save('w.webp')\n"
                "Image.new('RGBA', (9, 9), (0, 0, 0, 0)).save('clear.png')\nImage.new('RGB', (9, 9), 'red').save('plain.jpg')\n"
                "b = open('plain.jpg', 'rb').read(); open('nojfif.jpg', 'wb').write(b[:2] + b[20:])\nimport os; os.rename('w.webp', 'renamed.jpg')\n")
        subprocess.run([PYTHON, "-c", make], cwd=self.project, check=True)
        names = ["cmyk.jpg", "renamed.jpg", "clear.png", "nojfif.jpg"]
        self.case(vocabulary=[{"hanji": f"天氣{n}", "zh_tw": "天氣", "tailo_diacritic": "thinn-khì", "image": name} for n, name in enumerate(names)])
        self.generate()
        for n in range(1, 5):
            self.assertEqual((self.out / f"images/vocab_{n:02d}.jpg").read_bytes()[:11], b"\xff\xd8\xff\xe0\x00\x10JFIF\x00")
        if UPSTREAM:
            from zipfile import ZipFile
            page = ZipFile(self.out / "student_worksheet.docx")
            self.assertNotIn("圖片損毀", page.read("word/document.xml").decode())
            self.assertGreaterEqual(sum(x.startswith("word/media/") for x in page.namelist()), 3)
        make = ("from PIL import Image\nim = Image.new('I;16', (256, 9))\nim.putdata([x * 257 for y in range(9) for x in range(256)])\n"
                "im.save('cmyk.jpg', 'PNG')\nb = open('clear.png', 'rb').read(); open('renamed.jpg', 'wb').write(b)\n")
        subprocess.run([PYTHON, "-c", make], cwd=self.project, check=True)
        self.generate()
        code = "import sys; from PIL import Image, ImageStat; print(ImageStat.Stat(Image.open(sys.argv[1]).convert('L')).mean[0])"
        r = subprocess.run([PYTHON, "-c", code, str(self.out / "images/vocab_01.jpg")], capture_output=True, text=True, check=True)
        self.assertTrue(110 < float(r.stdout) < 145, r.stdout)  # an even ramp from black to white
        huge = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + (60000).to_bytes(4, "big") * 2 + b"\x08\x02\x00\x00\x00"
        import zlib
        huge += zlib.crc32(huge[12:]).to_bytes(4, "big") + bytes(4) + b"IDAT" + zlib.crc32(b"IDAT").to_bytes(4, "big")
        good = (self.project / "clear.png").read_bytes()
        for damaged in (b"not a picture", good[:45], good[:40] + b"\xff" * 12 + good[52:], huge):
            (self.project / "cmyk.jpg").write_bytes(damaged)
            self.bad("generate", "--case", "case.json", "--output", "out", says="圖片讀不了")

    def test_slides_show_everything(self):
        self.case(vocabulary=[{"hanji": f"天氣{n}", "zh_tw": "天氣", "tailo_diacritic": "thinn-khì"} for n in range(14)],
                  dialogues=[{"role": "甲", "hanji": f"天氣真好{n}。", "zh_tw": "好。", "tailo_diacritic": "Thinn-khì tsin-hó."} for n in range(9)],
                  questions=[{"question": f"問題{n}？", "options": ["一", "二"], "answer_index": 0, "explanation": "說明"} for n in range(4)],
                  curriculum={"learning_performance": [f"表現{n}" for n in range(5)], "learning_content": [f"內容{n}" for n in range(4)]})
        self.generate("--no-media")
        pages = self.slides()
        text = "\n".join(t for page in pages for t in page)
        for wanted in [f"天氣{n}｜" for n in range(14)] + [f"：天氣真好{n}。" for n in range(9)] + [f"{n + 1}. 問題{n}？" for n in range(4)] + [
                f"表現{n}" for n in range(5)] + [f"內容{n}" for n in range(4)]:
            self.assertEqual(text.count(wanted), 1, wanted)
        self.assertEqual([p[0] for p in pages[1:]], [
            "學習目標與課綱連結", "學習目標與課綱連結（2）", "核心詞彙", "核心詞彙（2）", "核心詞彙（3）",
            "情境會話", "情境會話（2）", "情境會話（3）", "課堂測驗", "課堂測驗（2）"])
        self.assertIn("只出前 5 個詞，沒有出：天氣5、", (self.out / DRAFT).read_text(encoding="utf-8"))

    def test_official_materials_only_when_asked(self):
        self.case(title="菜市場買菜")
        self.generate("--no-media")
        html = (self.out / "interactive_website.html").read_text(encoding="utf-8")
        text = "\n".join(t for page in self.slides() for t in page)
        self.assertNotIn("官方", text)
        self.assertNotIn("官方素材建議", html)
        self.assertNotIn("不相干的教材", html)
        self.case(title="菜市場買菜", official_materials=True)
        log = self.generate("--no-media")
        self.assertIn("學生網頁與簡報會列出官方教材「", log)
        self.assertIn("- [ ] 已處理：學生網頁與簡報會列出官方教材「", (self.out / DRAFT).read_text(encoding="utf-8"))
        self.assertIn("官方教材參考", [p[0] for p in self.slides()])

    def test_broken_list_can_be_rebuilt(self):
        self.case()
        for text in ("{", "[]", "{}", '{"files": []}'):
            self.generate("--no-media")
            (self.out / MANIFEST).write_text(text)
            self.bad("verify", "out", says="❌")
            self.bad("release", "out", says="❌")
        self.generate("--no-media")

    def test_rerun_starts_clean_and_keeps_good_sound(self):
        self.case()
        self.generate()
        self.ok("games", "--lesson", "out")
        MODE["spoken"].clear()
        self.case(vocabulary=[{"hanji": "天氣", "zh_tw": "天氣"}, {"hanji": "公園", "zh_tw": "公園"}])
        self.generate()
        self.assertEqual(MODE["spoken"], [])
        self.assertFalse((self.out / "games").exists())
        self.assertEqual(sorted(p.name for p in (self.out / "audio").iterdir()),
                         ["dialogue_01.wav", "dialogue_02.wav", "vocab_01.wav", "vocab_02.mp3"])
        old = list((self.project / "out_舊版").iterdir())
        self.assertEqual([(p / "games/index.html").is_file() for p in old if p.is_dir()], [True])
        self.generate("--no-media")
        self.assertFalse((self.out / "audio").exists())

    def test_interrupt_leaves_the_released_folder_alone(self):
        self.interrupt(signal.SIGINT)

    def test_termination_does_too(self):
        self.interrupt(signal.SIGTERM)
        shutil.rmtree(self.out)
        self.interrupt(signal.SIGHUP)

    def interrupt(self, number):
        self.case()
        self.generate()
        self.sign()
        self.ok("release", "out")
        before = {p: p.read_bytes() for p in self.out.rglob("*") if p.is_file()}
        self.case(dialogues=[{"role": "甲", "hanji": "多謝公園。", "zh_tw": "謝。"}])
        MODE.update(hang_on="to-si", spoken=[])
        p = subprocess.Popen([PYTHON, str(self.root / "taigi_mac.py"), "generate", "--case", "case.json", "--output", "out"],
                             cwd=self.project, env=self.env(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))  # background shells ignore it
        while not any("to-si" in s for s in MODE["spoken"]):
            time.sleep(0.05)
            self.assertIsNone(p.poll())
        p.send_signal(number)
        log = p.communicate(timeout=30)[0]
        self.assertEqual(p.returncode, 130, log)
        self.assertEqual({p: p.read_bytes() for p in self.out.rglob("*") if p.is_file()}, before)
        self.assert_swapped_in_whole()
        self.ok("verify", "out")
        self.assertTrue((self.out / DONE).exists())

    def test_will_not_replace_other_folders(self):
        self.case()
        self.out.mkdir()
        (self.out / "mine.txt").write_text("x")
        self.bad("generate", "--case", "case.json", "--output", "out", says="已經有別的內容")
        self.bad("generate", "--case", "case.json", "--output", "case.json", says="已經有別的內容")
        self.assertEqual(self.cli("generate", "--case", "case.json")[0], 2)

    @unittest.skipIf(UPSTREAM, "changes the template")
    def test_a_second_score_button_stops(self):
        os.environ["STUB_SECOND_SCORE"] = "<a onclick='evaluateSpeech(event)'>score</a>"
        self.addCleanup(os.environ.pop, "STUB_SECOND_SCORE")
        self.case()
        self.bad("generate", "--case", "case.json", "--output", "out", says="模擬評分")


class CaseCheck(Base):
    def test_ordinary_cases_pass(self):
        q = {"question": "一斤120箍，兩斤偌濟？", "options": [120, 240], "answer_index": 1, "explanation": "加倍。"}
        for over in ({}, {"curriculum": ...}, {"curriculum": {}}, {"grade": "國小三年級"}, {"questions": [q]},
                     {"dialogues": [{"role": 1, "hanji": "多謝。", "zh_tw": "謝謝。"}]}, {"vocabulary": [{"hanji": "今仔日"}]}):
            self.case(**over)
            self.ok("case-check", "case.json")
            self.generate("--no-media")
        self.case()
        path = self.project / "case.json"
        path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())
        self.generate("--no-media")

    def test_broken_cases_are_named(self):
        q = {"question": "問？", "options": ["甲", "乙"], "answer_index": 0, "explanation": "說明"}
        d = {"role": "甲", "hanji": "多謝。", "zh_tw": "謝謝。"}
        bad = [{"duration_minutes": ...}, {"duration_minutes": True}, {"grade": 7}, {"title": " "}, {"vocabulary": "食飯"},
               {"vocabulary": [123]}, {"vocabulary": [None]}, {"vocabulary": ["天氣"]}, {"vocabulary": [{"hanji": "天氣"}]},
               {"vocabulary": [{"hanji": "菜市仔/市場", "zh_tw": "市場"}]}, {"vocabulary": [{"hanji": "天氣", "zh_tw": "x", "audio": "no.wav"}]},
               {"dialogues": ["多謝。"]}, {"dialogues": []}, {"dialogues": [{**d, "tailo_diacritic": 5}]},
               {"dialogues": [{**d, "tailo_diacritic": "a/b"}]}, {"questions": ["問題"]}, {"questions": [{**q, "options": "公園學校"}]},
               {"questions": [{**q, "answer_index": True}]}, {"questions": [{**q, "answer_index": 2}]},
               {"questions": [{**q, "options": ["甲", ""]}]}, {"questions": [{**q, "options": ["甲", " 甲"]}]},
               {"questions": [{**q, "options": [{"t": 1}, "乙"]}]}, {"questions": [{**q, "explanation": ...}]},
               {"curriculum": "Aa"}, {"official_materials": "yes"}, {"curriculum": {"learning_content": "Aa"}}, {"curriculum": {"learning_content": [""]}},
               {"curriculum": {"learning_content": ["Aa"], "core_competencies": ["閩-J-A1"]}}, {"title": "a<b"}, {"title": '說"好"'},
               {"curriculum": {"learning_content": ["pending"]}}]
        for over in bad:
            for key, value in over.items():
                if isinstance(value, list):
                    over[key] = [{k: v for k, v in x.items() if v is not ...} if isinstance(x, dict) else x for x in value]
            self.case(**over)
            with self.subTest(over=str(over)):
                self.bad("case-check", "case.json", says="❌")
        for text in ('{"title": "x",}', "[]", ""):
            (self.project / "case.json").write_text(text)
            self.bad("case-check", "case.json", says="❌")
        self.bad("case-check", "nofile.json", says="找不到")

    def test_hints(self):
        self.case(dialogues=[{"role": "甲", "hanji": "你跟我去公園。", "zh_tw": "你和我去公園。"}], curriculum=...,
                  questions=[{"question": "「豬肉」的臺羅？", "options": ["ti-bah", "kong"], "answer_index": 0, "explanation": "說明"}])
        log = self.ok("case-check", "case.json")
        for text in ("「跟」建議改用", "沒有課綱依據", "第 1 題有羅馬字"):
            self.assertIn(text, log)
        self.case(questions=[{"question": "3×4÷2＝？", "options": ["6", "7"], "answer_index": 0, "explanation": "先乘後除"}])
        self.assertIn("0 項要真人確認", self.ok("case-check", "case.json"))


class Gate(Base):
    def setUp(self):
        super().setUp()
        self.case()
        self.generate()

    def test_release(self):
        self.bad("release", "out", says="還沒勾")
        self.sign()
        self.ok("release", "out")
        self.ok("verify", "out")
        self.assertEqual([(self.out / n).exists() for n in (DRAFT, DONE)], [False, True])

    def test_the_sheet_is_compared_line_by_line(self):
        blank = (self.out / DRAFT).read_text(encoding="utf-8")
        drop = lambda t: "\n".join(x for x in t.split("\n") if "詞彙 1｜" not in x)
        for edit, says in ((lambda t: drop(t) + "\n- [x] ok", "詞彙 1｜"), (lambda t: t.replace("｜天氣\n", "｜天氣 ←錯\n"), "附註"),
                           (lambda t: t.replace("答案：公園", "答案：學校"), "第 1 題"), (lambda t: t.replace("[x]", "[ ]", 1), "還沒勾"),
                           (lambda t: t + "\n第 2 句再改\n", "多了一行"), (lambda t: re.sub("內容指紋：.", "內容指紋：0z", t), "內容改過")):
            (self.out / DRAFT).write_text(blank, encoding="utf-8")
            self.sign(edit)
            self.bad("release", "out", says=says)
        for who, day in [(w, TODAY) for w in ("（未填）", "____", "", "未審核", "待補", "無", "N/A", "none")] + [
                ("T1", d) for d in ("____", "", "昨天", "2099-01-01", "1999-01-01", "2026-02-30")]:
            (self.out / DRAFT).write_text(blank, encoding="utf-8")
            self.sign(who=who, day=day)
            self.bad("release", "out", says="審核日期" if who == "T1" else "沒有填審核教師")
        for who in ("Tina", "Anna", "陳Diana", "吳無忌", "NA01"):
            (self.out / DRAFT).write_text(blank, encoding="utf-8")
            self.sign(who=who)
            self.ok("release", "out")
            (self.out / DONE).unlink()
        (self.out / DRAFT).write_text(blank, encoding="utf-8")
        self.sign()
        text = (self.out / DRAFT).read_text(encoding="utf-8")
        (self.out / DRAFT).write_bytes(text.encode("utf-16"))
        self.bad("release", "out", says="UTF-8")
        (self.out / DRAFT).write_bytes(text.replace("[x]", "[v]").replace("\n", "\r\n").encode("utf-8-sig"))
        self.ok("release", "out")

    def test_only_listed_files_may_leave(self):
        self.sign()
        outside = self.tmp / "outside"
        outside.mkdir()
        for make, says in ((lambda p: p.write_text("x"), "多了"), (lambda p: p.symlink_to(outside), "捷徑")):
            for name in ("學生講義_教師審核單附件.html", ".x.html", "audio/old.mp3"):
                path = self.out / name
                make(path)
                self.bad("release", "out", says=says)
                path.unlink()
        for name in ("student_worksheet.docx", "audio/dialogue_01.wav", "interactive_website.html"):
            path = self.out / name
            body = path.read_bytes()
            path.unlink()
            self.bad("release", "out", says=f"少了 {name}")
            path.write_bytes(body)
        for name in ("lesson_structure.json", "audio/dialogue_01.wav"):
            path = self.out / name
            body = path.read_bytes()
            path.write_bytes(body + b" ")
            self.bad("release", "out", says=f"{name} 被改過")
            path.write_bytes(body)
        for name, size in (("~$講義.html", 10), ("~$講義.docx", 5000)):
            (self.out / name).write_bytes(b"x" * size)
            self.bad("release", "out", says=f"多了 {name}")
            (self.out / name).unlink()
        (self.out / "~$udent_worksheet.docx").write_bytes(b"lock")
        (self.out / ".DS_Store").write_bytes(b"x")
        self.ok("release", "out")

    def test_sound_of_unknown_origin(self):
        for change in (lambda a: a.pop("audio/dialogue_01.wav"), lambda a: a["audio/dialogue_01.wav"].update(source=None)):
            data = self.manifest()
            change(data["audio"])
            (self.out / MANIFEST).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            self.bad("verify", "out", says="audio/dialogue_01.wav 來源不明")
            shutil.rmtree(self.out)
            self.generate()

    def test_layout_edits_go_on_the_sheet(self):
        self.sign()
        path = self.out / "student_worksheet.docx"
        path.write_bytes(path.read_bytes() + b" ")
        self.bad("release", "out", says="內容改過")
        self.assertIn("手動改過 student_worksheet.docx", self.ok("verify", "out"))
        self.assertIn("- [ ] 手動改過，已逐頁看過：student_worksheet.docx", (self.out / DRAFT).read_text(encoding="utf-8"))
        self.ok("games", "--lesson", "out")  # adding games must not forget the edit
        self.assertIn("- [ ] 手動改過，已逐頁看過：student_worksheet.docx", (self.out / DRAFT).read_text(encoding="utf-8"))
        self.sign()
        self.assertIn("可以發給學生的", self.ok("release", "out"))

    def test_release_listens_again(self):
        data = self.manifest()
        (self.out / "audio/dialogue_01.wav").write_bytes(sound("silent.wav"))
        data["files"]["audio/dialogue_01.wav"] = hashlib.sha256(sound("silent.wav")).hexdigest()
        (self.out / MANIFEST).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.ok("verify", "out")
        self.sign()
        self.bad("release", "out", says="audio/dialogue_01.wav 放不出聲音")

    def test_a_done_sheet_has_to_earn_its_name(self):
        shutil.copy(self.out / DRAFT, self.tmp / "blank.md")
        for keep_draft in (False, True):
            if not keep_draft:
                (self.out / DRAFT).unlink()
            shutil.copy(self.tmp / "blank.md", self.out / DONE)
            self.ok("verify", "out")
            self.assertEqual([(self.out / n).exists() for n in (DRAFT, DONE)], [True, False])
        self.sign()
        self.ok("release", "out")
        path = self.out / "quiz_bank.json"
        path.write_bytes(path.read_bytes() + b" ")
        self.bad("verify", "out", says="quiz_bank.json 被改過")
        self.assertFalse((self.out / DONE).exists())
        self.generate()
        self.sign()
        self.ok("release", "out")
        (self.out / MANIFEST).write_text("{}")
        self.bad("verify", "out", says="壞了")
        self.assertFalse((self.out / DONE).exists())

    def test_names_in_either_unicode_form(self):
        self.sign()
        os.rename(self.out / MANIFEST, self.out / "x")
        os.rename(self.out / "x", self.out / unicodedata.normalize("NFD", MANIFEST))
        self.ok("release", "out")

    def test_no_curriculum_no_release(self):
        self.case(curriculum={})
        self.generate("--no-media")
        self.sign()
        self.bad("release", "out", says="沒有課綱依據")
        (self.out / DRAFT).rename(self.out / DONE)
        self.assertNotIn("已審核：", self.ok("verify", "out"))
        self.assertFalse((self.out / DONE).exists())

    def test_not_a_lesson_folder(self):
        self.bad("verify", "nothing", says="不是教材資料夾")
        (self.out / MANIFEST).unlink()
        self.bad("release", "out", says="重新產生")


@unittest.skipUnless(importlib.util.find_spec("playwright"), "needs playwright")
class Pages(Base):
    MARKS = ["a\u030d", "e\u030d", "i\u030d", "o\u030d", "u\u030d", "m\u030d", "n\u030dg", "A\u030d", "á", "à", "â", "ǎ", "ā",
             "a\u030b", "ḿ", "m\u0304", "n\u0304g", "o\u0358", "aⁿ"]

    def test_pages_in_a_browser(self):
        from playwright.sync_api import sync_playwright
        quoted = '伊講"今仔日天氣真好"，毋是\'天氣\'。'
        self.case(vocabulary=[{"hanji": "天氣", "zh_tw": "天氣", "tailo_diacritic": " ".join(self.MARKS)}, "公園", "今仔日"],
                  dialogues=[{"role": "甲", "hanji": quoted, "zh_tw": "<b>", "tailo_diacritic": "I kóng kin-á-ji\u030dt thinn-khì tsin-hó, m\u0304-sī thinn-khì."}],
                  questions=[{"question": "a<b 對嗎？", "options": ["a<b", 'a>b & "c"'], "answer_index": 0, "explanation": "說明"}])
        self.generate()
        self.ok("games", "--lesson", "out")
        pages = [self.out / "interactive_website.html", *sorted((self.out / "games").glob("*.html"))]
        self.assertGreater(len(pages), 2)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for path in pages:
                page, errors = browser.new_page(), []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.goto(path.as_uri())
                with self.subTest(page=path.name):
                    fonts = page.evaluate("[...new Set([...document.body.querySelectorAll('*')].map(e => getComputedStyle(e).fontFamily.split(',')[0]))]")
                    self.assertEqual(fonts, ['Tahoma'])
                    dead = page.evaluate("[...document.querySelectorAll('[onclick]')].filter(e => !e.onclick).map(e => e.outerHTML)")
                    self.assertEqual((dead, errors), ([], []))
                    self.check_marks(page)
                if path.name == "interactive_website.html":
                    text = page.evaluate("document.body.textContent")
                    for wanted in ("a<b 對嗎？", 'a>b & "c"', quoted, "<b>", "語音來源：教育部《臺灣台語常用詞辭典》錄音（CC BY-ND 3.0 臺灣）、意傳科技語音合成。"):
                        self.assertIn(wanted, text)
                if path.name == "builder.html":
                    self.assertIn("＜b＞", path.read_text(encoding="utf-8"))
                if path.name == "index.html":
                    self.assertIn("意傳科技語音合成", page.evaluate("document.body.textContent"))
            browser.close()

    def check_marks(self, page):
        """Each mark shows clearly in every style the pages use: drawn, not boxed, not merged into the letter."""
        from PIL import Image, ImageChops
        for style in ("", "font-weight:700", "font-weight:800", "font-style:italic", "font-weight:700;font-style:italic"):
            texts = [t for m in self.MARKS for t in (m, unicodedata.normalize("NFD", m)[0] + (m[2:] if m[1:2] in "\u030d\u0304" else ""))]
            page.evaluate("""([texts, style]) => { document.getElementById('probe')?.remove(); const box = document.createElement('div');
                box.id = 'probe'; box.style.cssText = 'position:absolute;left:0;top:0;z-index:99999;background:#fff';
                for (const t of texts) { const e = document.createElement('div'); e.textContent = t;
                  e.style.cssText = 'width:100px;height:70px;color:#000;font-size:36px;line-height:70px;' + style; box.append(e); }
                document.body.append(box); }""", [texts, style])
            shot = Image.open(io.BytesIO(page.locator("#probe").screenshot())).convert("L")
            cell = lambda n: shot.crop((0, 70 * n, 100, 70 * n + 70)).point(lambda v: 255 if v < 128 else 0)
            for n, mark in enumerate(self.MARKS):
                changed = sum(v > 0 for v in ImageChops.difference(cell(2 * n), cell(2 * n + 1)).getdata())
                self.assertGreater(changed, 12, f"{mark} {style}")
            families = page.evaluate("getComputedStyle(document.querySelector('#probe div')).fontFamily")
            self.assertTrue(families.startswith("Tahoma, Arial"), families)


class Games(Base):
    def test_games_print_the_lesson_and_join_the_sheet(self):
        self.case(dialogues=[{"role": "甲", "hanji": "今仔日天氣真好。", "zh_tw": "好。", "tailo_diacritic": "Kin-á-li̍t thinn-khì tsin hó."},
                             {"role": "乙", "hanji": "今仔日咱來去公園。", "zh_tw": "去。", "tailo_diacritic": "Kin-á-ji̍t kong-hn̂g."}])
        self.generate()
        log = self.ok("games", "--lesson", "out")
        self.assertIn("略過「今仔日咱來去公園。」", log)
        builder = (self.out / "games/builder.html").read_text(encoding="utf-8")
        page = unicodedata.normalize("NFC", builder)
        self.assertIn("Kin-á-li̍t", page)
        self.assertNotIn("kin-á-ji̍t\"}, {\"hanji\": \"天氣", page)
        sheet = (self.out / DRAFT).read_text(encoding="utf-8")
        self.assertIn("組句 1｜今仔日 Kin-á-li̍t／天氣 thinn-khì／真好 tsin hó", sheet)
        self.sign()
        path = self.out / "games/index.html"
        path.write_text("changed", encoding="utf-8")
        self.bad("release", "out", says="games/index.html 被改過")
        self.bad("games", "--lesson", "out")

    def test_words_that_look_or_sound_alike(self):
        words = [{"hanji": "行", "zh_tw": "走", "tailo_diacritic": "kiânn"}, {"hanji": "行", "zh_tw": "行業", "tailo_diacritic": "hâng"},
                 {"hanji": "天氣", "zh_tw": "天氣"}, "公園"]
        self.case(vocabulary=words[:3])
        self.generate()
        self.bad("games", "--lesson", "out", says="至少 3 個")
        self.case(vocabulary=words)
        self.generate()
        self.assertIn("遊戲略過「行」（hâng）", self.ok("games", "--lesson", "out"))
        pages = "".join(p.read_text(encoding="utf-8") for p in (self.out / "games").glob("*.html"))
        self.assertNotIn("hâng", pages)
        self.assertNotIn("phòe", pages)

    def test_needs_sound(self):
        self.case()
        self.generate("--no-media")
        self.bad("games", "--lesson", "out", says="至少 3 個")
        self.assertFalse((self.out / "games").exists())


class Voice(Base):
    def test_word(self):
        self.assertIn("辭典原檔｜kong-hn̂g", self.ok("tts", "公園", "-o", "a.wav", "--word"))
        self.ok("tts", "行", "-o", "b.mp3", "--word", "--tailo", "hâng")
        self.bad("tts", "行", "-o", "c.wav", "--word", "--tailo", "hīng", says="讀音和指定的不同")
        self.bad("tts", "天氣", "-o", "c.wav", "--word", says="辭典沒有")
        self.bad("tts", "公園", "-o", "c.wav", "--word", "--tailo", "kong--hn̂g", says="讀音和指定的不同")
        self.assertFalse((self.project / "c.wav").exists())

    def test_sentence(self):
        self.assertIn("意傳合成", self.ok("tts", "今仔日天氣真好", "-o", "a.wav"))
        MODE["ithuan_down"] = True
        self.bad("tts", "今仔日天氣真好", "-o", "b.wav", says="意傳沒有合成出聲音")
        self.assertFalse((self.project / "b.wav").exists())

    def test_tagging_never_guesses(self):
        self.assertIn("kin-á-ji̍t", self.ok("piau", "今仔日"))
        MODE["tau_down"] = True
        self.bad("piau", "天氣", says="意傳標音沒有回應")


class Other(Base):
    def test_draft(self):
        self.bad("draft", "天氣", "-o", "d.json", says="本機沒有 Ollama 模型")
        MODE["models"] = ["SARC-Taigi-LLM-12b:latest"]
        self.bad("draft", "天氣", "-o", "d.json", says="沒有寫出合格的大綱")
        q = {"id": "q1", "question": "問？", "options": ["一", "二", "三", "四"], "answer_index": 0, "explanation": "說明"}
        MODE["outline"] = {"title": "天氣", "grade": "國中七年級", "vocabulary": ["天氣", "公園", "今仔日"], "questions": [q],
                           "dialogues": [{"role": "甲", "hanji": "天氣真好。", "tailo_numeric": "thinn1-khi3 tsin1 ho2", "zh_tw": "天氣真好。"}]}
        self.assertIn("詞彙第 1 個缺 zh_tw", self.ok("draft", "天氣", "-o", "d.json"))
        case = json.loads((self.project / "d.json").read_text(encoding="utf-8"))
        self.assertEqual(case["vocabulary"][1:], ["公園", "今仔日"])
        self.assertNotIn("tailo_numeric", case["dialogues"][0])
        self.bad("draft", "天氣", "-o", "d.json", says="已經存在")

    def test_doctor_and_usage(self):
        if not UPSTREAM:
            self.assertIn(f"doctor cwd {self.root}", self.ok("doctor"))
            self.assertIn("✅ 辭典音檔主機", self.ok("doctor"))
            self.assertIn("certificate check: True", self.ok("doctor"))
        self.ok("--help")
        self.assertEqual(self.cli("nope")[0], 2)

    def test_selftest(self):
        log = self.ok("selftest")
        self.assertNotIn("FAIL", log)
        self.assertIn("ok   用上游程式試做一份教材與遊戲頁", log)

    @unittest.skipIf(UPSTREAM, "changes the source")
    def test_selftest_notices_a_changed_layout(self):
        path = self.root / "src/generators/material_generator.py"
        path.write_text(path.read_text(encoding="utf-8").replace("核心詞彙", "重點詞彙"), encoding="utf-8")
        code, log = self.cli("selftest")
        self.assertEqual(code, 1, log)
        self.assertIn("上游改了簡報的版面", log)

    @unittest.skipIf(UPSTREAM, "changes the source")
    def test_a_renamed_upstream_function_stops(self):
        path = self.root / "src/tts/generator.py"
        path.write_text(path.read_text().replace("_synthesize_ithuan", "_speak"))
        self.bad("tts", "多謝", "-o", "a.wav", says="找不到 TaigiTTS._synthesize_ithuan")
        self.assertEqual(self.cli("selftest")[0], 1)

    @unittest.skipIf(UPSTREAM, "changes the catalog")
    def test_official(self):
        catalog = [{"title": "好", "local_path": "data\\official_materials\\raw\\a\\好.pdf", "attachment_url": "https://127.0.0.1:9/a.pdf"},
                   {"title": "越界", "local_path": "..\\..\\x.pdf", "attachment_url": "https://example.invalid/x.pdf"},
                   {"title": "頁面", "local_path": None, "attachment_url": "https://example.invalid/p"}]
        (self.root / "data/official_materials/catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
        log = self.ok("official")
        self.assertIn("共 1 份", log)
        self.assertIn("略過可疑的項目：越界", log)
        self.bad("official", "--analyze", says="先加 --download")
        self.bad("official", "--download", says="失敗 1 份")
        target = self.root / "data/official_materials/raw/a/好.pdf"
        target.parent.mkdir(parents=True)
        target.write_bytes(b"%PDF-1.4")
        log = self.ok("official", "--analyze")
        self.assertIn("analyzed 1", log)
        self.assertIn("build_official_generation_packs ran", log)


if __name__ == "__main__":
    unittest.main()
