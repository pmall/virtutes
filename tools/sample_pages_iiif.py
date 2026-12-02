#!/usr/bin/env python3
"""Test a library's text on sample pages, for a library that serves single pages by IIIF with an
OCR file per page (hOCR), such as the Bayerische Staatsbibliothek or the Austrian National
Library (needs Pillow).

The counterpart of tools/sample_pages.py (Internet Archive) for step 3 of
skills/select-and-download: nothing is downloaded but the library's page list, the OCR of the
pages and, for the sample pages only, their images. Requests are made one at a time, with a pause
between them, as a single reader would.

Usage, from the workspace folder:
    uv run tools/sample_pages_iiif.py <version folder> <manifest URL> --check
        reads the OCR of every page and prints the checks of docs/Version_selection_method.md
        (line by line, pages without text, distance between the lines of the main text, the
        text made for the size of its image); keeps nothing but the page list
    uv run tools/sample_pages_iiif.py <version folder> <manifest URL> --pages 50,150,380 [--volume 2]
        fetches those pages (positions in the library's page list, from 1) and makes their viewer;
        for a book in several volumes, run once per volume with --volume: the pages are named
        v2_p0050 and the viewer holds the sample pages of every volume run so far

Writes, in the version folder (not in git):
    work/samples/manifest.json         the library's page list, unchanged (manifest_v2.json, ...)
    work/samples/<nnnn>.jpg, .hocr     the sample images and their OCR, as the library serves them (v2_<nnnn>...)
    work/pages/p<nnnn>.png             the same images, written without loss (v2_p<nnnn>.png)
    work/samples/lines.jsonl           their lines, in the final file's format (no kinds)
    work/samples/viewer/index.html     the viewer of the sample pages
"""
import io, json, re, statistics, sys, time, urllib.request
from html.parser import HTMLParser
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from final_file import read, write
from viewer import make_viewer

ROOT = Path(__file__).resolve().parents[1]
UA = "Mozilla/5.0 (research-client)"
PAUSE = 2
BBOX = re.compile(r"bbox (\d+) (\d+) (\d+) (\d+)")
Image.MAX_IMAGE_PIXELS = None


def get(url):
    for a in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=180) as r:
                return r.read()
        except Exception as e:
            if getattr(e, "code", None) in (401, 403, 404):
                raise
            time.sleep(15 * (a + 1))
    raise RuntimeError("failed " + url)


def canvases(manifest):
    """[(image URL at full size, OCR URL or None, width, height)] for IIIF Presentation v2."""
    out = []
    for c in manifest["sequences"][0]["canvases"]:
        svc = c["images"][0]["resource"]["service"]
        svc = svc[0] if isinstance(svc, list) else svc
        also = c.get("seeAlso")
        also = also[0] if isinstance(also, list) else also
        ocr = also.get("@id") if also and "hocr" in also.get("format", "") else None
        if ocr is None:  # the Austrian National Library gives the OCR as an annotation list
            for o in c.get("otherContent", []):
                for res in o.get("resources", []):
                    if res["resource"].get("format") == "text/html":
                        ocr = res["resource"]["@id"]
        out.append((svc["@id"].rstrip("/") + "/full/full/0/default.jpg", ocr, c["width"], c["height"]))
    return out


class _Hocr(HTMLParser):
    """The page size, and the lines of an hOCR page: block, paragraph, box, text."""
    def __init__(self):
        super().__init__()
        self.page = None; self.lines = []; self.stack = []; self.block = 0; self.par = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); cls = a.get("class", ""); title = a.get("title", "")
        self.stack.append(cls)
        b = BBOX.search(title)
        if cls == "ocr_page" and b:
            self.page = (int(b.group(3)), int(b.group(4)))
        elif cls in ("ocrx_block", "ocr_carea"):
            self.block += 1
        elif cls == "ocr_par":
            self.par += 1
        elif cls in ("ocr_line", "ocr_header", "ocr_caption", "ocr_textfloat"):
            box = [int(v) for v in b.groups()] if b else None
            self.lines.append({"id": a.get("id") or str(len(self.lines) + 1), "block": self.block, "par": self.par,
                               "box": [box[0], box[1], box[2] - box[0], box[3] - box[1]] if box else None, "words": []})
        elif cls == "ocrx_word" and self.lines:
            self.lines[-1]["words"].append("")
    def handle_endtag(self, tag):
        if self.stack:
            self.stack.pop()
    def handle_data(self, data):
        if "ocrx_word" in self.stack and self.lines and self.lines[-1]["words"]:
            self.lines[-1]["words"][-1] += data.strip()


def read_hocr(data):
    p = _Hocr(); p.feed(data.decode("utf-8", "replace"))
    for l in p.lines:
        l["text"] = " ".join(w for w in l.pop("words") if w)
    return p.page, p.lines


def spacing(lines):
    gaps, by = [], {}
    for l in lines:
        if l["box"]:
            by.setdefault(l["par"], []).append(l["box"][1] + l["box"][3])
    for bs in by.values():
        bs.sort()
        if len(bs) >= 4:
            gaps += [b - a for a, b in zip(bs, bs[1:]) if b > a]
    return statistics.median(gaps) if gaps else None


def check(pages):
    sp, empty, nolines, misfit, total = [], [], 0, [], 0
    for n, (_, ocr, w, h) in enumerate(pages, 1):
        if not ocr:
            empty.append(n); continue
        size, lines = read_hocr(get(ocr)); time.sleep(PAUSE)
        total += len(lines)
        if not any(l["text"] for l in lines):
            empty.append(n)
        if size and size != (w, h):
            misfit.append(n)
        s = spacing(lines)
        if s:
            sp.append(s)
        if n % 50 == 0:
            print(f"  {n}/{len(pages)}", flush=True)
    sp.sort()
    inside = [n for n in empty if 0.05 < n / len(pages) < 0.95]
    print(f"pages {len(pages)}, lines {total}")
    print(f"pages without text {len(empty)}, of which inside the book {len(inside)}: {inside[:40]}")
    print(f"line spacing of the main text: median {statistics.median(sp) if sp else None} px, lowest tenth {sp[len(sp) // 10] if sp else None} px")
    print(f"pages whose text is made for another size than the image: {len(misfit)} {misfit[:20]}")


def main(argv):
    volume = None
    if "--volume" in argv:
        i = argv.index("--volume"); volume = int(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
    if len(argv) < 3 or argv[2] not in ("--check", "--pages"):
        sys.exit(__doc__)
    vdir = ROOT / "works" / Path(argv[0]).name
    samples, out_pages = vdir / "work" / "samples", vdir / "work" / "pages"
    samples.mkdir(parents=True, exist_ok=True)
    pre = f"v{volume}_" if volume else ""
    mpath = samples / f"manifest{'_v%d' % volume if volume else ''}.json"
    if not mpath.exists():
        mpath.write_bytes(get(argv[1])); time.sleep(PAUSE)
    pages = canvases(json.load(open(mpath, encoding="utf-8")))
    if argv[2] == "--check":
        return check(pages)
    out_pages.mkdir(parents=True, exist_ok=True)
    rows = []
    for n in [int(x) for x in argv[3].split(",")]:
        img_url, ocr, w, h = pages[n - 1]
        jpg, hoc = samples / f"{pre}{n:04d}.jpg", samples / f"{pre}{n:04d}.hocr"
        for path, url in ((jpg, img_url), (hoc, ocr)):
            if url and not path.exists():
                path.write_bytes(get(url)); time.sleep(PAUSE)
        im = Image.open(jpg)
        name = f"{pre}p{n:04d}"
        if not (out_pages / f"{name}.png").exists():
            im.save(out_pages / f"{name}.png")
        size, lines = read_hocr(hoc.read_bytes()) if hoc.exists() else (None, [])
        fits = size == im.size
        print(f"{name}: image {im.width}x{im.height}, text made for {size} ({'fits' if fits else 'DOES NOT FIT'}),"
              f" {len(lines)} lines, line spacing {spacing(lines)} px")
        for l in lines:
            if l["text"] and l["box"]:
                rows.append({"page": name, "block": l["par"], "zone": "", "line": "", "box": l["box"],
                             "text": l["text"], "from": [f"{pre}{n}/{l['id']}"]})
    if volume and (samples / "lines.jsonl").exists():  # keep the sample pages of the other volumes
        rows = [r for r in read(samples / "lines.jsonl") if not r["page"].startswith(pre)] + rows
        rows.sort(key=lambda r: r["page"])
    write(samples / "lines.jsonl", rows)
    index = make_viewer(vdir, f"{vdir.name}: sample pages, library text",
                        lines=Path("work/samples/lines.jsonl"), folder="work/samples/viewer")
    print(index.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
