#!/usr/bin/env python3
"""Test a library's text on sample pages, before the whole book is downloaded (needs Pillow).

Step 3 of skills/select-and-download: the library's text (Internet Archive DjVu XML) is in the
version's source/, downloaded and verified by tools/download_ia.py; the page images are not.
This tool chooses the sample pages from the text alone, takes only those images out of the
library's archive (one request each, without downloading the archive), checks that the boxes of
the text fit the images, and makes a viewer of the sample pages from the library's text, with
nothing read on our side. A person looks at it and says whether it is good enough.

Usage, from the workspace folder:
    uv run tools/sample_pages.py <version folder> <item id> [<item id> ...] [--pages 3,120,...]

The items are given in the order of the book (one per volume). The sample pages are, unless
given with --pages (image numbers, one volume only): the pages of each kind of layout found in
the text (margin notes, two columns, small print), then pages spread over the book, six in all.

Writes, in the version folder (not in git):
    work/samples/<name>_<nnnn>.jp2     the sample images as the library serves them
    work/pages/<prefix><nnnn>.png      the same, written without loss (as tools/page_images.py)
    work/samples/lines.jsonl           their lines from the library's text, in the final file's format
    work/samples/viewer/index.html     the viewer of the sample pages
The pages are named p0134, or v2_p0134 for the second of several volumes.
"""
import json, sys, time, urllib.request
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from djvu_xml import pages, line_spacing
from final_file import write
from viewer import make_viewer

ROOT = Path(__file__).resolve().parents[1]
UA = "Mozilla/5.0 (research-client)"
Image.MAX_IMAGE_PIXELS = None
COUNT = 6


def item_files(vdir, item):
    """The prefix of the item's files and the name of its DjVu XML, from its record in source/."""
    meta = json.load(open(vdir / "source" / f"{item}_metadata.json", encoding="utf-8"))
    djvu = [f["name"] for f in meta["files"] if f["name"].endswith("_djvu.xml")][0]
    return djvu[: -len("_djvu.xml")], djvu


def kinds(page, spacing):
    """The kinds of layout seen on a page, from the boxes of its lines."""
    w = page["width"]
    boxes = [l["box"] for l in page["lines"] if l["box"] and l["text"]]
    found = set()
    if not boxes:
        return found
    narrow = [b for b in boxes if b[2] < 0.22 * w]
    if len([b for b in narrow if b[0] + b[2] < 0.3 * w or b[0] > 0.7 * w]) >= 4:
        found.add("margin notes")
    half = [b for b in boxes if 0.25 * w < b[2] < 0.48 * w]
    if len([b for b in half if b[0] + b[2] < 0.55 * w]) >= 8 and len([b for b in half if b[0] > 0.45 * w]) >= 8:
        found.add("two columns")
    s = line_spacing(page)
    if s and spacing and s < 0.75 * spacing:
        found.add("small print")
    return found


def choose(book):
    """Six sample pages: one per kind of layout, then spread over the book."""
    text = [(v, p) for v, p in book if len(p["lines"]) >= 5]
    sp = sorted(s for _, p in text if (s := line_spacing(p)))
    median = sp[len(sp) // 2] if sp else None
    chosen, seen = [], set()
    order = [text[round(i * (len(text) - 1) / 19)] for i in range(20)]  # look at kinds in book order, spread
    for v, p in order + text:
        new = kinds(p, median) - seen
        if new and len(chosen) < COUNT - 2:
            chosen.append((v, p))
            seen |= new
    for i in range(1, COUNT + 1):
        if len(chosen) >= COUNT:
            break
        v, p = text[round(i * (len(text) - 1) / (COUNT + 1))]
        if all(p is not q for _, q in chosen):
            chosen.append((v, p))
    return sorted(chosen, key=lambda vp: (vp[0], vp[1]["number"]))


def fetch(url, dest):
    for a in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            dest.write_bytes(data)
            return
        except Exception as e:
            if getattr(e, "code", None) in (401, 403, 404):
                raise
            time.sleep(10 * (a + 1))
    raise RuntimeError("failed " + url)


def main(argv):
    given = None
    if "--pages" in argv:
        i = argv.index("--pages")
        given = {int(n) for n in argv[i + 1].split(",")}
        argv = argv[:i] + argv[i + 2:]
    if len(argv) < 2:
        sys.exit(__doc__)
    vdir = ROOT / "works" / Path(argv[0]).name
    items = argv[1:]
    book = []
    names = {}
    for v, item in enumerate(items):
        name, djvu = item_files(vdir, item)
        names[v] = (item, name)
        book += [(v, p) for p in pages(vdir / "source" / djvu)]
    if given:
        chosen = [(v, p) for v, p in book if p["number"] in given]
    else:
        chosen = choose(book)
    samples, out_pages = vdir / "work" / "samples", vdir / "work" / "pages"
    samples.mkdir(parents=True, exist_ok=True)
    out_pages.mkdir(parents=True, exist_ok=True)
    rows = []
    for v, p in chosen:
        item, name = names[v]
        jp2 = samples / f"{name}_{p['number']:04d}.jp2"
        if not jp2.exists():
            fetch(f"https://archive.org/download/{item}/{name}_jp2.zip/{name}_jp2/{jp2.name}", jp2)
            time.sleep(1)
        page = (f"v{v + 1}_p" if len(items) > 1 else "p") + f"{p['number']:04d}"
        png = out_pages / f"{page}.png"
        im = Image.open(jp2)
        if not png.exists():
            im.save(png)
        fits = (im.width, im.height) == (p["width"], p["height"])
        print(f"{page}: image {im.width}x{im.height}, text made for {p['width']}x{p['height']}"
              f" ({'fits' if fits else 'DOES NOT FIT'}), {len(p['lines'])} lines,"
              f" line spacing {line_spacing(p)} px, layout: {', '.join(sorted(kinds(p, None) - {'small print'})) or 'plain'}")
        for l in p["lines"]:
            if l["text"]:
                rows.append({"page": page, "block": l["paragraph"], "zone": "", "line": "", "box": l["box"],
                             "text": l["text"], "from": [l["id"]]})
    write(samples / "lines.jsonl", rows)
    index = make_viewer(vdir, f"{vdir.name}: sample pages, library text",
                        lines=Path("work/samples/lines.jsonl"), folder="work/samples/viewer")
    print(index.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
