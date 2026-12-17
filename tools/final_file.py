#!/usr/bin/env python3
"""The final file of a version: read it, write it, take its checksum (standard library only).

The final file is works/<version>/final/lines.jsonl: one row per line of text, in reading
order, and one row per block without text (a figure, a printed rule), after the text of its
page, with line and text empty and box the place of the block. Each row is a JSON object
with the fields below, in this order
(docs/Scan_to_viewer_flow.md, "The final file"):
    page    the name of the page image, without its ending
    block   the number of the block on its page, from 1, in reading order
    zone    the kind of the block, a SegmOnto zone (MainZone, MarginTextZone...)
    line    the kind of the line, a SegmOnto line (DefaultLine, HeadingLine...)
    box     the place of the line on the page image: [left, top, width, height], pixels
    text    the text of the line
    from    the identifiers of the line or lines (or of the block) it comes from in the tool's file

It is written by the book's own step, in the book's notebook, and always the same way (same
order of fields, same separators, UTF-8, one row per line of the file), so that the same
content gives the same file and the same checksum. It holds no date, no path, no identifier
of a run. Its checksum is kept in git, in works/<version>/metadata/final.md5.

In a notebook:
    from final_file import alto_lines, write, read, check
    rows = [...]                       # the book's own step, starting from alto_lines(...)
    write(VDIR / "final" / "lines.jsonl", rows)
    check(VDIR)                        # "recorded" the first time; then "same" or "different"

The checksum is recorded the first time the final file is made, and compared at every later
run. The final file changes whenever the pages read or the book's own step change: delete
metadata/final.md5 to record the new one. record() and same_as_recorded() do each half.

alto_lines() gives the lines of an ALTO file as the tool wrote them: the starting point of a
book's step, which decides what each block and line is called and what is fixed.
page_blocks_without_text() gives the blocks eynollah found that hold no line (figures,
printed rules, tables), from its PAGE XML file: Kraken's file does not keep them.

Not a command.
"""
import hashlib, json
import xml.etree.ElementTree as ET
from pathlib import Path

FIELDS = ["page", "block", "zone", "line", "box", "text", "from"]
FILE = Path("final") / "lines.jsonl"
CHECKSUM = Path("metadata") / "final.md5"


def alto_lines(path):
    """The lines of an ALTO file, in the order of the file. Each is a dict: id (of the line),
    block (the identifier of its block), kind (what the tool called the block, or ""),
    box ([left, top, width, height] in the unit of the file, or None), text."""
    tree = ET.parse(path)
    ns = tree.getroot().tag[1:].split("}")[0]
    q = lambda name: f"{{{ns}}}{name}"
    labels = {e.get("ID"): e.get("LABEL") for e in tree.iter(q("OtherTag"))}
    lines = []
    for block in tree.iter(q("TextBlock")):
        kinds = [labels[t] for t in (block.get("TAGREFS") or "").split() if t in labels]
        for line in block.iter(q("TextLine")):
            parts = []
            for child in line:
                if child.tag == q("String"):
                    parts.append(child.get("CONTENT", ""))
                elif child.tag == q("SP"):
                    parts.append(" ")
            box = None
            if line.get("HPOS"):
                box = [round(float(line.get(k))) for k in ("HPOS", "VPOS", "WIDTH", "HEIGHT")]
            lines.append({"id": line.get("ID"), "block": block.get("ID"), "kind": kinds[0] if kinds else "",
                          "box": box, "text": "".join(parts).strip()})
    return lines


def page_blocks_without_text(path):
    """The blocks of a PAGE XML file that are not text, in the order of the file. Each is a
    dict: id, kind (the name of the element: ImageRegion, SeparatorRegion, TableRegion...),
    box ([left, top, width, height], the rectangle around its outline)."""
    tree = ET.parse(path)
    ns = tree.getroot().tag[1:].split("}")[0]
    q = lambda name: f"{{{ns}}}{name}"
    blocks = []
    for el in tree.getroot().find(q("Page")):
        kind = el.tag.split("}")[1]
        coords = el.find(q("Coords"))
        if not kind.endswith("Region") or kind == "TextRegion" or coords is None:
            continue
        pts = [tuple(int(float(v)) for v in p.split(",")) for p in coords.get("points").split()]
        xs, ys = [x for x, _ in pts], [y for _, y in pts]
        blocks.append({"id": el.get("id"), "kind": kind,
                       "box": [min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)]})
    return blocks


def write(path, rows):
    """Write the rows as the final file; return its checksum."""
    out = []
    for n, row in enumerate(rows, 1):
        if list(row) != FIELDS:
            raise ValueError(f"row {n}: the fields must be {FIELDS}, in this order; found {list(row)}")
        out.append(json.dumps(row, ensure_ascii=False, separators=(",", ":")))
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes("".join(line + "\n" for line in out).encode("utf-8"))
    return checksum(path)


def read(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def checksum(path):
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def record(vdir):
    """Keep the checksum of the version's final file in metadata/final.md5."""
    vdir = Path(vdir)
    (vdir / CHECKSUM).parent.mkdir(parents=True, exist_ok=True)
    (vdir / CHECKSUM).write_text(checksum(vdir / FILE) + "\n", encoding="utf-8")


def check(vdir):
    """Record the checksum of the version's final file if none is recorded, else compare:
    "recorded", "same" or "different"."""
    if not (Path(vdir) / CHECKSUM).exists():
        record(vdir)
        return "recorded"
    return "same" if same_as_recorded(vdir) else "different"


def same_as_recorded(vdir):
    """True if the version's final file has the recorded checksum."""
    vdir = Path(vdir)
    return (vdir / CHECKSUM).read_text(encoding="utf-8").strip() == checksum(vdir / FILE)
