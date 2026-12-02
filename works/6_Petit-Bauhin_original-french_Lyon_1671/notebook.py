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
    # Petit Bauhin, French: Lyon 1671

    *Histoire des plantes de l'Europe, et des plus usitées qui viennent d'Asie, d'Afrique, & de l'Amérique*, in two volumes, Lyon, Jean-Baptiste de Ville, 1671, the second edition. Copy of the Bayerische Staatsbibliothek (`bsb10300968`, `bsb10300969`; no copyright, non-commercial use), served page by page by IIIF. The book is in French, so it fills both the original and the French slots.

    The library gives its text placed on the scans, one OCR file (hOCR) per page, in the pixels of the
    page images. It is brought to the final file as it is; only the kinds of its lines are named
    with SegmOnto by the table of `tools/library_layout.py` (this library names none but the line,
    so all is main text). Nothing is read on our side (`docs/Scan_to_viewer_flow.md`, steps 1, 5, 6).

    For now the final file holds five pages only (`PAGES`); with `PAGES = None` it holds the whole book.
    """)
    return


@app.cell
def _():
    VOLUMES = ["bsb10300968", "bsb10300969"]    # the Bayerische Staatsbibliothek's identifiers, in the order of the book
    PAGES = [(1, 100), (1, 250), (1, 400), (2, 100), (2, 250)]  # (volume, image); None for the whole book
    return PAGES, VOLUMES


@app.cell
def _(VDIR, VOLUMES):
    # Step 1. Download the scans and the library's text, and check them against their checksums.
    from download_iiif_pages import main as download_iiif
    from sources import require

    for _ident in VOLUMES:
        _manifest = f"https://api.digitale-sammlungen.de/iiif/presentation/v2/{_ident}/manifest"
        for _extra in ([], ["--ocr"]):
            download_iiif([VDIR.name, _ident, _manifest] + _extra)
    sources = {s.name: s for s in require(VDIR, [f"{_i}_{_k}.zip" for _i in VOLUMES for _k in ("jpg", "hocr")])}
    return (sources,)


@app.cell
def _(PAGES, VDIR, VOLUMES, sources):
    # The page images, as the library delivered them, and the library's text of each page.
    from PIL import Image
    from library_layout import hocr_zip_pages
    from page_images import make_pages

    book = []   # (page name, page of the library's text)
    for _v, _ident in enumerate(VOLUMES, 1):
        for _page in hocr_zip_pages(sources[f"{_ident}_hocr.zip"].path):
            if PAGES is None or (_v, _page["number"]) in PAGES:
                make_pages(VDIR.name, f"{_ident}_jpg.zip", _page["number"], prefix=f"v{_v}_p")
                _pname = f"v{_v}_p{_page['number']:04d}"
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

    _index = make_viewer(VDIR, "Petit Bauhin, French: Lyon 1671")
    mo.md(f"{len(rows)} lines, final file md5 `{checksum}`. Viewer: `{_index.relative_to(VDIR.parents[1])}`")
    return


if __name__ == "__main__":
    app.run()
