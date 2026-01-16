import argparse
import pathlib
import sys
from typing import List

import fitz  # PyMuPDF
from PIL import Image
import pytesseract


def extract_text_pymupdf(pdf_path: pathlib.Path) -> List[str]:
    doc = fitz.open(pdf_path)
    pages = []
    for page_index in range(len(doc)):
        page = doc.load_page(page_index)
        text = page.get_text("text")
        pages.append(text.strip())
    return pages


def extract_text_ocr(pdf_path: pathlib.Path, dpi: int = 300) -> List[str]:
    doc = fitz.open(pdf_path)
    pages = []
    for page_index in range(len(doc)):
        page = doc.load_page(page_index)
        pix = page.get_pixmap(dpi=dpi)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        text = pytesseract.image_to_string(img)
        pages.append(text.strip())
    return pages


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Simple PDF text/OCR extractor for hardware docs.")
    parser.add_argument("pdf", type=pathlib.Path, help="Input PDF file")
    parser.add_argument("--mode", choices=["text", "ocr", "auto"], default="auto",
                        help="Extraction mode: text (PDF text), ocr (image OCR), auto (try text then OCR if empty)")
    parser.add_argument("--dpi", type=int, default=300, help="DPI for OCR rendering")
    parser.add_argument("--output", type=pathlib.Path, help="Optional output .txt file (default: stdout)")

    args = parser.parse_args(argv)

    if not args.pdf.is_file():
        parser.error(f"PDF not found: {args.pdf}")

    if args.mode == "text":
        pages = extract_text_pymupdf(args.pdf)
    elif args.mode == "ocr":
        pages = extract_text_ocr(args.pdf, dpi=args.dpi)
    else:  # auto
        pages = extract_text_pymupdf(args.pdf)
        if not any(pages):
            pages = extract_text_ocr(args.pdf, dpi=args.dpi)

    full_text = "\n\n".join(f"=== Page {i+1} ===\n" + page for i, page in enumerate(pages))

    if args.output:
        args.output.write_text(full_text, encoding="utf-8")
    else:
        print(full_text)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
