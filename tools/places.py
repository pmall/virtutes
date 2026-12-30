#!/usr/bin/env python3
"""Where the files of a book are (docs/Folder_structure.md). Every tool asks here (standard library only).

A book is named by its folder: 1_Theophrastus_original-english_Hort_1916.

    from places import notebook_dir, work_dir, source_dir, library_dir
    notebook_dir(book)    notebooks/<book>/               the notebook and its lists, in git
    work_dir(book)        notebooks/<book>/work/          everything in progress, not in git
    source_dir(book)      notebooks/<book>/work/source/   the scans, as they were delivered
    library_dir(book)     library/<book>/                 the finished book; only tools/library.py writes there

Not a command.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def notebook_dir(book):
    return ROOT / "notebooks" / book


def work_dir(book):
    return notebook_dir(book) / "work"


def source_dir(book):
    return work_dir(book) / "source"


def library_dir(book):
    return ROOT / "library" / book
