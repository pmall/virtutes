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
    notebooks/<book>/                a book: how it is made, and the place where it is worked on
    library/<book>/                  a finished book, on its way to or from the storage
```

## The folders of a book

A book has the same folder name everywhere: `<work number>_<Work>_<slot>_<editor or place>_<year>`, for example `5_Mattioli_original_Discorsi_1573`. A book that fills two slots names both (`original-english`).

```
notebooks/<book>/
    notebook.py              every step, from the scans to the library
    sources.csv              the scans: name, size, checksum, address
    sample.md5               before the book is finished: the checksum of the text of the sample pages
    checksums.md5            every file put in the library for this book, with its checksum
    work/                    everything in progress, not in git
        source/                  the scans, as the holding library delivered them
        pages/                   the page images without loss, large; made again when needed
        eynollah/, kraken/       what the tools wrote: the layout and the reading of each page
        viewer/                  index.html and the reduced page images
        text.jsonl, text.txt     the final file, and the same text for reading
```

**One rule: a book is worked on in its `work/` folder, and only finished things enter `library/`.** The last step of the notebook puts them there ([`tools/library.py`](../tools/library.py)): packed, checksummed, in a folder named by the date, which never changes. A correction makes another version beside it. What such a folder holds: [`library/README.txt`](../library/README.txt).

`library/` is a passage between this folder and the storage, not a complete copy: a book that is stored can be deleted from it, and brought back to be worked on again. The procedure, both ways: [`skills/read-book/SKILL.md`](../skills/read-book/SKILL.md).

A page is named after its image in the source: `p0134` is image 134 of the book's archive or page 134 of its PDF. It is not the printed page number. A book in several files gives each its own prefix.

## What is in git and what is not

**In git:** the documents, the tools, the tables of `catalogue/`, and all of `notebooks/` but the `work/` folders. So git knows every file of the library by its checksum, without holding it: `uv run tools/library.py check` compares.

**Not in git:** the `work/` folders, `library/` (but its `README.txt`), the model files and the article PDFs. The scans are fetched again from the storage, or from the addresses of `sources.csv`, and checked; the rest is made again by the notebook.

## The list of source files

`sources.csv` has one row per file of `source/` the book works from: `file,bytes,md5,address`. It is written by the download tools once a file is verified against what its library publishes ([`tools/sources.py`](../tools/sources.py)). A file obtained another way gets its row by hand, after the same verification. `source/` is only ever read.
