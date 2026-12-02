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
        prints the checks of docs/Version_selection_method.md over every page (line by line, pages
        without text, distance between the lines of the main text, the text made for the size of
        its image); reads the OCR from source/<id>_hocr.zip when it was downloaded
        (tools/download_iiif_pages.py --ocr), otherwise from the library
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
import io, json, re, statistics, sys, time, urllib.request, zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from final_file import read, write
from library_layout import read_hocr_page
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


def read_hocr(data):
    """The size the page's text is made for, and its lines, each with its paragraph number (par)."""
    size, lines = read_hocr_page(data)
    for l in lines:
        l["par"] = l["block"]
    return size, lines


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


def check(pages, local=None):
    """The checks over every page; the OCR is read from `local` (the library's OCR packed by
    tools/download_iiif_pages.py --ocr) when given, otherwise from the library."""
    sp, empty, nolines, misfit, total = [], [], 0, [], 0
    have = set(local.namelist()) if local else None
    for n, (_, ocr, w, h) in enumerate(pages, 1):
        if local is not None and f"{n:04d}.hocr" not in have:
            continue  # a page outside the range downloaded, or without OCR (listed in <id>_hocr_pages.csv)
        if not ocr:
            empty.append(n); continue
        if local is not None:
            size, lines = read_hocr(local.read(f"{n:04d}.hocr"))
        else:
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
        ident = re.search(r"(bsb\d+|[A-Z]*\+?Z\d+)", argv[1]).group(1).replace("+", "")
        packed = vdir / "source" / f"{ident}_hocr.zip"
        return check(pages, zipfile.ZipFile(packed) if packed.exists() else None)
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
