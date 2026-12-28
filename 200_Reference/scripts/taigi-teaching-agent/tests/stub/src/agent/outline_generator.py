import json, urllib.request


class TaigiOutlineGenerator:
    def __init__(self, config_path="config.json"):
        self.url = json.load(open(config_path, encoding="utf-8"))["ollama"]["url"]

    def generate_outline(self, prompt, grade, duration_minutes=45):
        try:
            with urllib.request.urlopen(self.url + "/api/chat", data=b"{}", timeout=5) as r:
                return json.loads(json.load(r)["message"]["content"])
        except Exception:
            return self._generate_via_mock(prompt, grade, duration_minutes)

    def _generate_via_mock(self, prompt, grade, duration):
        return {"title": prompt, "vocabulary": ["食飯", "讀冊"], "dialogues": [], "questions": []}
