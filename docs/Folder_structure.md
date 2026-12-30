# Folder structure

## The workspace

One self-contained folder for all books. It is a git repository. Every path in the documents and the tools is relative to it, so it can be moved or cloned anywhere.

```
<workspace>/
    README.md                        what this is, and the index of the documents
    docs/                            the project explained: its aim, its methods, its structure
    AGENTS.md, skills/               how AI assistants must work here: the rules, and one skill per task
    .claude/skills/                  links to skills/, so that Claude finds the skills
    tools/                           scripts shared by all books; the notebooks call them
    pyproject.toml, uv.lock          the Python version and packages, exact versions
    models.csv                       the model files the tools use: address, size, checksum
    models/                          those files, fetched by tools/models.py
    catalogue/                       the 5 catalogue spreadsheets (copies) + catalogue_rows.csv
        Pilot_works_all_versions.csv     the edition map: every known version of the pilot works
        Pilot_selected_versions.csv      the selection: one row per work and slot
    references/                      articles the project relies on (README.md lists them)
    notebooks/<book>/                how each book is made
    library/<book>/                  the books: what is kept on the university's storage
    demos/<book>/                    a few pages of a book, to judge its reading
```

## The folders of a book

A book has the same folder name everywhere: `<work number>_<Work>_<slot>_<editor or place>_<year>`, for example `5_Mattioli_original_Discorsi_1573`. A book that fills two slots names both (`original-english`).

```
notebooks/<book>/
    notebook.py              every step, from the scans to the viewer
    sources.csv              the scans: name, size, checksum, address
    demo.md5                 the checksum of the final file of the demonstration
    checksums.md5            once the book is frozen: every file of library/<book>/, with its checksum
library/<book>/          while the book is worked on
    source/                  the scans, as the holding library delivered them
    viewer/                  index.html and the reduced page images
    text.jsonl               the final file: one row per line of text or block without text
    text.txt                 the same text, for reading
library/<book>/          once the book is frozen
    sources.zip              source/, packed
    viewer.zip               viewer/, packed
    text.jsonl, text.txt
    checksums.md5            the same list as in notebooks/<book>/
    ORIGIN.txt               the repository and the commit the book was made with
demos/
    index.html               the page that lists the demonstrations
    <book>/                  viewer/, text.jsonl and text.txt, for a few pages
```

A notebook that reads some pages (`PAGES`) writes to `demos/`; one that reads the whole book (`PAGES = None`) writes to `library/`.

The tools also need files on the way: the page images without loss, eynollah's layout and Kraken's reading. They are in `.work/<book>/`, on the computer that does the work only. They are never kept with the book, and are deleted when it is frozen.

A page is named after its image in the source: `p0134` is image 134 of the book's archive or page 134 of its PDF. It is not the printed page number. A book in several files gives each its own prefix.

## A finished book

When a whole book is judged good, [`tools/freeze.py`](../tools/freeze.py) makes it final: it packs the scans and the viewer, writes the checksum of every file, and `ORIGIN.txt`, which names the exact version of the notebook and tools. From then on the tools refuse to change the folder.

These six files are complete by themselves. They are made for plain storage that a few people can reach: nothing is shown online. To read a book, download `viewer.zip`, unpack it and open `index.html` in the folder it gives; nothing to install, no internet. To check a copy: `md5sum -c checksums.md5`.

The list of checksums is in two places on purpose: in git, as the record of what was produced; with the book, so that whoever holds a copy can check it.

## What is in git and what is not

**In git:** the documents, the tools, the tables of `catalogue/`, and all of `notebooks/`, with, for a book downloaded page by page, the list of its pages with their addresses and checksums (`<id>_pages.csv`).

**Not in git:** `library/`, `demos/`, `.work/`, the model files and the article PDFs. The scans are fetched again from the addresses of `sources.csv` and checked against its checksums; the rest is made again by the notebook.

## The list of source files

`sources.csv` has one row per file of `source/` the book works from: `file,bytes,md5,address`. It is written by the download tools once a file is verified against what its library publishes ([`tools/sources.py`](../tools/sources.py)). A file obtained another way gets its row by hand, after the same verification. `source/` is only ever read.
