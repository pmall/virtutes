#!/usr/bin/env python3
"""Make the page that opens a shelf of books: library/index.html or demos/index.html (standard library only).

Usage, from the workspace folder:
    uv run tools/index_page.py

library/ is what is put on the university's server: its index.html lists the frozen books
(tools/freeze.py), each with links to its viewer and its text. demos/index.html does the same
for the demonstrations. The links are relative, so the page works from any place, on a server
or by a double click. tools/freeze.py makes the first again, and tools/viewer.py the second,
each time a book is added.

The title of a book is that of its viewer, which the book's notebook gives.
"""
import html, re, sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from places import ORIGIN, ROOT

SHELVES = {
    "library": ("Virtutes Herbarum: the books", "Each book with its page images and its text side by side."),
    "demos": ("Virtutes Herbarum: demonstrations", "A few pages of each book, to judge the reading. Not final."),
}
PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
body { margin:0 auto; max-width:46rem; padding:2.5rem 1.25rem; font:17px/1.5 Georgia, "Times New Roman", serif; color:#222; background:#fbfaf7; }
h1 { font-size:1.5rem; margin:0 0 .25rem; }
p { color:#6b6b6b; margin:0 0 1.5rem; }
ul { list-style:none; margin:0; padding:0; }
li { border-top:1px solid #ddd; padding:.75rem 0; }
li > a { font-size:1.1rem; }
small { display:block; font:14px system-ui, sans-serif; }
a { color:#1f4e9c; }
</style></head>
<body>
<h1>__TITLE__</h1>
<p>__TEXT__</p>
<ul>
__BOOKS__
</ul>
</body></html>
"""


def make_index(shelf):
    """Write <shelf>/index.html, shelf being "library" or "demos"; return its path."""
    folder = ROOT / shelf
    title, text = SHELVES[shelf]
    items = []
    for viewer in sorted(folder.glob("*/viewer/index.html")):
        book = viewer.parents[1]
        if shelf == "library" and not (book / ORIGIN).exists():
            continue
        found = re.search(r"<title>(.*?)</title>", viewer.read_text(encoding="utf-8"), re.S)
        name = found.group(1) if found else html.escape(book.name)   # already escaped in the viewer
        at = quote(book.name)
        items.append(f'<li><a href="{at}/viewer/index.html">{name}</a>'
                     f'<small>Text: <a href="{at}/text.txt">to read</a>, <a href="{at}/text.jsonl">as data</a></small></li>')
    folder.mkdir(exist_ok=True)
    index = folder / "index.html"
    index.write_text(PAGE.replace("__TITLE__", html.escape(title)).replace("__TEXT__", html.escape(text))
                     .replace("__BOOKS__", "\n".join(items) or "<li>No book yet.</li>"), encoding="utf-8")
    return index


if __name__ == "__main__":
    for shelf in SHELVES:
        print(make_index(shelf).relative_to(ROOT))
