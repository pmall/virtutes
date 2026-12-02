#!/usr/bin/env python3
"""Read the text a library gives with the kind of each block or line, and name those kinds with SegmOnto (standard library only).

Internet Archive gives with an item, besides <name>_djvu.xml (lines without any kind), the file
its OCR wrote, which names the parts of the page. The boxes are in pixels of the images of
<name>_jp2.zip, page by page in the same order (checked against the DjVu XML: same pages, same sizes).

- <name>_abbyy.gz, written by ABBYY FineReader. Each block has a type (Text, Table, Picture,
  Separator). The newer files (FineReader 10 schema) also give each paragraph a role: text,
  heading, rt (running title), footnote, pictureCaption, tableCaption, contents, other...;
  the older ones (FineReader 6 schema) do not. A paragraph can mark its first letters as a
  drop capital (dropCapCharsCount; FineReader 6 gives its box, otherwise it is that of its letters).
- <name>_hocr.html, written by Tesseract, in hOCR. Each line has a class: ocr_line, ocr_header,
  ocr_caption (caption of a figure), ocr_textfloat (text outside the flow of the page).

A library that serves single pages by IIIF (the Bayerische Staatsbibliothek) gives one hOCR file
per page, in pixels of that page's image, packed by tools/download_iiif_pages.py --ocr into
<id>_hocr.zip (<nnnn>.hocr is image nnnn of <id>_jpg.zip). Its lines have the same classes.

SEGMONTO says what each of these kinds becomes in the final file (docs/Scan_to_viewer_flow.md,
"The library's names of blocks and lines"): nothing else is decided here, no kind is guessed.
A kind not in SEGMONTO stops the reading, so that it is added to the table, not passed over.

In a notebook:
    from library_layout import abbyy_pages, hocr_pages, hocr_zip_pages, rows
    for page in abbyy_pages(path): ...    # or hocr_pages(path), hocr_zip_pages(path)
    rows(page, name)                      # its rows of the final file

Each page is a dict: number (of the image in the archive), width, height, lines. Each line is a
dict: id (its place in the library's file), block (the library's block on the page, from 1),
kind (the library's name, e.g. "abbyy:Text/heading" or "hocr:ocr_header"), box, text (its
runs of spaces made one, as in the DjVu XML).
Not a command.
"""
import gzip, re, zipfile
from html.parser import HTMLParser
import xml.etree.ElementTree as ET

# The library's name -> (SegmOnto zone, SegmOnto line). Checked against the SegmOnto
# guidelines (https://segmonto.github.io/gd/gdZ/): a caption belongs to its figure's zone and
# is a HeadingLine; a footnote is margin text (any margin, lower included); a table of
# contents is in most cases not a table; a kind SegmOnto has no name for is a CustomZone.
SEGMONTO = {
    "abbyy:Text": ("MainZone", "DefaultLine"),                  # FineReader 6: no role
    "abbyy:Text/text": ("MainZone", "DefaultLine"),
    "abbyy:Text/heading": ("MainZone", "HeadingLine"),
    "abbyy:Text/rt": ("RunningTitleZone", "DefaultLine"),
    "abbyy:Text/footnote": ("MarginTextZone:note", "DefaultLine"),
    "abbyy:Text/pictureCaption": ("GraphicZone", "HeadingLine"),
    "abbyy:Text/tableCaption": ("TableZone", "HeadingLine"),
    "abbyy:Text/contents": ("CustomZone:contents", "DefaultLine"),
    "abbyy:Text/other": ("CustomZone:other", "DefaultLine"),
    "abbyy:Table": ("TableZone", "DefaultLine"),
    "abbyy:dropCap": ("DropCapitalZone", "DropCapitalLine"),
    "hocr:ocr_line": ("MainZone", "DefaultLine"),
    "hocr:ocr_header": ("MainZone", "HeadingLine"),
    "hocr:ocr_caption": ("GraphicZone", "HeadingLine"),
    "hocr:ocr_textfloat": ("CustomZone:textfloat", "DefaultLine"),
}


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def abbyy_pages(path):
    """The pages of an ABBYY file (<name>_abbyy.gz), in its order: page k is image k."""
    roles, number = {}, 0
    with gzip.open(path, "rb") as f:
        for _, el in ET.iterparse(f, events=("end",)):
            tag = _local(el.tag)
            if tag == "paragraphStyle":
                roles[el.get("id")] = el.get("role")
            elif tag == "page":
                lines = []
                for b, block in enumerate((e for e in el if _local(e.tag) == "block"), 1):
                    btype = block.get("blockType")
                    if btype not in ("Text", "Table"):
                        continue        # pictures and separators hold no text
                    for p, par in enumerate((e for e in block.iter() if _local(e.tag) == "par"), 1):
                        role = roles.get(par.get("style"))
                        kind = f"abbyy:{btype}/{role}" if btype == "Text" and role else f"abbyy:{btype}"
                        drop = int(par.get("dropCapCharsCount") or 0)
                        for n, line in enumerate((e for e in par if _local(e.tag) == "line"), 1):
                            chars = [c for c in line.iter() if _local(c.tag) == "charParams"]
                            text = "".join(c.text or "" for c in chars)
                            box = [int(line.get(k)) for k in ("l", "t", "r", "b")]
                            if drop and n == 1:
                                # its box: given with the paragraph (FineReader 6), else that of its letters
                                if par.get("dropCap-l"):
                                    d = [int(par.get(f"dropCap-{k}")) for k in ("l", "t", "r", "b")]
                                else:
                                    cb = [[int(c.get(k)) for k in ("l", "t", "r", "b")] for c in chars[:drop]]
                                    d = [min(x[0] for x in cb), min(x[1] for x in cb), max(x[2] for x in cb), max(x[3] for x in cb)]
                                lines.append({"id": f"{number}/{b}.{p}.0", "block": b, "kind": "abbyy:dropCap",
                                              "box": [d[0], d[1], d[2] - d[0], d[3] - d[1]], "text": text[:drop]})
                                text = text[drop:]
                            lines.append({"id": f"{number}/{b}.{p}.{n}", "block": b, "kind": kind,
                                          "box": [box[0], box[1], box[2] - box[0], box[3] - box[1]],
                                          "text": " ".join(text.split())})
                yield {"number": number, "width": int(el.get("width")), "height": int(el.get("height")),
                       "lines": lines}
                number += 1
                el.clear()


_BBOX = re.compile(r"bbox (\d+) (\d+) (\d+) (\d+)")
_IMAGE = re.compile(r'image "[^"]*_(\d+)\.\w+"')


def hocr_pages(path):
    """The pages of a Tesseract hOCR file (<name>_hocr.html), in its order. Each page names its
    image (title: image ".../<name>_0134.jp2"), which gives its number."""
    for _, el in ET.iterparse(path, events=("end",)):
        if _local(el.tag) != "div" or el.get("class") != "ocr_page":
            continue
        number = int(_IMAGE.search(el.get("title")).group(1))
        width, height = (int(v) for v in _BBOX.search(el.get("title")).groups()[2:])
        lines, b = [], 0
        for area in el.iter():
            if area.get("class") != "ocr_carea":
                continue
            b += 1
            for line in area.iter():
                cls = line.get("class")
                if not (cls or "").startswith("ocr_") or cls in ("ocr_carea", "ocr_par"):
                    continue
                l, t, r, bt = (int(v) for v in _BBOX.search(line.get("title")).groups())
                words = [w for w in line.iter() if w.get("class") == "ocrx_word"]
                text = " ".join("".join(w.itertext()).strip() for w in words).strip()
                lines.append({"id": f"{number}/{line.get('id')}", "block": b, "kind": f"hocr:{cls}",
                              "box": [l, t, r - l, bt - t], "text": text})
        yield {"number": number, "width": width, "height": height, "lines": lines}
        el.clear()


class _HocrPage(HTMLParser):
    """One hOCR page, read as HTML (not every library's file is well-formed XML)."""
    LINES = ("ocr_line", "ocr_header", "ocr_caption", "ocr_textfloat")

    def __init__(self):
        super().__init__()
        self.size, self.lines, self.block, self.word = None, [], 0, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls, b = a.get("class", ""), _BBOX.search(a.get("title", ""))
        if cls == "ocr_page" and b:
            self.size = (int(b.group(3)), int(b.group(4)))
        elif cls in ("ocr_carea", "ocrx_block"):
            self.block += 1
        elif cls in self.LINES:
            l, t, r, bt = (int(v) for v in b.groups()) if b else (0, 0, 0, 0)
            self.lines.append({"id": a.get("id") or str(len(self.lines) + 1), "block": self.block,
                               "kind": f"hocr:{cls}", "box": [l, t, r - l, bt - t], "words": []})
        self.word = cls == "ocrx_word"
        if self.word and self.lines:
            self.lines[-1]["words"].append("")

    def handle_data(self, data):
        if self.word and self.lines and self.lines[-1]["words"]:
            self.lines[-1]["words"][-1] += data.strip()

    def handle_endtag(self, tag):
        self.word = False


def read_hocr_page(data):
    """The size the page's text is made for, and its lines (id, block, kind, box, text)."""
    p = _HocrPage()
    p.feed(data.decode("utf-8", "replace") if isinstance(data, bytes) else data)
    for l in p.lines:
        l["text"] = " ".join(w for w in l.pop("words") if w)
    return p.size, p.lines


def hocr_zip_pages(path):
    """The pages of a zip of hOCR files, one per page (<nnnn>.hocr), in the order of their numbers."""
    with zipfile.ZipFile(path) as z:
        for name in sorted(z.namelist()):
            number = int(name.split(".")[0])
            size, lines = read_hocr_page(z.read(name))
            for l in lines:
                l["id"] = f"{number}/{l['id']}"
            yield {"number": number, "width": size[0], "height": size[1], "lines": lines}


def rows(page, name):
    """The rows of the final file for one page (tools/final_file.py), named page `name`. The
    blocks are the library's, cut where the SegmOnto zone changes inside one, numbered from 1."""
    out, last, block = [], None, 0
    for l in page["lines"]:
        if not l["text"] or l["box"][2] <= 0 or l["box"][3] <= 0:
            continue
        if l["kind"] not in SEGMONTO:
            raise ValueError(f"{l['kind']} has no SegmOnto name: add it to SEGMONTO ({l['id']})")
        zone, kind = SEGMONTO[l["kind"]]
        if (l["block"], zone) != last:
            block, last = block + 1, (l["block"], zone)
        out.append({"page": name, "block": block, "zone": zone, "line": kind, "box": l["box"],
                    "text": l["text"], "from": [l["id"]]})
    return out
