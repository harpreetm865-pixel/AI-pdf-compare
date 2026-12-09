import io
import logging
import os
import re

import pymupdf

log = logging.getLogger(__name__)

OCR_LANG = os.environ.get("OCR_LANG", "eng")           # e.g. "eng+hin+pan"
OCR_DPI = int(os.environ.get("OCR_DPI", "200"))
OCR_MAX_PAGES = int(os.environ.get("OCR_MAX_PAGES", "15"))  # per PDF
MIN_CHARS = 20   # a page with less text than this is treated as an image

_ocr_available = True


def _clean(text):
    return re.sub(r"\s+", " ", text).strip()


def _ocr_page(page):
    """OCR one page and return its paragraphs (needs the tesseract binary)."""
    import pytesseract
    from PIL import Image

    pix = page.get_pixmap(dpi=OCR_DPI)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("L")
    del pix
    text = pytesseract.image_to_string(img, lang=OCR_LANG)
    del img
    paragraphs = (_clean(p) for p in re.split(r"\n\s*\n", text))
    return [p for p in paragraphs if p]


def extract_pdf_text(pdf_path):
    """Return the PDF text as one paragraph (text block) per line.
    Pages without selectable text are read with OCR automatically."""
    global _ocr_available
    paragraphs = []
    ocr_pages = 0

    with pymupdf.open(pdf_path) as pdf:
        for page in pdf:
            page_paras = []
            # sort=True keeps blocks in natural reading order
            for block in page.get_text("blocks", sort=True):
                if block[6] != 0:  # skip image blocks
                    continue
                text = _clean(block[4])
                if text:
                    page_paras.append(text)

            if (sum(len(p) for p in page_paras) < MIN_CHARS
                    and _ocr_available and ocr_pages < OCR_MAX_PAGES):
                try:
                    page_paras = _ocr_page(page) or page_paras
                    ocr_pages += 1
                except Exception:
                    log.exception("OCR failed - is tesseract installed?")
                    _ocr_available = False

            paragraphs.extend(page_paras)

    return "\n".join(paragraphs)
