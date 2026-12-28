import json, os, shutil


PAGE = "<html><head><meta charset='utf-8'></head><body><p></p><script>document.querySelector('p').textContent = JSON.stringify(%s)</script></body></html>"
GAME_META = {"match": {"title": "拖拉配對", "tailo": "Thua-lâi phòe-tùi"}}


class GameGenerator:
    def __init__(self, config_path="config.json"):
        pass

    def _collect_vocab(self, lesson, lesson_dir, out_dir):
        return [{"hanji": v["hanji"], "tailo": v["tailo_diacritic"]} for v in lesson["vocabulary"]]

    def _collect_dialogues(self, lesson, lesson_dir, out_dir):
        from tailo.piauim import Piauim  # like upstream: its own tagger, with default settings
        tagger, out = Piauim({}), []
        for d in lesson["dialogues"]:
            found = tagger.piau(d["hanji"])
            if not found:
                continue
            blocks = [dict(zip(("hanji", "tailo"), t.replace("-", "", t.partition("｜")[0].count("-")).split("｜")))
                      for t in found["hanlo"].split() if "一" <= t[0] <= "鿿"]
            out.append({"hanji": d["hanji"], "zh": d["zh_tw"], "blocks": blocks})
        return out

    def generate(self, lesson_dir, templates=None, output_dir=None):
        lesson = json.load(open(os.path.join(lesson_dir, "lesson_structure.json"), encoding="utf-8"))
        words = self._collect_vocab(lesson, lesson_dir, output_dir)
        rows = self._collect_dialogues(lesson, lesson_dir, output_dir)
        open(os.path.join(output_dir, "index.html"), "w", encoding="utf-8").write(PAGE % json.dumps([GAME_META, words], ensure_ascii=False))
        if rows:
            open(os.path.join(output_dir, "builder.html"), "w", encoding="utf-8").write(PAGE % json.dumps(rows, ensure_ascii=False))
        return output_dir
