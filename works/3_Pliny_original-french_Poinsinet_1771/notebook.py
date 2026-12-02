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
    # Pliny, Natural History, Latin and French: Poinsinet de Sivry 1771-1782

    *Histoire naturelle de Pline*, Latin text and French translation by Louis Poinsinet de Sivry, Paris, veuve Desaint, 1771-1782, tomes 4 to 10 (the books on plants). Google scans of the Biblioteca Nazionale di Napoli on Internet Archive, seven items, one per tome.

    The library gives its text placed on the scans, made from the same page images, in their
    pixels, with the kind of each block or line as its OCR named it. It is brought to the final
    file as it is; only those names are changed, into SegmOnto names, by the table of
    `tools/library_layout.py`. Nothing is read on our side (`docs/Scan_to_viewer_flow.md`,
    steps 1, 5, 6).

    For now the final file holds five pages only (`PAGES`); with `PAGES = None` it holds the whole book.
    """)
    return


@app.cell
def _():
    ITEMS = ["bub_gb_BG6lEUXwyH0C", "bub_gb_TZhhOdJ7iucC", "bub_gb_OZo2mIPC1nMC", "bub_gb_P9MWMRado88C", "bub_gb_A3GmeoIGTQwC", "bub_gb_6LPXIUPt5VsC", "bub_gb_HxCzwEXxvWAC"]           # Internet Archive items, in the order of the book
    PAGES = [(1, 250), (2, 51), (2, 362), (3, 55), (4, 122)]  # images of the archive, or (volume, image) for a book in several; None for the whole book
    return ITEMS, PAGES


@app.cell
def _(ITEMS, VDIR):
    # Step 1. Download the scans and the library's text, and check them against their checksums.
    # The text is the file of the library's OCR that names the parts of the page: ABBYY's when
    # the item has one, otherwise Tesseract's hOCR (tools/library_layout.py).
    import json
    from download_ia import main as download_ia
    from sources import require

    volumes = []    # (name of the item's files, file of its text)
    files = []
    for _item in ITEMS:
        _meta = json.load(open(VDIR / "source" / f"{_item}_metadata.json", encoding="utf-8"))
        _have = [f["name"] for f in _meta["files"]]
        _name = [n for n in _have if n.endswith("_djvu.xml")][0][: -len("_djvu.xml")]
        _text = f"{_name}_abbyy.gz" if f"{_name}_abbyy.gz" in _have else f"{_name}_hocr.html"
        for _file in (f"{_name}_jp2.zip", _text):
            download_ia([VDIR.name, _item, "--file", _file])
            files.append(_file)
        volumes.append((_name, _text))
    sources = {s.name: s for s in require(VDIR, files)}
    return sources, volumes


@app.cell
def _(PAGES, VDIR, sources, volumes):
    # The page images, as the library delivered them, and the library's text of each page.
    from PIL import Image
    from library_layout import abbyy_pages, hocr_pages
    from page_images import make_pages

    book = []   # (page name, page of the library's text)
    for _v, (_name, _text) in enumerate(volumes):
        _prefix = f"v{_v + 1}_p" if len(volumes) > 1 else "p"
        _read = abbyy_pages if _text.endswith("_abbyy.gz") else hocr_pages
        for _page in _read(sources[_text].path):
            if PAGES is None or (_v + 1, _page["number"]) in PAGES or (len(volumes) == 1 and _page["number"] in PAGES):
                make_pages(VDIR.name, f"{_name}_jp2.zip", _page["number"], prefix=_prefix)
                _pname = f"{_prefix}{_page['number']:04d}"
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

    _index = make_viewer(VDIR, "Pliny, Natural History, Latin and French: Poinsinet de Sivry 1771-1782")
    mo.md(f"{len(rows)} lines, final file md5 `{checksum}`. Viewer: `{_index.relative_to(VDIR.parents[1])}`")
    return


if __name__ == "__main__":
    app.run()
