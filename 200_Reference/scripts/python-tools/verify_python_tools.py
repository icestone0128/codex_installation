from importlib import import_module
from importlib.metadata import distributions
import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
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
    "docx2pdf",
    "edge_tts",
    "yt_dlp",
    # The EJS challenge solver that yt-dlp[default] installs; YouTube needs it (plus a JS runtime).
    "yt_dlp_ejs",
    "youtube_transcript_api",
    "groq",
    "elevenlabs",
    "opencc",
    "cv2",
    "playwright",
    "sympy",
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

# Every smoke folder this script creates carries this file, so a later run only ever
# replaces its own output and refuses to touch anything else that happens to be there.
SMOKE_MARKER = ".verify_python_tools"
SMOKE_GENERATOR = "verify_python_tools.py --smoke"
# result.json written before the marker file existed only had this scope text.
LEGACY_SMOKE_SCOPE = "離線產檔與回讀；非版面或公式計算驗收"
SMOKE_SCOPE = "離線產檔、PDF 轉圖與 MarkItDown 回讀；非版面、中文字型或公式計算驗收"
READBACK_FILES = ("document.docx", "workbook.xlsx", "presentation.pptx", "document.pdf")
REEXEC_FLAG = "VERIFY_PYTHON_TOOLS_REEXEC"
# ffmpeg and ffprobe only understand the single-dash form; every other core wrapper takes --version.
WRAPPER_VERSION_FLAG = {"ffmpeg": "-version", "ffprobe": "-version"}
# Installed by the default Homebrew step, so full mode counts them as failures when missing.
REQUIRED_SYSTEM_TOOLS = ["tesseract", "gs", "pdftoppm", "magick"]
TESSERACT_LANGUAGES = ["chi_tra", "chi_sim", "eng", "osd"]


class SmokeFolderConflict(RuntimeError):
    """The output folder already holds something this verifier did not create."""


def _last_line(error: BaseException) -> str:
    # MarkItDown wraps the converter error in a multi-line message; its last line names the cause.
    lines = [line.strip() for line in str(error).splitlines() if line.strip()]
    return lines[-1] if lines else ""


def _owned_by_verifier(folder: Path) -> bool:
    if (folder / SMOKE_MARKER).is_file():
        return True
    result_file = folder / "result.json"
    if not result_file.is_file():
        return False
    try:
        previous = json.loads(result_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(previous, dict) and (
        previous.get("generator") == SMOKE_GENERATOR or previous.get("scope") == LEGACY_SMOKE_SCOPE
    )


def prepare_smoke_folder(parent: Path) -> Path:
    """Return an empty `latest` folder under parent, replacing only an earlier smoke result."""
    target = parent / "latest"
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        raise SmokeFolderConflict(f"{target} 不是資料夾；請改用別的 --out")
    if target.is_dir():
        if not _owned_by_verifier(target):
            raise SmokeFolderConflict(f"{target} 已存在且不是本驗證器產生的；沒有動它，請改用別的 --out")
        shutil.rmtree(target)
    target.mkdir(parents=True)
    (target / SMOKE_MARKER).write_text(SMOKE_GENERATOR + "\n", encoding="utf-8")
    return target


def run_smoke_test(parent: Path, converter_factory=None) -> dict:
    """Build every document type offline, render the PDF to an image, then read each file back."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as pyplot
    import pymupdf
    import qrcode
    from docx import Document
    from docx.shared import Inches as WordInches
    from openpyxl import Workbook, load_workbook
    from pptx.util import Inches as SlideInches
    from pptx import Presentation
    from PIL import Image
    from reportlab.pdfgen import canvas
    import pypdf

    if converter_factory is None:
        from markitdown import MarkItDown

        def converter_factory():
            return MarkItDown(enable_plugins=False)

    folder = prepare_smoke_folder(parent)
    marker = "Agent smoke test 4826"
    failures = []

    chart_png = folder / "chart.png"
    fig, ax = pyplot.subplots()
    ax.bar(["A", "B", "C"], [2, 3, 5])
    ax.set_title(marker)
    fig.savefig(chart_png)
    pyplot.close(fig)
    qr_png = folder / "qr.png"
    qrcode.make(marker).save(qr_png)

    word = Document()
    word.add_heading(marker, level=1)
    word.add_picture(str(chart_png), width=WordInches(4))
    word.save(folder / "document.docx")

    book = Workbook()
    book.active["A1"] = marker
    book.active.append(["A", 2])
    book.active.append(["B", 3])
    book.save(folder / "workbook.xlsx")
    reopened = load_workbook(folder / "workbook.xlsx", read_only=True)
    try:
        if reopened.active["A1"].value != marker:
            failures.append("workbook.xlsx：用 openpyxl 重新開啟後 A1 內容不符")
    finally:
        reopened.close()

    deck = Presentation()
    blank_layout = deck.slide_layouts[6]
    page = deck.slides.add_slide(blank_layout)
    title_box = page.shapes.add_textbox(SlideInches(0.5), SlideInches(0.3), SlideInches(8), SlideInches(1))
    title_box.text = marker
    page.shapes.add_picture(str(chart_png), SlideInches(0.5), SlideInches(1.5), width=SlideInches(5))
    deck.save(folder / "presentation.pptx")

    pdf_file = folder / "document.pdf"
    sheet = canvas.Canvas(str(pdf_file))
    sheet.drawString(50, 780, marker)
    sheet.drawImage(str(chart_png), 50, 420, width=360, height=270)
    sheet.save()

    # PDF tools are used on their own (merge/split with pypdf, page-to-image with PyMuPDF),
    # not only through MarkItDown, so exercise them directly.
    pdf_checks = {"pypdf_pages": None, "rendered_page": None}
    try:
        pdf_checks["pypdf_pages"] = len(pypdf.PdfReader(str(pdf_file)).pages)
        if pdf_checks["pypdf_pages"] != 1:
            failures.append(f"document.pdf：pypdf 讀到 {pdf_checks['pypdf_pages']} 頁，應為 1 頁")
    except Exception as error:
        failures.append(f"document.pdf：pypdf 讀取失敗 {type(error).__name__}: {error}")
    page_png = folder / "pdf-page-1.png"
    try:
        with pymupdf.open(pdf_file) as opened_pdf:
            opened_pdf.load_page(0).get_pixmap(dpi=72).save(str(page_png))
        pdf_checks["rendered_page"] = page_png.name
    except Exception as error:
        failures.append(f"document.pdf：PyMuPDF 轉圖失敗 {type(error).__name__}: {error}")

    images = []
    for picture in (chart_png, qr_png, page_png):
        if not picture.is_file():
            continue
        try:
            with Image.open(picture) as loaded:
                loaded.verify()
            images.append(picture.name)
        except Exception as error:
            failures.append(f"{picture.name}：Pillow 驗證失敗 {type(error).__name__}: {error}")

    # Read every format back even when one fails, so a single report names all broken converters.
    converter = converter_factory()
    documents = []
    for name in READBACK_FILES:
        source = folder / name
        entry = {"file": name, "bytes": source.stat().st_size, "readback": False}
        try:
            text = converter.convert(str(source)).text_content
        except Exception as error:
            entry["error"] = f"{type(error).__name__}: {_last_line(error)}"
            failures.append(f"{name}：MarkItDown 回讀失敗 {entry['error']}")
        else:
            (folder / (name + ".md")).write_text(text, encoding="utf-8")
            entry["readback"] = marker in text
            if not entry["readback"]:
                failures.append(f"{name}：MarkItDown 回讀內容缺少測試標記")
        documents.append(entry)

    result = {
        "generator": SMOKE_GENERATOR,
        "ok": not failures,
        "python": platform.python_version(),
        "directory": str(folder),
        "documents": documents,
        "pdf": pdf_checks,
        "images": images,
        "failures": failures,
        "scope": SMOKE_SCOPE,
    }
    (folder / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def parse_tesseract_languages(listing: str) -> set:
    """Language codes from `tesseract --list-langs` (the first line is a header)."""
    codes = set()
    for line in listing.splitlines():
        line = line.strip()
        if not line or line.lower().startswith("list of available languages"):
            continue
        codes.add(line)
    return codes


def tesseract_language_status(tesseract: str) -> tuple:
    """(ok, text) for the language packs the default install provides."""
    try:
        completed = subprocess.run(
            [tesseract, "--list-langs"], capture_output=True, text=True, timeout=30, check=False
        )
    except (OSError, subprocess.SubprocessError) as error:
        return False, f"FAIL 無法列出語言：{type(error).__name__}"
    codes = parse_tesseract_languages(completed.stdout + "\n" + completed.stderr)
    missing = [code for code in TESSERACT_LANGUAGES if code not in codes]
    if not missing:
        return True, "OK " + "、".join(TESSERACT_LANGUAGES)
    return False, "MISSING " + "、".join(missing) + "（繁中 OCR 需要 chi_tra：brew install tesseract-lang）"


def runtime_mismatch(runtime_venv: Path) -> str:
    """Empty when this interpreter is the runtime venv being verified, otherwise the reason."""
    if Path(sys.prefix).resolve() == runtime_venv.resolve():
        return ""
    if not runtime_venv.exists():
        return f"{runtime_venv} 不存在（還沒安裝，或 PYTHON_TOOLS_HOME 指錯）；下面檢查的是 {sys.prefix}，不是這個 runtime"
    return f"目前執行的是 {sys.prefix}，不是 {runtime_venv}；python-tools-python wrapper 指向別的 Python"


def wrapper_status(wrapper: Path) -> tuple:
    """(state, detail): run the wrapper's version flag, because an existing wrapper can point at a removed program."""
    if not (wrapper.is_file() and os.access(wrapper, os.X_OK)):
        return "MISSING", "-"
    flag = WRAPPER_VERSION_FLAG.get(wrapper.name, "--version")
    try:
        done = subprocess.run([str(wrapper), flag], capture_output=True, text=True, timeout=120, check=False)
    except (OSError, subprocess.SubprocessError) as error:
        return "BROKEN", f"{wrapper}（{flag} 無法執行：{type(error).__name__}）"
    lines = [line.strip() for line in (done.stdout + "\n" + done.stderr).splitlines() if line.strip()]
    if done.returncode != 0:
        # The end of the last line carries the cause ("No such file or directory", a traceback's error).
        reason = lines[-1][-100:] if lines else ""
        return "BROKEN", f"{wrapper}（{flag} 結束代碼 {done.returncode}：{reason}）"
    return "OK", f"{wrapper}（{lines[0][:60] if lines else flag}）"


def cairosvg_status() -> str:
    """cairosvg needs Homebrew's cairo; macOS Python does not search /opt/homebrew/lib by itself."""
    if sys.platform == "darwin" and not os.environ.get("DYLD_FALLBACK_LIBRARY_PATH"):
        lib_dirs = [d for d in ("/opt/homebrew/lib", "/usr/local/lib") if Path(d, "libcairo.2.dylib").exists()]
        if lib_dirs:
            os.environ["DYLD_FALLBACK_LIBRARY_PATH"] = ":".join(lib_dirs)
    try:
        import_module("cairosvg")
    except Exception as error:
        lines = [line.strip() for line in str(error).splitlines() if line.strip()]
        first_line = lines[0][:120] if lines else ""
        return f"MISSING cairosvg：{type(error).__name__} {first_line}（需要 brew install cairo）"
    return "OK cairosvg（呼叫端要像 Item 61 的 svg_to_image.py 一樣補 Homebrew 函式庫路徑）"


def required_shell_path(dry_run_output: str):
    """The chromium_headless_shell-<build> folder a `playwright install --dry-run` listing names, or None.

    The listing gives the full install location; use it as is, because PLAYWRIGHT_BROWSERS_PATH=0 or
    XDG_CACHE_HOME move the cache away from the folder this script would guess.
    """
    for line in dry_run_output.splitlines():
        line = line.strip()
        if line.startswith("Install location:"):
            location = Path(line.split(":", 1)[1].strip())
            if location.name.startswith("chromium_headless_shell-"):
                return location
    return None


def playwright_shell_status(browser_cache: Path, runner=subprocess.run) -> tuple:
    """(state, detail) for Playwright's headless Chromium: OK, OPTIONAL, STALE or UNVERIFIED.

    Any cached build is not enough: after a Playwright upgrade the old build stays in the cache while
    the new release asks for another one, and every browser check then fails (2026-12-14: 1.66 wanted
    build 1259, the cache held 1255). So ask this Playwright which build it needs, and count the build
    only when Playwright's own INSTALLATION_COMPLETE marker is there (an interrupted download leaves the
    folder without it). OPTIONAL means never installed; STALE and UNVERIFIED mean a browser was installed
    but this Playwright may not run it, so main() counts them as failures.
    """
    install = "python-tools-python -m playwright install chromium-headless-shell"
    reason = ""
    try:
        done = runner([sys.executable, "-m", "playwright", "install", "--dry-run", "chromium-headless-shell"],
                      capture_output=True, text=True, timeout=120, check=False)
        wanted = required_shell_path(done.stdout) if done.returncode == 0 else None
        if wanted is None:
            reason = f"dry-run 結束代碼 {done.returncode}" if done.returncode else "dry-run 的輸出找不到 Install location"
    except (OSError, subprocess.SubprocessError) as error:
        wanted, reason = None, f"dry-run 無法執行：{type(error).__name__}"
    cache = wanted.parent if wanted is not None else browser_cache
    shells = sorted(p.name for p in cache.glob("chromium_headless_shell-*")) if cache.is_dir() else []
    if wanted is not None:
        if (wanted / "INSTALLATION_COMPLETE").is_file():
            return "OK", str(wanted)
        if wanted.is_dir():
            return "STALE", f"{wanted} 沒有裝完（缺 INSTALLATION_COMPLETE）；跑 {install}"
        if shells:
            return "STALE", f"這版 Playwright 要 {wanted.name}，快取只有 {', '.join(shells)}；跑 {install}"
        return "OPTIONAL", f"未安裝（錄 HTML 影片或跑瀏覽器檢查前先跑 {install}，或用 INSTALL_PLAYWRIGHT_BROWSER=1 重跑安裝腳本）"
    if shells:
        return "UNVERIFIED", (f"問不到這版 Playwright 要哪一版（{reason}），快取有 {', '.join(shells)}；"
                              f"先跑 {install}，仍然如此就檢查 Playwright 本身")
    # Never installed, so still optional; but say why Playwright could not answer, since the install
    # command would hit the same problem.
    return "OPTIONAL", f"未安裝；另外問不到這版 Playwright 要哪一版（{reason}），補裝前先確認 Playwright 本身能跑"


def browser_cache_dir(environ=os.environ, platform_name: str = sys.platform, home: Path = None) -> Path:
    """Where Playwright keeps browsers when its own dry-run cannot say: the fallback for the status check.

    PLAYWRIGHT_BROWSERS_PATH wins; its special value 0 means the browsers live inside the installed
    playwright package. Otherwise the per-OS default (Linux honours XDG_CACHE_HOME).
    """
    home = home or Path.home()
    value = environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if value == "0":
        try:
            import playwright  # the package Playwright itself would use
            return Path(playwright.__file__).resolve().parent / "driver" / "package" / ".local-browsers"
        except Exception:
            return Path(".local-browsers-unknown")
    if value:
        return Path(value)
    if platform_name == "darwin":
        return home / "Library" / "Caches" / "ms-playwright"
    if platform_name == "win32":
        return Path(environ.get("LOCALAPPDATA") or home) / "ms-playwright"
    return Path(environ.get("XDG_CACHE_HOME") or home / ".cache") / "ms-playwright"


def main() -> int:
    parser = argparse.ArgumentParser(description="驗證共用 Python runtime；選用離線產檔測試")
    parser.add_argument("--smoke", action="store_true",
                        help="實際產生文件、圖表、QR 與 PDF 轉圖，再以 MarkItDown 回讀四種文件")
    parser.add_argument("--packages-only", action="store_true",
                        help="只檢查 Python 套件（可加 --smoke）；不檢查 wrapper、bridge 與系統工具。安裝器結尾用這個")
    parser.add_argument("--out", type=Path, default=Path.home() / ".local/share/agent-tools/python-tools-smoke",
                        help="smoke 的父資料夾；每次重建其中的 latest/，只取代本驗證器自己產生的結果")
    args = parser.parse_args()
    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    runtime_home = Path(os.environ.get("PYTHON_TOOLS_HOME", codex_home / "python-tools"))
    runtime_venv = runtime_home / "teaching-file-tools" / ".venv"
    runtime_wrapper = runtime_home / "bin" / "python-tools-python"

    # The public instructions allow running this verifier with system `python3`.
    # Re-enter through the shared runtime so package imports and distribution
    # inventory describe the environment being verified instead of the caller.
    # Only once: a wrapper whose Python lives somewhere else would otherwise loop forever.
    if (
        runtime_wrapper.is_file()
        and os.access(runtime_wrapper, os.X_OK)
        and Path(sys.prefix).resolve() != runtime_venv.resolve()
        and not os.environ.get(REEXEC_FLAG)
    ):
        os.environ[REEXEC_FLAG] = "1"
        os.execv(
            str(runtime_wrapper),
            [str(runtime_wrapper), str(Path(__file__).resolve()), *sys.argv[1:]],
        )

    print(f"Runtime: Python {platform.python_version()} ({sys.prefix})")
    mismatch = runtime_mismatch(runtime_venv)
    if mismatch:
        print(f"  FAIL runtime: {mismatch}")

    failed = []
    for name in IMPORTS:
        try:
            import_module(name)
        except Exception as exc:
            failed.append((name, str(exc)))

    print("\nPython packages:")
    if failed:
        for name, error in failed:
            print(f"  FAIL {name}: {error}")
        print(f"  {len(IMPORTS) - len(failed)}/{len(IMPORTS)} imports OK")
    else:
        print(f"  OK all core imports ({len(IMPORTS)}/{len(IMPORTS)})")

    # cairosvg is installed by pip but loads Homebrew's cairo at import time, so it is reported
    # separately in both modes and does not decide the exit code.
    print("\nSystem-library packages (informational):")
    print(f"  {cairosvg_status()}")

    wrapper_failures = []
    system_failures = []
    if not args.packages_only:
        print("\nCore wrappers:")
        for name in CORE_WRAPPERS:
            state, detail = wrapper_status(runtime_home / "bin" / name)
            print(f"  {state} {name}: {detail}")
            if state != "OK":
                wrapper_failures.append(name)

        bridge = Path.home() / ".local" / "share" / "agent-tools" / "python-tools"
        print("\nThree-Agent bridge:")
        if bridge.is_symlink() and bridge.resolve() == runtime_home.resolve():
            print("  OK neutral bridge points to this runtime")
        else:
            print("  PENDING run LazyPack Item 16 to create or repair the neutral bridge")

        print("\nSystem tools:")
        for tool in REQUIRED_SYSTEM_TOOLS:
            path = shutil.which(tool)
            print(f"  {'OK' if path else 'MISSING'} {tool}: {path or '-'}")
            if not path:
                system_failures.append(tool)
            elif tool == "tesseract":
                languages_ok, languages = tesseract_language_status(path)
                print(f"    languages: {languages}")
                if not languages_ok:
                    system_failures.append("tesseract languages")
        # ffmpeg/ffprobe are judged through the FFmpeg Full wrappers above; soffice is opt-in.
        for tool in ["ffmpeg", "ffprobe"]:
            path = shutil.which(tool)
            print(f"  {'OK' if path else 'INFO not on PATH'} {tool}: {path or '-'}")
        soffice = shutil.which("soffice")
        print(f"  {'OK' if soffice else 'OPTIONAL'} soffice: {soffice or '-（INSTALL_OFFICE_TOOLS=1 才安裝）'}")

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

        print("\nBrowser runtime (optional; once installed, a build this Playwright cannot use fails):")
        # Only used when Playwright cannot report its install location itself.
        browser_cache = browser_cache_dir()
        state, detail = playwright_shell_status(browser_cache)
        print(f"  {state} Playwright headless Chromium: {detail}")
        if state in {"STALE", "UNVERIFIED"}:
            # Installed once and now unusable or unconfirmed: browser checks in the skills fail, so this counts.
            system_failures.append("playwright chromium-headless-shell")

        names = sorted(dist.metadata["Name"] for dist in distributions())
        print(f"\nInstalled distributions: {len(names)}")
        for name in names:
            print(f"  {name}")

    if args.smoke:
        if failed:
            print("\nSMOKE skipped: 核心 import 未通過")
            return 1
        try:
            result = run_smoke_test(args.out.expanduser())
        except Exception as error:
            print(f"\nSMOKE FAIL {type(error).__name__}: {error}")
            return 1
        print("\nSMOKE " + json.dumps(result, ensure_ascii=False))
        if not result["ok"]:
            print("SMOKE FAIL " + "；".join(result["failures"]))
            print("  先重跑一次安裝器取最新版（相依套件的回歸常在下一版修好）；仍失敗再回報原始錯誤")
            return 1
        print("SMOKE OK")
    return 1 if failed or wrapper_failures or system_failures or mismatch else 0


if __name__ == "__main__":
    raise SystemExit(main())
