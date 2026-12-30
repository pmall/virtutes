#!/usr/bin/env python3
"""Where the files of a book are (docs/Folder_structure.md). Every tool asks here (standard library only).

A book is named by its folder: 1_Theophrastus_original-english_Hort_1916.

    from places import notebook_dir, source_dir, work_dir, output_dir, stop_if_frozen
    notebook_dir(book)         notebooks/<book>/          the notebook and its lists, in git
    source_dir(book)           library/<book>/source/     the scans, as the library delivered them
    work_dir(book)             .work/<book>/              what the tools make on the way
    output_dir(book, pages)    demos/<book>/ when pages names some pages,
                               library/<book>/ when it is None (the whole book)

A book is frozen once library/<book>/ORIGIN.txt exists (tools/freeze.py writes it). Nothing in
its library folder may change after that: output_dir() and stop_if_frozen() stop the script.

Not a command.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "ORIGIN.txt"


def name(book):
    """The name of a book, from its name or from a path to one of its folders."""
    return Path(book).name


def notebook_dir(book):
    return ROOT / "notebooks" / name(book)


def library_dir(book):
    return ROOT / "library" / name(book)


def source_dir(book):
    return library_dir(book) / "source"


def work_dir(book):
    return ROOT / ".work" / name(book)


def stop_if_frozen(book):
    if (library_dir(book) / ORIGIN).exists():
        sys.exit(f"library/{name(book)} is frozen (it holds {ORIGIN}): nothing in it may change")


def output_dir(book, pages=None):
    if pages is not None:
        return ROOT / "demos" / name(book)
    stop_if_frozen(book)
    return library_dir(book)
