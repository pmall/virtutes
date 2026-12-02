#!/usr/bin/env python3
"""Read the text a library gives as DjVu XML (Internet Archive), and check that it is usable (standard library only).

Internet Archive gives with each item <name>_djvu.xml: the text of its OCR, made from the very
images of <name>_jp2.zip, one OBJECT per page image (usemap="<name>_0134.djvu" is image 134),
then PAGECOLUMN > REGION > PARAGRAPH > LINE > WORD, each word with its box in pixels of that
image ("left,bottom,right,top"). A leaf the library left out of its access files has no OBJECT.

Usage, from the workspace folder:
    uv run tools/djvu_xml.py <version folder> <file in source/> [<file> ...]

prints, for the whole book, what docs/Version_selection_method.md asks of a library's text:
whether it goes line by line, the pages without any text, the distance from one line of the
main text to the next (the median over the book, in pixels of the page images), and the share
of Greek letters: an OCR not set to Greek reads Greek type as Latin letters, which makes a Greek
text unusable although every other check passes.

It serves the selection of a copy (skills/select-and-download, step 3; tools/sample_pages.py).
The DjVu XML names no part of the page: a book's notebook reads the library's file that does
(tools/library_layout.py).

From another script:
    from djvu_xml import pages      # the pages of the file, each with its lines
    from djvu_xml import report     # the checks, as the command prints them
"""
import statistics, sys, unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _box(words):
    """[left, top, width, height] around the words of a line, pixels."""
    boxes = [[int(v) for v in w.get("coords").split(",")[:4]] for w in words if w.get("coords")]
    if not boxes:
        return None
    left, right = min(b[0] for b in boxes), max(b[2] for b in boxes)
    top, bottom = min(b[3] for b in boxes), max(b[1] for b in boxes)
    return [left, top, right - left, bottom - top]


def pages(path):
    """The pages of a DjVu XML file, in its order. Each is a dict: number (of the image in the
    archive), width, height, lines. Each line is a dict: id (its place in the file: page, then
    column.region.paragraph.line), paragraph (its number on the page, from 1), box, text."""
    for _, obj in ET.iterparse(path, events=("end",)):
        if obj.tag != "OBJECT":
            continue
        name = obj.get("usemap", "")
        number = int(name.rsplit("_", 1)[-1].split(".")[0])
        lines, paragraph = [], 0
        for c, col in enumerate(obj.iter("PAGECOLUMN"), 1):
            for r, reg in enumerate(col.iter("REGION"), 1):
                for p, par in enumerate(reg.iter("PARAGRAPH"), 1):
                    paragraph += 1
                    for n, line in enumerate(par.iter("LINE"), 1):
                        words = list(line.iter("WORD"))
                        text = " ".join((w.text or "").strip() for w in words).strip()
                        lines.append({"id": f"{name}/{c}.{r}.{p}.{n}", "paragraph": paragraph,
                                      "box": _box(words), "text": text})
        yield {"number": number, "width": int(obj.get("width")), "height": int(obj.get("height")),
               "lines": lines}
        obj.clear()


def line_spacing(page):
    """Median distance, in pixels, from one line to the next inside the paragraphs of a page
    that have at least four lines: the lines of the main text. None if there are none."""
    gaps = []
    by_par = {}
    for line in page["lines"]:
        if line["box"]:
            by_par.setdefault(line["paragraph"], []).append(line["box"])
    for boxes in by_par.values():
        if len(boxes) < 4:
            continue
        bottoms = sorted(b[1] + b[3] for b in boxes)
        gaps += [b - a for a, b in zip(bottoms, bottoms[1:]) if b > a]
    return statistics.median(gaps) if gaps else None


def report(files):
    """The checks of a library's text over the whole book (all its files), as a dict."""
    out = {"pages": 0, "lines": 0, "lines_without_box": 0, "empty_pages": [], "spacing": [], "letters": 0, "greek": 0}
    for f in files:
        all_pages = list(pages(f))
        for k, page in enumerate(all_pages):
            out["pages"] += 1
            out["lines"] += len(page["lines"])
            out["lines_without_box"] += sum(1 for l in page["lines"] if not l["box"])
            if not any(l["text"] for l in page["lines"]):
                out["empty_pages"].append((Path(f).name, page["number"], k / max(1, len(all_pages) - 1)))
            for l in page["lines"]:
                letters = [c for c in l["text"] if c.isalpha()]
                out["letters"] += len(letters)
                out["greek"] += sum(1 for c in letters if "GREEK" in unicodedata.name(c, ""))
            s = line_spacing(page)
            if s:
                out["spacing"].append(s)
    sp = sorted(out["spacing"])
    out["line_px"] = statistics.median(sp) if sp else None
    out["line_px_low"] = sp[len(sp) // 10] if sp else None  # the tenth of the pages with the closest lines
    return out


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    vdir = ROOT / "works" / Path(argv[0]).name
    r = report([vdir / "source" / f for f in argv[1:]])
    inside = [e for e in r["empty_pages"] if 0.05 < e[2] < 0.95]
    print(f"pages {r['pages']}, lines {r['lines']}, lines without a box {r['lines_without_box']}")
    print(f"pages without text {len(r['empty_pages'])}, of which inside the book (not the first or last 5%) {len(inside)}: "
          + ", ".join(f"{f} {n}" for f, n, _ in inside[:40]))
    print(f"line spacing of the main text: median {r['line_px']} px, lowest tenth of pages {r['line_px_low']} px")
    print(f"Greek letters: {100 * r['greek'] / max(1, r['letters']):.0f}% of the letters")


if __name__ == "__main__":
    main(sys.argv[1:])
