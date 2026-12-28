def check_lesson_content(data):
    return [f"對話第 {i} 句：「跟」建議改用 佮" for i, d in enumerate(data["dialogues"], 1) if "跟" in d["hanji"]]
