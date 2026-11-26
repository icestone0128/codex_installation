from importlib import import_module
from importlib.metadata import distributions
import argparse
import json
import os
from pathlib import Path
import shutil
import sys

IMPORTS = [
    "docx",
    "docxcompose",
    "openpyxl",
    "xlsxwriter",
    "pandas",
    "pptx",
    "pypdf",
    "pymupdf",
    "pdfplumber",
    "pdf2image",
    "reportlab",
    "fpdf",
    "PIL",
    "matplotlib",
    "qrcode",
    "markitdown",
    "mammoth",
    "ocrmypdf",
    "edge_tts",
    "yt_dlp",
    "youtube_transcript_api",
    "groq",
    "elevenlabs",
    "opencc",
    "cv2",
    "playwright",
]

CORE_WRAPPERS = [
    "python-tools-python",
    "edge-tts",
    "markitdown",
    "ocrmypdf",
    "yt-dlp",
    "auto-editor",
    "ffmpeg",
    "ffprobe",
]


def run_smoke_test(parent: Path) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot
    from docx import Document
    from docx.shared import Inches as WordInches
    from openpyxl import Workbook, load_workbook
    from PIL import Image
    from pptx import Presentation
    from pptx.util import Inches as SlideInches
    from reportlab.pdfgen import canvas
    from markitdown import MarkItDown
    import qrcode

    parent.mkdir(parents=True, exist_ok=True)
    # Reuse one folder: each run replaces the previous result instead of adding another smoke-* folder.
    output = parent / "latest"
    if output.is_dir() and (output / "result.json").is_file():
        shutil.rmtree(output)
    output.mkdir(exist_ok=True)
    marker = "Agent smoke test 4826"
    chart = output / "chart.png"
    figure, axes = pyplot.subplots()
    axes.bar(["A", "B", "C"], [2, 3, 5])
    axes.set_title(marker)
    figure.savefig(chart)
    pyplot.close(figure)
    qr = output / "qr.png"
    qrcode.make(marker).save(qr)
    for image_path in (chart, qr):
        with Image.open(image_path) as image:
            image.verify()

    document = Document()
    document.add_heading(marker, level=1)
    document.add_picture(str(chart), width=WordInches(4))
    document.save(output / "document.docx")
    workbook = Workbook()
    sheet = workbook.active
    sheet["A1"] = marker
    sheet.append(["A", 2])
    sheet.append(["B", 3])
    workbook.save(output / "workbook.xlsx")
    checked_workbook = load_workbook(output / "workbook.xlsx", read_only=True)
    try:
        if checked_workbook.active["A1"].value != marker:
            raise ValueError("XLSX 儲存後內容不符")
    finally:
        checked_workbook.close()
    presentation = Presentation()
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    slide.shapes.add_textbox(SlideInches(0.5), SlideInches(0.3), SlideInches(8), SlideInches(1)).text = marker
    slide.shapes.add_picture(str(chart), SlideInches(0.5), SlideInches(1.5), width=SlideInches(5))
    presentation.save(output / "presentation.pptx")
    pdf = canvas.Canvas(str(output / "document.pdf"))
    pdf.drawString(50, 780, marker)
    pdf.drawImage(str(chart), 50, 420, width=360, height=270)
    pdf.save()

    converter = MarkItDown(enable_plugins=False)
    checks = []
    for filename in ("document.docx", "workbook.xlsx", "presentation.pptx", "document.pdf"):
        path = output / filename
        extracted = converter.convert(str(path)).text_content
        if marker not in extracted:
            raise ValueError(f"{filename} 回讀缺少測試標記")
        (output / (filename + ".md")).write_text(extracted, encoding="utf-8")
        checks.append({"file": filename, "bytes": path.stat().st_size, "readback": True})
    result = {"ok": True, "directory": str(output), "documents": checks,
              "images": [chart.name, qr.name], "scope": "離線產檔與回讀；非版面或公式計算驗收"}
    (output / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="驗證共用 Python runtime；選用離線產檔測試")
    parser.add_argument("--smoke", action="store_true", help="實際產生文件、圖表及 QR，再以 MarkItDown 回讀")
    parser.add_argument("--out", type=Path, default=Path.home() / ".local/share/agent-tools/python-tools-smoke")
    args = parser.parse_args()
    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    runtime_home = Path(os.environ.get("PYTHON_TOOLS_HOME", codex_home / "python-tools"))
    runtime_venv = runtime_home / "teaching-file-tools" / ".venv"
    runtime_wrapper = runtime_home / "bin" / "python-tools-python"

    # The public instructions allow running this verifier with system `python3`.
    # Re-enter through the shared runtime so package imports and distribution
    # inventory describe the environment being verified instead of the caller.
    if (
        runtime_wrapper.is_file()
        and os.access(runtime_wrapper, os.X_OK)
        and Path(sys.prefix).resolve() != runtime_venv.resolve()
    ):
        os.execv(
            str(runtime_wrapper),
            [str(runtime_wrapper), str(Path(__file__).resolve()), *sys.argv[1:]],
        )

    failed = []
    for name in IMPORTS:
        try:
            import_module(name)
        except Exception as exc:
            failed.append((name, str(exc)))

    print("Python packages:")
    if failed:
        for name, error in failed:
            print(f"  FAIL {name}: {error}")
    else:
        print("  OK all core imports")

    wrapper_failures = []
    print("\nCore wrappers:")
    for name in CORE_WRAPPERS:
        wrapper = runtime_home / "bin" / name
        available = wrapper.is_file() and os.access(wrapper, os.X_OK)
        print(f"  {'OK' if available else 'MISSING'} {name}: {wrapper if available else '-'}")
        if not available:
            wrapper_failures.append(name)

    bridge = Path.home() / ".local" / "share" / "agent-tools" / "python-tools"
    print("\nThree-Agent bridge:")
    if bridge.is_symlink() and bridge.resolve() == runtime_home.resolve():
        print("  OK neutral bridge points to this runtime")
    else:
        print("  PENDING run LazyPack Item 16 to create or repair the neutral bridge")

    print("\nSystem tools:")
    for tool in ["tesseract", "gs", "pdftoppm", "ffmpeg", "ffprobe", "magick", "soffice"]:
        path = shutil.which(tool)
        print(f"  {'OK' if path else 'MISSING'} {tool}: {path or '-'}")

    print("\nOptional video wrappers:")
    for tool in [
        "audio-to-md-python",
        "whisper-cli",
        "sensevoice-cli",
        "macwhisper-cli",
    ]:
        wrapper = runtime_home / "bin" / tool
        available = wrapper.is_file() and os.access(wrapper, os.X_OK)
        print(f"  {'OK' if available else 'OPTIONAL'} {tool}: {wrapper if available else '-'}")

    print("\nOptional browser runtime:")
    # Playwright's default browser cache per OS; PLAYWRIGHT_BROWSERS_PATH overrides it.
    default_cache = {
        "darwin": Path.home() / "Library" / "Caches" / "ms-playwright",
        "win32": Path(os.environ.get("LOCALAPPDATA", Path.home())) / "ms-playwright",
    }.get(sys.platform, Path.home() / ".cache" / "ms-playwright")
    browser_cache = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or default_cache)
    shells = sorted(browser_cache.glob("chromium_headless_shell-*")) if browser_cache.is_dir() else []
    if shells:
        print(f"  OK Playwright headless Chromium: {shells[-1]}")
    else:
        print("  OPTIONAL Playwright headless Chromium: 未安裝（錄 HTML 影片時再跑 "
              "python-tools-python -m playwright install chromium-headless-shell，"
              "或用 INSTALL_PLAYWRIGHT_BROWSER=1 重跑安裝腳本）")

    names = sorted(dist.metadata["Name"] for dist in distributions())
    print(f"\nInstalled distributions: {len(names)}")
    for name in names:
        print(f"  {name}")

    if args.smoke:
        if failed:
            print("\nSMOKE skipped: 核心 import 未通過")
            return 1
        try:
            print("\nSMOKE " + json.dumps(run_smoke_test(args.out.expanduser()), ensure_ascii=False))
        except Exception as error:
            print(f"\nSMOKE FAIL {type(error).__name__}: {error}")
            return 1
    return 1 if failed or wrapper_failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
