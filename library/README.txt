VIRTUTES HERBARUM - THE LIBRARY

Old books on medicinal plants: for each one, the scans of its pages, its text, and a
viewer that shows the two side by side. UCLy, research unit CONFLUENCE.


WHAT IS HERE

One folder per book, named <work number>_<Work>_<slot>_<editor or place>_<year>. The slot
says which version it is: original language, English or French.

    <book>/
        sources.zip         the scans, as the library that holds the book delivered them
        checksums.md5       the checksum of every file, to know whether a copy is intact
        <date>/             the book as finished that day; take the latest
            viewer.zip      the book to read: each page beside its text
            text.txt        the text alone, to read or search
            text.jsonl      the same text as data: one row per line, with its page and its place
            reading.zip     not for readers: the raw output of the reading programs, from which
                            text.jsonl is made; to correct the book without reading it again
            ORIGIN.txt      where the scans come from, and the exact programs that made the book

A dated folder never changes: a correction makes a new one. A book without a dated folder is
not finished.


TO READ A BOOK

1. Download viewer.zip from the latest dated folder.
2. Unpack it. Do not open it from inside the zip: the pages would not show.
3. Open index.html in the folder it gives. No internet, nothing to install.


TO CHECK A COPY

In the folder of the book:    md5sum -c checksums.md5
Every line must say OK. (Linux; on Windows, in Git Bash or WSL.) If only some of the files
were copied, add --ignore-missing.


TO ADD OR CORRECT A BOOK

Nothing is written here by hand. Books are made in the project folder,
https://github.com/pmall/virtutes, and copied here once finished. The procedure is
skills/read-book/SKILL.md in that folder.
