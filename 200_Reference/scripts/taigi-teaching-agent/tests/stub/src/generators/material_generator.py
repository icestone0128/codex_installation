import os
from rag.retriever import TaigiRetriever
from tts.generator import TaigiTTS


class MaterialGenerator:
    def __init__(self, config_path="config.json"):
        self.retriever, self.tts = TaigiRetriever(), TaigiTTS(config_path)

    def _attach_official_generation_assets(self, data):
        data.update(official_generated_questions=[], official_slide_seeds=[], official_interactive_assets=[])

    def _flatten_recommended_materials(self, data, limit=6):
        groups = data.get("official_material_recommendations") or {}
        found = [x for g in groups.values() for x in g] or data.get("official_materials", [])
        return list({x["title"]: x for x in found}.values())[:limit]

    def _put(self, output_dir, *names):
        for n in names:
            open(os.path.join(output_dir, n), "w", encoding="utf-8").write("x")

    def _generate_docx(self, data, output_dir):
        data["curriculum"]["learning_performance"], data["curriculum"]["learning_content"]  # KeyError like upstream
        self._put(output_dir, "student_worksheet.docx", "teacher_guide.docx")

    def _generate_exam_docx(self, data, output_dir):
        self._put(output_dir, "exam_paper.docx", "exam_answer_key.docx")

    def _generate_quiz_bank(self, data, output_dir):
        self._put(output_dir, "quiz_bank.json", "quiz_teacher_key.md")

    def _generate_pptx(self, data, output_dir):
        from pptx import Presentation  # like upstream: fixed slides that show the first few items only
        from pptx.util import Inches
        deck = Presentation()
        deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
        pages = [(data["title"], ["依據官方教材索引輔助生成，教師審核後使用。"]), ("學習目標與課綱連結", data["curriculum"]["learning_content"][:3] or ["一般目標"]),
                 ("核心詞彙", [v["hanji"] for v in data["vocabulary"][:6]]), ("情境會話", [d["hanji"] for d in data["dialogues"][:4]]),
                 ("課堂測驗", [q["question"] for q in data["questions"][:3]]),
                 ("官方教材參考", [m["title"] for m in self._flatten_recommended_materials(data)] or ["尚未命中，請教師補充來源。"])]
        for title, lines in pages:
            slide = deck.slides.add_slide(deck.slide_layouts[6])
            slide.shapes.add_textbox(Inches(0.65), Inches(0.35), Inches(11.8), Inches(0.8)).text_frame.paragraphs[0].add_run().text = title
            frame = slide.shapes.add_textbox(Inches(0.9), Inches(1.55), Inches(11.5), Inches(5.2)).text_frame
            for n, line in enumerate(lines):  # a line break inside a line stays inside its paragraph
                (frame.add_paragraph() if n else frame.paragraphs[0]).text = line
        deck.save(os.path.join(output_dir, "teaching_slides.pptx"))

    def _generate_html(self, data, output_dir):
        js = lambda t: t.replace("\\", "\\\\").replace("'", "\\'")  # like upstream: nothing else is escaped
        rows = "".join(f"""<div class="tailo-display">{x['tailo_diacritic']}</div><button onclick="play('{js(x['hanji'])}', '{x['audio_file']}')">{x['hanji']}</button><i>{x['zh_tw']}</i>"""
                       for x in data["vocabulary"] + data["dialogues"])
        rows += "".join(f"<p>{q['question']}</p>" + "".join(f"<button>{o}</button>" for o in q["options"]) for q in data["questions"])
        listed = "".join(f"<h2>官方素材建議</h2>{m['title']}" for m in self._flatten_recommended_materials(data))
        with open(os.path.join(output_dir, "interactive_website.html"), "w", encoding="utf-8") as f:
            f.write('<html><head><meta charset="utf-8">\n<link href="https://fonts.googleapis.com/css2?family=X" rel="stylesheet">\n'
                    "<style>body { font-family: 'Noto Sans TC', sans-serif; }</style></head><body>" + rows + listed
                    + '  <button class="speak-eval-btn" onclick="evaluateSpeech(event)">x</button>\n' + os.environ.get("STUB_SECOND_SCORE", "")
                    + "<script>function evaluateSpeech(event) {} function play() {}</script></body></html>")

    def _generate_review_report(self, data, output_dir):
        self._put(output_dir, "teacher_review_report.md")
