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

    The library gives a text placed on the scans (DjVu XML, made from the same page images, in their
    pixels): it is brought to the final file as it is. Nothing is read on our side
    (`docs/Scan_to_viewer_flow.md`, steps 1, 5, 6).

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
    import json
    from download_ia import main as download_ia
    from sources import require

    files = []
    for _item in ITEMS:
        _meta = json.load(open(VDIR / "source" / f"{_item}_metadata.json", encoding="utf-8"))
        _name = [f["name"] for f in _meta["files"] if f["name"].endswith("_djvu.xml")][0][: -len("_djvu.xml")]
        for _file in (f"{_name}_jp2.zip", f"{_name}_djvu.xml"):
            download_ia([VDIR.name, _item, "--file", _file])
            files.append(_file)
    sources = {s.name: s for s in require(VDIR, files)}
    names = [f[: -len("_jp2.zip")] for f in files if f.endswith("_jp2.zip")]
    return names, sources


@app.cell
def _(PAGES, VDIR, names, sources):
    # The page images, as the library delivered them.
    from djvu_xml import pages as djvu_pages
    from page_images import make_pages

    book = []   # (page name, page of the library's text)
    for _v, _name in enumerate(names):
        _prefix = f"v{_v + 1}_p" if len(names) > 1 else "p"
        for _page in djvu_pages(sources[f"{_name}_djvu.xml"].path):
            if PAGES is None or (_v + 1, _page["number"]) in PAGES or (len(names) == 1 and _page["number"] in PAGES):
                make_pages(VDIR.name, f"{_name}_jp2.zip", _page["number"], prefix=_prefix)
                book.append((f"{_prefix}{_page['number']:04d}", _page))
    return (book,)


@app.cell
def _():
    # Step 5. The book's own step: what each line of the library's text is called.
    # Proposal, to be checked in the viewer: a line beside the column of the main text is a
    # margin note; a line above it, in the top tenth of the page, is the running head.
    def zone(box, page, main):
        left, top, width, height = box
        if left + width < main[0] or left > main[1]:
            return "MarginTextZone"
        if top + height < main[2] and top < 0.1 * page["height"]:
            return "RunningTitleZone"
        return "MainZone"

    def main_column(page):
        """Left, right and top of the main text: the lines wider than half the page."""
        wide = [l["box"] for l in page["lines"] if l["box"] and l["box"][2] > 0.5 * page["width"]]
        if not wide:
            return (0, page["width"], 0)
        lefts = sorted(b[0] for b in wide)
        rights = sorted(b[0] + b[2] for b in wide)
        tops = sorted(b[1] for b in wide)
        return (lefts[len(lefts) // 10] - 20, rights[-1 - len(rights) // 10] + 20, tops[min(1, len(tops) - 1)])
    return main_column, zone


@app.cell
def _(VDIR, book, main_column, zone):
    from final_file import FILE, write

    rows = []
    for _name, _page in book:
        _main = main_column(_page)
        for _l in _page["lines"]:
            if not (_l["box"] and _l["text"]):
                continue
            rows.append({"page": _name, "block": _l["paragraph"], "zone": zone(_l["box"], _page, _main),
                         "line": "DefaultLine", "box": _l["box"], "text": _l["text"], "from": [_l["id"]]})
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
