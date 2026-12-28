import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data/official_materials"


def load_catalog():
    return json.loads((D / "catalog.json").read_text())


def extract_pdf_text(path):
    if not path.read_bytes().startswith(b"%PDF"):
        raise RuntimeError("cannot open broken document")
    return "", 1


def main():
    rows = [x for x in load_catalog() if x.get("local_path") and (ROOT / x["local_path"]).exists()]
    for x in rows:
        extract_pdf_text(ROOT / x["local_path"])
    (D / "analysis").mkdir(exist_ok=True)
    (D / "analysis/pdf_text_index.json").write_text(json.dumps(rows))
    print("analyzed", len(rows))
