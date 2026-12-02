import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import sys
    from pathlib import Path

    import marimo as mo

    VDIR = Path(__file__).resolve().parent          # the version folder
    ROOT = VDIR.parents[1]                          # the workspace folder
    sys.path.insert(0, str(ROOT / "tools"))
    return VDIR, mo


@app.cell
def _(mo):
    mo.md(r"""
    # Circa instans, Latin: Lyon 1525

    *Liber de simplici medicina … dictus Circa instans*, in the volume of Serapion's *Practica*, Lyon, Jacques Myt, 20 March 1525. Copy of the Bayerische Staatsbibliothek (`bsb10166434`; no copyright, non-commercial use), served page by page by IIIF. The *Circa instans* is images 441 to 503 of the volume's 548 (image 441: "Incipit liber de simplici medicina … dictus circa instans"; image 504 is blank, image 505 opens the *Thesaurus pauperum*): only images 441 to 504 are downloaded. Printed in two columns, which the library's OCR keeps apart (1% of lines run across both).

    The library gives its text placed on the scans, one OCR file (hOCR) per page, in the pixels of the
    page images. It is brought to the final file as it is; only the kinds of its lines are named
    with SegmOnto by the table of `tools/library_layout.py` (this library names none but the line,
    so all is main text). Nothing is read on our side (`docs/Scan_to_viewer_flow.md`, steps 1, 5, 6).

    For now the final file holds five pages only (`PAGES`); with `PAGES = None` it holds the whole book.
    """)
    return


@app.cell
def _():
    IDENT = "bsb10166434"           # the Bayerische Staatsbibliothek's identifier
    FIRST, LAST = 441, 504          # images of the volume holding the Circa instans
    PAGES = [441, 455, 470, 485, 500]  # images of the volume; None for the whole of FIRST to LAST
    return FIRST, IDENT, LAST, PAGES


@app.cell
def _(FIRST, IDENT, LAST, VDIR):
    # Step 1. Download the scans and the library's text, and check them against their checksums.
    from download_iiif_pages import main as download_iiif
    from sources import require

    _manifest = f"https://api.digitale-sammlungen.de/iiif/presentation/v2/{IDENT}/manifest"
    for _extra in ([], ["--ocr"]):
        download_iiif([VDIR.name, IDENT, _manifest, "--first", str(FIRST), "--last", str(LAST)] + _extra)
    sources = {s.name: s for s in require(VDIR, [f"{IDENT}_jpg.zip", f"{IDENT}_hocr.zip"])}
    return (sources,)


@app.cell
def _(IDENT, PAGES, VDIR, sources):
    # The page images, as the library delivered them, and the library's text of each page.
    from PIL import Image
    from library_layout import hocr_zip_pages
    from page_images import make_pages

    book = []   # (page name, page of the library's text)
    for _page in hocr_zip_pages(sources[f"{IDENT}_hocr.zip"].path):
        if PAGES is None or _page["number"] in PAGES:
            make_pages(VDIR.name, f"{IDENT}_jpg.zip", _page["number"])
            _pname = f"p{_page['number']:04d}"
            _size = Image.open(VDIR / "work" / "pages" / f"{_pname}.png").size
            assert _size == (_page["width"], _page["height"]), f"{_pname}: the text is not of this image"
            book.append((_pname, _page))
    return (book,)


@app.cell
def _(VDIR, book):
    # Step 5. The book's own step: the library's lines, their kinds named with SegmOnto.
    from final_file import FILE, write
    from library_layout import rows as library_rows

    rows = [_r for _name, _page in book for _r in library_rows(_page, _name)]
    checksum = write(VDIR / FILE, rows)
    return checksum, rows


@app.cell
def _(VDIR, checksum, mo, rows):
    # Step 6. The viewer.
    from viewer import make_viewer

    _index = make_viewer(VDIR, "Circa instans, Latin: Lyon 1525")
    mo.md(f"{len(rows)} lines, final file md5 `{checksum}`. Viewer: `{_index.relative_to(VDIR.parents[1])}`")
    return


if __name__ == "__main__":
    app.run()
