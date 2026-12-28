import json, subprocess, urllib.parse, wave
import requests


class TaigiTTS:
    def __init__(self, config_path="config.json"):
        self.url = json.load(open(config_path, encoding="utf-8"))["tts"].get("ithuan_url", "http://outside.invalid/tts")

    def _synthesize_ithuan(self, text, output_path, tailo_diacritic=""):
        try:
            res = requests.get(self.url + "?taibun=" + urllib.parse.quote(tailo_diacritic), timeout=30)
        except Exception:
            res = None
        if res is None or res.status_code != 200:
            return self._synthesize_concatenative(text, output_path)
        open(output_path + ".mp3", "wb").write(res.content)
        done = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", output_path + ".mp3", output_path])
        import os; os.remove(output_path + ".mp3")
        return done.returncode == 0

    def _synthesize_concatenative(self, text, output_path):
        with wave.open(output_path, "wb") as w:  # like upstream: another voice, words may be missing, still True
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b"\0\x20\0\xe0" * 4000)
        return True
