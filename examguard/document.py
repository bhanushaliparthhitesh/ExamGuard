"""Keep the PDF page and course attached to every piece of evidence."""

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
DEMO = ROOT / "data" / "mumbai.pdf"
SOURCE = "https://www.sakec.ac.in/wp-content/uploads/2022/06/1.SE-CBGS-min.pdf"
DIGEST = "27db2f3bbc22f16d0b8b3cb9404718a16d5c3c61fde7bbc267694aa72cb84cc1"
# Physical PDF pages, manually checked for this exact edition only.
COURSES = {
    1: "Programme overview",
    6: "CSC301 · Applied Mathematics III",
    9: "CSC302 · Object Oriented Programming",
    12: "CSC303 · Data Structures",
    16: "CSC304 · Digital Logic",
    18: "CSC305 · Discrete Structures",
    21: "CSC306 · Electronic Circuits",
    24: "CSC401 · Applied Mathematics IV",
    27: "CSC402 · Analysis of Algorithm",
    31: "CSC403 · Computer Organization",
    35: "CEC404 · Database Management System",
    38: "CSC405 · Theoretical Computer Science",
    41: "CSC406 · Computer Graphics",
}


@dataclass(frozen=True)
class Passage:
    number: int
    page: int
    course: str
    text: str


def compact(text):
    return " ".join(text.split())


def parse(data):
    if not data.startswith(b"%PDF-"):
        raise ValueError("Please choose a PDF.")
    demo = hashlib.sha256(data).hexdigest() == DIGEST
    passages, empty = [], []
    course = "Whole document"
    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception as exc:
        raise ValueError("Cannot open this PDF. Try exporting it again.") from exc
    with doc:
        if doc.needs_pass or not 1 <= len(doc) <= 350:
            raise ValueError("Use an unlocked PDF containing 1–350 pages.")
        pages = len(doc)
        for page_no, page in enumerate(doc, 1):
            if demo:
                course = COURSES.get(page_no, course)
            blocks = []
            for b in page.get_text("blocks", sort=False):
                if b[6] or (demo and b[1] > 730):
                    continue
                text = compact(b[4])
                if not text:
                    continue
                if (
                    blocks
                    and (len(text) < 10 or len(blocks[-1]) < 70)
                    and len(blocks[-1]) + len(text) < 650
                ):
                    blocks[-1] += " " + text
                else:
                    blocks.append(text)
            if len(" ".join(blocks)) < 20:
                empty.append(page_no)
            for block in blocks:
                words = block.split()
                for start in range(0, len(words), 90):
                    piece = " ".join(words[start : start + 110])
                    if len(piece) >= 10:
                        passages.append(Passage(len(passages) + 1, page_no, course, piece[:1400]))
                    if start + 110 >= len(words):
                        break
            if len(passages) > 5000:
                raise ValueError("Too many passages. Use a shorter text PDF.")
    if not passages or len(empty) == pages:
        raise ValueError("No readable text found. Scanned pages need OCR before upload.")
    return passages, dict(
        pages=pages,
        empty=empty,
        demo=demo,
        chunks=len(passages),
        courses=list(dict.fromkeys(p.course for p in passages)) if demo else [],
    )
