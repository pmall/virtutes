VIRTUTES HERBARUM - THE LIBRARY

Old books on medicinal plants: for each one, the scans of its pages, its text, and a
viewer that shows the two side by side. UCLy, research unit CONFLUENCE.


WHAT IS HERE

One folder per book, named <work number>_<Work>_<slot>_<editor or place>_<year>. The slot
says which version it is: original language, English or French. In each folder, six files:

    viewer.zip      the book to read: each page beside its text
    text.txt        the text alone, to read or search
    text.jsonl      the same text as data: one row per line, with its page and its place
    sources.zip     the scans, as the library that holds the book delivered them
    checksums.md5   the checksum of each file, to know whether a copy is intact
    ORIGIN.txt      the exact version of the programs that made the book

A finished book never changes. A folder without ORIGIN.txt is not finished.


TO READ A BOOK

1. Download viewer.zip.
2. Unpack it. Do not open it from inside the zip: the pages would not show.
3. Open index.html in the folder it gives. No internet, nothing to install.


TO CHECK A COPY

In the folder of the book:    md5sum -c checksums.md5
Every line must say OK. (Linux; on Windows, in Git Bash or WSL.)


TO ADD A BOOK

From the project folder (https://github.com/pmall/virtutes), once the whole book has been
read and judged good in its viewer:

1. Commit and push its notebook, with PAGES = None.
2. uv run tools/freeze.py <book>
   It makes the six files, and removes the unpacked scans, the viewer folder and the work files.
3. Commit and push notebooks/<book>/checksums.md5, the same list, kept as a record.
4. Copy library/<book>/ to the storage, with this file if it has changed.
5. Check the copy, as above. If the storage cannot run the command, copy the folder back
   from it to an empty place and check that.
6. Only after that, and only if the zips are kept in two places, delete sources.zip and
   viewer.zip from the working computer. The four small files stay there: the text for the
   database, and ORIGIN.txt, which marks the book as finished.

To correct a finished book: the opening comment of tools/freeze.py.
