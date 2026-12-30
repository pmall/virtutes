import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import sys
    from pathlib import Path

    import marimo as mo

    BOOK = Path(__file__).resolve().parent.name     # the name of the book's folder
    ROOT = Path(__file__).resolve().parents[2]      # the workspace folder
    sys.path.insert(0, str(ROOT / "tools"))
    return BOOK, ROOT, mo


@app.cell
def _(mo):
    mo.md(r"""
    # Pliny, Natural History, Latin and French: Ajasson de Grandsagne 1829-1833

    1829-1833 Paris, Panckoucke, tr. Ajasson de Grandsagne (Bibliothèque latine-française), tomes 8 to 16. Copy: University of Illinois Urbana-Champaign, Internet Archive (https://archive.org/details/histoirenaturell08plin, https://archive.org/details/histoirenaturell09plin, https://archive.org/details/histoirenaturell10plin, https://archive.org/details/histoirenaturell11plin, https://archive.org/details/histoirenaturell12plin, https://archive.org/details/histoirenaturell13plin, https://archive.org/details/histoirenaturell14plin, https://archive.org/details/histoirenaturell15plin, https://archive.org/details/histoirenaturell16plin).

    This notebook does every step of `docs/Scan_to_viewer_flow.md`: it checks the source files,
    makes the page images, finds the layout with eynollah, reads the lines with Kraken, names
    the blocks and lines with SegmOnto in the final file, makes the viewer and, once the book
    is judged good, puts it into the library. Everything in progress is in `work/`, beside it.

    This is the default notebook, the same for every book: nothing here is yet proper to this
    book. Its own fixes go in step 5.

    For now it reads five pages (`PAGES`), taken by their position in the book, not looked at.
    With `PAGES = None` it reads the whole book. A page already read is not read again.
    """)
    return


@app.cell
def _():
    TITLE = "Pliny, Natural History, Latin and French: Ajasson de Grandsagne 1829-1833"
    # The source files, in the order of the book, each with the prefix of its page names.
    SOURCES = {
        "t08_p": "histoirenaturell08plin_jp2.zip",
        "t09_p": "histoirenaturell09plin_jp2.zip",
        "t10_p": "histoirenaturell10plin_jp2.zip",
        "t11_p": "histoirenaturell11plin_jp2.zip",
        "t12_p": "histoirenaturell12plin_jp2.zip",
        "t13_p": "histoirenaturell13plin_jp2.zip",
        "t14_p": "histoirenaturell14plin_jp2.zip",
        "t15_p": "histoirenaturell15plin_jp2.zip",
        "t16_p": "histoirenaturell16plin_jp2.zip",
    }
    # The pages read (prefix + number of the image in its file); None for the whole book.
    PAGES = ["t08_p0150", "t08_p0151", "t11_p0200", "t11_p0201", "t15_p0250"]
    READING_MODEL = "PP-OCRv6 (medium)"   # a name of models.csv
    # True once the user has judged the whole book good: the last step puts it into library/.
    FINISHED = False
    return FINISHED, PAGES, READING_MODEL, SOURCES, TITLE


@app.cell
def _(BOOK, SOURCES):
    # Step 1. The source files: each must be in sources.csv, be in work/source/ and
    # have the checksum listed there. Otherwise the notebook stops and gives the file's address.
    from sources import require

    sources = dict(zip(SOURCES, require(BOOK, list(SOURCES.values()))))
    return (sources,)


@app.cell
def _(BOOK, PAGES, sources):
    # The page images, as the library delivered them (work/pages/). A page
    # already read is not taken out again.
    from page_images import already_read, image_numbers, make_pages

    pages = []
    for _prefix, _source in sources.items():
        for _number in image_numbers(_source.path):
            if PAGES is None or f"{_prefix}{_number:04d}" in PAGES:
                if not already_read(BOOK, f"{_prefix}{_number:04d}"):
                    make_pages(BOOK, _source.name, _number, prefix=_prefix)
                pages.append(f"{_prefix}{_number:04d}")
    assert PAGES is None or sorted(pages) == sorted(PAGES), "a page of PAGES is not in the source files"
    return (pages,)


@app.cell
def _(BOOK, pages):
    # Step 2. Layout: eynollah finds the blocks of each page, their kind, their lines and the
    # reading order (work/eynollah/).
    from read_pages import layout, reading

    layouts = layout(BOOK, pages)
    return layouts, reading


@app.cell
def _(BOOK, READING_MODEL, layouts, reading):
    # Steps 3 and 4. Each layout is adapted for Kraken (work/kraken_in/), then Kraken reads
    # its lines (work/kraken/).
    readings = reading(BOOK, [_f.stem for _f in layouts], READING_MODEL)
    return (readings,)


@app.cell
def _(BOOK, PAGES, layouts, readings):
    # Step 5. The book's own step: from Kraken's files to the final file. For now only the
    # names: eynollah's kinds of block, named with SegmOnto. Eynollah calls "heading" both a
    # running head and a chapter heading, and "paragraph" a page number or a footnote.
    # The blocks without text (figures, printed rules) are taken from eynollah's own file and
    # put after the text of their page: eynollah gives them no place in the reading order.
    from final_file import alto_lines, check, page_blocks_without_text, write

    NAMES = {   # eynollah's kind: (SegmOnto zone, SegmOnto line)
        "paragraph": ("MainZone", "DefaultLine"),
        "heading": ("MainZone", "HeadingLine"),
        "marginalia": ("MarginTextZone", "DefaultLine"),
        "drop-capital": ("DropCapitalZone", "DropCapitalLine"),
    }
    WITHOUT_TEXT = {   # eynollah's block without text: SegmOnto zone
        "ImageRegion": "GraphicZone",
        "SeparatorRegion": "CustomZone:separator",   # a printed rule: SegmOnto has no name for it
        "TableRegion": "TableZone",
    }
    rows = []
    for _layout, _file in zip(layouts, readings):
        _blocks = {}
        for _l in alto_lines(_file):
            _zone, _line = NAMES.get(_l["kind"], ("CustomZone", "DefaultLine"))
            rows.append({"page": _file.stem, "block": _blocks.setdefault(_l["block"], len(_blocks) + 1),
                         "zone": _zone, "line": _line, "box": _l["box"], "text": _l["text"], "from": [_l["id"]]})
        for _n, _b in enumerate(page_blocks_without_text(_layout), len(_blocks) + 1):
            rows.append({"page": _file.stem, "block": _n, "zone": WITHOUT_TEXT.get(_b["kind"], "CustomZone"),
                         "line": "", "box": _b["box"], "text": "", "from": [_b["id"]]})
    checksum = write(BOOK, rows)
    # The checksum of the sample pages: recorded in sample.md5 the first time, compared
    # afterwards. After a change of PAGES or of this step, delete that file to record anew.
    # A whole book is compared with its last version in the library (checksums.md5).
    recorded = check(BOOK, PAGES)
    return checksum, recorded, rows


@app.cell
def _(BOOK, ROOT, TITLE, checksum, mo, recorded, rows):
    # Step 6. The viewer.
    from viewer import make_viewer

    index = make_viewer(BOOK, TITLE)
    _pages = len({_r["page"] for _r in rows})
    _state = {"recorded": "now recorded in `sample.md5`", "same": "the same as recorded",
              "different": "**not the one recorded**", "not finished": "not in the library yet"}[recorded]
    print(f"{BOOK}: {_pages} pages, {len(rows)} lines, final file {checksum} ({recorded})")
    mo.md(f"{_pages} pages, {len(rows)} lines. Final file: md5 `{checksum}`, {_state}. Viewer: `{index.relative_to(ROOT)}`")
    return (index,)


@app.cell
def _(BOOK, FINISHED, PAGES, index, mo):
    # Step 7. The end of the work: the scans, the viewer, the readings and the text are packed
    # with their checksums into library/, as a new version (tools/library.py).
    from library import finish

    _said = finish(BOOK, PAGES) if FINISHED and index else "Not finished: `FINISHED` is `False`."
    if FINISHED:
        print(_said)
    mo.md(_said)
    return


if __name__ == "__main__":
    app.run()
