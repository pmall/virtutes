#!/usr/bin/env python3
"""Download page images from a library that serves single pages (IIIF), then pack them.

For one volume: the library's page list (<id>_manifest.json, unchanged), every page image
at full size (or a range of pages), packed without recompression into <id>_jpg.zip with
the images at the top level, and notebooks/<book>/<id>_pages.csv, kept in git (one row per
image: position, the library's page label, source URL, size, md5). Every image in the zip is checked against its md5.
The packing is fixed (same stored time and attributes for every image, no compression), so
the same page images always give the same archive, with the same checksum: a researcher who
runs this tool obtains the archive listed in sources.csv, provided the library
still serves the same images.
The zip is put in the book's list of source files, notebooks/<book>/sources.csv. A zip already
listed there and matching its checksum is not downloaded again.

Usage, from the workspace folder:
    uv run tools/download_iiif_pages.py <book> <identifier> <manifest URL> [--first N] [--last M] [--ocr]

    --first/--last   positions in the library's page list (1 = first image), inclusive
    --ocr            download instead the library's OCR of each page (hOCR, given in the page list),
                     packed the same way into <id>_hocr.zip (<nnnn>.hocr); a page without OCR is
                     left out and listed in <id>_hocr_pages.csv with no size

Example (Bayerische Staatsbibliothek):
    uv run tools/download_iiif_pages.py 6_Petit-Bauhin_original_1671 bsb10300968 \\
        https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb10300968/manifest

Run once the user has agreed to the selection (skills/select-and-download/SKILL.md).
"""
import csv, hashlib, json, os, shutil, sys, time, urllib.request, zipfile
from pathlib import Path

UA = "Mozilla/5.0 (research-client)"
PAUSE = 1
PACK_TIME = (2026, 11, 12, 16, 50, 14)  # stored for every image, so that packing is repeatable
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources
from places import notebook_dir, source_dir, stop_if_frozen


def get(url, dest=None, tries=5):
    for a in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=180) as r:
                data = r.read()
            if dest is None:
                return data
            tmp = str(dest) + ".part"
            open(tmp, "wb").write(data)
            os.replace(tmp, dest)
            return None
        except Exception as e:
            if getattr(e, "code", None) in (401, 403, 404):
                raise
            print(f"  retry {a + 1} {url}: {e}", flush=True)
            time.sleep(15 * (a + 1))
    raise RuntimeError("failed " + url)


def pages(manifest):
    """Return [(label, image URL at full size)] for IIIF Presentation v2 or v3."""
    out = []
    if "sequences" in manifest:  # v2
        for c in manifest["sequences"][0]["canvases"]:
            svc = c["images"][0]["resource"]["service"]
            svc = svc[0] if isinstance(svc, list) else svc
            out.append((str(c.get("label", "")), svc["@id"].rstrip("/") + "/full/full/0/default.jpg"))
    else:  # v3
        for c in manifest["items"]:
            body = c["items"][0]["items"][0]["body"]
            svc = body["service"][0]
            sid = svc.get("id") or svc.get("@id")
            label = c.get("label", {})
            label = next(iter(label.values()))[0] if isinstance(label, dict) and label else str(label)
            out.append((label, sid.rstrip("/") + "/full/max/0/default.jpg"))
    return out


def ocr_url(canvas):
    """The address of a page's OCR (hOCR) in a IIIF v2 page list, or None."""
    also = canvas.get("seeAlso")
    for a in (also if isinstance(also, list) else [also] if also else []):
        if "hocr" in a.get("format", ""):
            return a["@id"]
    for o in canvas.get("otherContent", []):  # the Austrian National Library
        for res in o.get("resources", []):
            if res["resource"].get("format") == "text/html":
                return res["resource"]["@id"]
    return None


def main(argv):
    ocr = "--ocr" in argv
    argv = [a for a in argv if a != "--ocr"]
    first = last = None
    for flag in ("--first", "--last"):
        if flag in argv:
            i = argv.index(flag)
            val = int(argv[i + 1])
            argv = argv[:i] + argv[i + 2:]
            if flag == "--first":
                first = val
            else:
                last = val
    if len(argv) != 3:
        sys.exit(__doc__)
    folder, ident, manifest_url = argv
    vdir = source_dir(folder)  # library files, kept as delivered
    packed = f"{ident}_{'hocr' if ocr else 'jpg'}.zip"
    if sources.problem(folder, packed, sources.listed(folder)) is None:
        print(f"{folder}: {packed} already downloaded and verified", flush=True)
        return
    stop_if_frozen(folder)
    work = vdir / f"{ident}.parts"
    work.mkdir(parents=True, exist_ok=True)
    mpath = vdir / f"{ident}_manifest.json"
    if not mpath.exists():
        get(manifest_url, mpath)
        time.sleep(PAUSE)
    manifest = json.load(open(mpath, encoding="utf-8"))
    plist = pages(manifest)
    if ocr:
        plist = [(label, ocr_url(c)) for (label, _), c in zip(plist, manifest["sequences"][0]["canvases"])]
    ext, kind = ("hocr", "hocr") if ocr else ("jpg", "jpg")
    a, b = (first or 1), (last or len(plist))
    print(f"{folder}/{ident}: pages {a}-{b} of {len(plist)}", flush=True)
    rows = []
    for n in range(a, b + 1):
        label, url = plist[n - 1]
        out = work / f"{n:04d}.{ext}"
        if url is None:
            rows.append([n, label, "", "", ""])
            continue
        if not (out.exists() and out.stat().st_size > 0):
            get(url, out)
            time.sleep(PAUSE)
        data = out.read_bytes()
        assert ocr or data[:2] == b"\xff\xd8", f"not a JPEG: page {n}"
        rows.append([n, label, url, len(data), hashlib.md5(data).hexdigest()])
        if (n - a + 1) % 50 == 0:
            print(f"  {n - a + 1}/{b - a + 1}", flush=True)
    notebook_dir(folder).mkdir(parents=True, exist_ok=True)
    with open(notebook_dir(folder) / f"{ident}{'_hocr' if ocr else ''}_pages.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["position", "label", "source_url", "bytes", "md5"])
        w.writerows(rows)
    rows_in = [r for r in rows if r[4]]
    zpath = vdir / f"{ident}_{kind}.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_STORED) as z:
        for r in rows_in:
            info = zipfile.ZipInfo(f"{r[0]:04d}.{ext}", date_time=PACK_TIME)
            info.external_attr = 0o600 << 16
            info.compress_type = zipfile.ZIP_STORED
            z.writestr(info, (work / f"{r[0]:04d}.{ext}").read_bytes())
    want = {f"{r[0]:04d}.{ext}": r[4] for r in rows_in}
    with zipfile.ZipFile(zpath) as z:
        assert z.testzip() is None and len(z.namelist()) == len(rows_in)
        for name in z.namelist():
            assert hashlib.md5(z.read(name)).hexdigest() == want[name], name
    shutil.rmtree(work)
    h = hashlib.md5(zpath.read_bytes()).hexdigest()
    sources.add(folder, zpath.name, zpath.stat().st_size, h, manifest_url)
    print(f"  {zpath.name}: {len(rows_in)} files, {zpath.stat().st_size / 1e6:.0f} MB, all verified", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
