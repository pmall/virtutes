#!/usr/bin/env python3
"""The source files of a book: its list, and the one way to get them (standard library only).

Each book has notebooks/<book>/sources.csv, kept in git: one row per file of
library/<book>/source/ that the book works from, with its size, its checksum (md5) and the address it can be
fetched from. Columns: file, bytes, md5, address. The libraries' own records (*.json), which the
download tools fetch again, and the page lists (*_pages.csv), which are in git themselves,
are not listed.

The list is written by the download tools, once a file is verified against what its
library publishes (add(), below). A file obtained another way gets its row by hand, after
the same verification.

A notebook gets every file of source/ it opens through require(), before doing anything
else. The file must be in the list, be present in source/, and have the listed checksum.
Otherwise the notebook stops and gives the address of the file.

In a notebook:
    from sources import require
    (scans,) = require(BOOK, ["bsb10300968_jpg.zip"])   # BOOK: the name of the book's folder
    scans.path   the file          scans.name   its name          scans.md5   its checksum

Not a command.
"""
import csv, hashlib, sys
from collections import namedtuple
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from places import name as book_name, notebook_dir, source_dir

COLUMNS = ["file", "bytes", "md5", "address"]
LIST = "sources.csv"

Source = namedtuple("Source", "name path md5")


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def listed(book):
    """The rows of a book's sources list, by file name (empty if there is no list)."""
    path = notebook_dir(book) / LIST
    if not path.exists():
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {row["file"]: row for row in csv.DictReader(f)}


def add(book, name, size, md5sum, address):
    """Put one verified file in a book's sources list, replacing its row if it has one."""
    rows = listed(book)
    rows[name] = {"file": name, "bytes": size, "md5": md5sum, "address": address}
    path = notebook_dir(book) / LIST
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows.values())


def problem(book, name, rows):
    """Why this file cannot be used, or None if it is exactly the listed one."""
    if name not in rows:
        return f"{name}: not in notebooks/{book_name(book)}/{LIST}"
    path = source_dir(book) / name
    if not path.is_file():
        return (f"{name}: missing from library/{book_name(book)}/source/ "
                f"(address: {rows[name]['address']})")
    found = md5(path)
    if found != rows[name]["md5"]:
        return (f"{name}: not the checksum of {LIST} "
                f"(listed {rows[name]['md5']}, found {found})")
    return None


def require(book, names):
    """Return one Source per name, in order; stop the script if any is not the listed file."""
    rows = listed(book)
    problems = [p for p in (problem(book, name, rows) for name in names) if p]
    if problems:
        sys.exit("\n".join(["source files not as listed:"] + [f"  {p}" for p in problems]))
    return [Source(name, source_dir(book) / name, rows[name]["md5"]) for name in names]


