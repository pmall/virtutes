# Folder structure

## The workspace

One self-contained folder for all works. It is a git repository. Every path in the documents and the tools is relative to it, so it can be moved or cloned anywhere.

```
<workspace>/
    README.md                        what this is, and the index of the documents
    docs/                            the project explained: its aim, its methods, its structure
    AGENTS.md, skills/               how AI assistants must work here: the rules, and one skill per task
    .claude/skills/                  links to skills/, so that Claude finds the skills
    WIP.md                           what remains to do, in order
    tools/                           scripts shared by all works; the notebooks call them
    pyproject.toml, uv.lock          the Python version and packages, exact versions
    models.csv                       the model files the tools use: address, size, checksum
    models/                          those files, fetched by tools/models.py
    catalogue/                       the 5 catalogue spreadsheets (copies) + catalogue_rows.csv
    references/                      articles the project relies on (README.md lists them)
    works/
        Pilot_works_all_versions.csv     the edition map: every known version of the pilot works
        Pilot_selected_versions.csv      the selection: one row per work and slot
        <version folder>/                one folder per chosen version
```

## One folder per chosen version

Name: `<work number>_<Work>_<slot>_<editor or place>_<year>`, for example `5_Mattioli_original_Discorsi_1568`. A book that fills two slots names both (`original-english`).

```
<version folder>/
    notebook.py              the book's notebook: every step, from the download to the viewer
    metadata/
        sources.csv          the source files: name, size, checksum, address
        final.md5            the checksum of the final file
    source/                  what the library delivered, unchanged
    work/                    what the tools make on the way
        pages/<page>.png         the page images, as the library delivered them
        eynollah/<page>.xml      eynollah's layout (PAGE XML)
        kraken_in/<page>.xml     the same, adapted for Kraken
        kraken/<page>.xml        Kraken's reading (ALTO)
    final/lines.jsonl        the final file: one row per line of text or block without text
    viewer/                  the viewer: index.html and the reduced page images
```

A page is named after its image in the source: `p0134` is image 134 of the book's archive or page 134 of its PDF. It is not the printed page number. A book in several files gives each its own prefix.

## What is in git and what is not

**In git:** the documents, the tools, the tables of `works/`, and for each version its notebook and its `metadata/` folder, and, for a book downloaded page by page, the list of its pages with their addresses and checksums (`source/*_pages.csv`).

**Not in git:** everything else in a version folder (`source/`, with the records the libraries give with a download, which the download tools fetch again; `work/`, `final/`, `viewer/`), the model files and the article PDFs. The source files are fetched again from the addresses of `metadata/sources.csv` and checked against its checksums; the rest is made again by the notebook. The files stay in the version folder on the computer that made them.

## The list of source files

`metadata/sources.csv` has one row per file of `source/` the version works from: `file,bytes,md5,address`. It is written by the download tools once a file is verified against what its library publishes ([`tools/sources.py`](../tools/sources.py)). A file obtained another way gets its row by hand, after the same verification. `source/` is only ever read.
