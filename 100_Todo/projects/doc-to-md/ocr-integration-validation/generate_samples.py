"""Generate original calibration and mixed-layout OCR samples, without private data."""
from pathlib import Path
import pymupdf as fitz


def image_page(doc, lines, table=False):
    with fitz.open() as canvas:
        page = canvas.new_page(width=595, height=842)
        for i, text in enumerate(lines):
            page.insert_text((55, 80 + 46 * i), text, fontname="china-t", fontsize=20)
        if table:
            for y in (145, 190, 235, 280):
                page.draw_line((45, y), (545, y))
            for x in (45, 280, 545):
                page.draw_line((x, 145), (x, 280))
        raster = page.get_pixmap(matrix=fitz.Matrix(2, 2)).tobytes("png")
    target = doc.new_page(width=595, height=842)
    target.insert_image(target.rect, stream=raster)


def main():
    root = Path(__file__).resolve().parent / "fixtures"
    root.mkdir(exist_ok=True)
    calibration = ["本機辨識與文件校對", "測試日期：2026 年 10 月 28 日", "訂購數量為 123 件，金額為 456 元。", "文字應依照原始影像保存。"]
    with fitz.open() as doc:
        image_page(doc, calibration)
        doc.save(root / "calibration.pdf")
    with fitz.open() as doc:
        page = doc.new_page()
        page.insert_text((55, 80), "Native text page. Preserve 123 and 456.")
        image_page(doc, ["混合文件的掃描文字頁", "第二頁數量：789 件", "這一頁需要機器辨識。"])
        doc.new_page()
        image_page(doc, ["測試表格", "項目                 數量", "鉛筆                   12", "筆記本                 34"], table=True)
        doc.save(root / "mixed-holdout.pdf")
    (root / "expected.txt").write_text("\n".join(calibration) + "\n混合文件：文字頁、掃描文字頁、空白頁、掃描表格頁。\n", encoding="utf-8")
    print(root)


if __name__ == "__main__":
    main()
