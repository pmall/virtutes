# From the scans of a book to its viewer

How the scans of a chosen version become text that keeps its place on the page images, and a viewer where a person checks it. Which versions are chosen, and what makes scans good enough: [`Version_selection_method.md`](Version_selection_method.md). Where the files are: [`Folder_structure.md`](Folder_structure.md).

## The aim

For each book: its page images, and one file that gives its text line by line, each line with its page, its place on the image and the kind of block it belongs to (main text, margin note, running head…). A viewer shows the image and the text side by side: the page as it is in the book, every block framed and named, every printed line boxed where it stands, the main text clean.

## The steps

One notebook per book does everything in order (a marimo notebook: a notebook kept as a plain Python file).

| Step | What it does | What it gives |
|---|---|---|
| 1 | Check the scans, already downloaded, against their recorded checksums, and take out the page images | One image per page |
| 2 | **Layout.** Eynollah finds the blocks of each page, their kind, their lines and the reading order | One PAGE XML file per page |
| 3 | **Adapting for Kraken.** The same for every book; nothing but what Kraken needs to read the file | One adapted PAGE XML file per page |
| 4 | **Reading.** Kraken reads each line | One ALTO file per page |
| 5 | **The book's own step.** From Kraken's ALTO to the final file: the fixes proper to this book, and the kinds of block and line named with SegmOnto | The final file |
| 6 | **Viewer**, made from the final file and the page images | A web page opened in a browser |
| 7 | **The end**, once a person has judged the whole book good: everything is packed with its checksums | A version of the book in `library/` ([`library/README.txt`](../library/README.txt)) |

Every printed book goes through all these steps: the text a library gives with its scans is not used ([`Version_selection_method.md`](Version_selection_method.md), rule 2). **A manuscript** has its lines found and read by Kraken alone, with its author's line finder Orli, in place of steps 2 to 4.

PAGE XML and ALTO are the two usual formats for the text of a page with its places on the image. SegmOnto is a shared list of names for the parts of a page.

## The rules

- **Adjust as little as possible.** No rule fits every book, so no attempt is made to mend every fault for all books at once.
- **Only step 3 is the same for every book**, and it holds nothing but what Kraken needs. Every fix and every naming is done in step 5, which is by definition proper to its book: it is written for that book, in that book's notebook, and no general form is sought for it.
- **One final file, in the same format for any book.** Every book ends in this one format, and the viewer and the later steps know no other.
- **Git holds the notebook, not what it makes.** The notebook makes everything again from the source files. For the sample pages, only the final file has its checksum recorded; for a finished book, every file has.
- **For a printed book, eynollah always finds the layout; the reading model fits the book's language and script.** The model pinned in [`models.csv`](../models.csv) is not the only possible one: another (for Greek, for instance) is first tried on a few pages and judged in the viewer before a whole book is read with it.
- **Large initials are left alone.** Eynollah makes a large initial a block of its own, so the line beside it starts without its first letter. This is not an error to mend.
- **The viewer is the evaluation.** A person looking at the page and the text decides whether a reading is good. A transcription written by an AI is not accurate enough to judge by.

## What step 3 does

Eynollah's file is kept untouched; the changes are made in a copy ([`tools/page_for_kraken.py`](../tools/page_for_kraken.py)).

1. The image is named by the path given to the tool.
2. A point of an outline that lies on the very edge of the image is brought one pixel inside: Kraken reads a line with such a point as nothing.
3. The blocks are put in the order of eynollah's reading order: Kraken keeps the order of the file, not the list eynollah gives.
4. Each line gets a baseline: eynollah draws a line as an outline only, and Kraken drops a line without a baseline. The baseline added is a straight stroke along the lower part of the outline.

## The final file

One file per book, `text.jsonl`: plain text, one row per line of text, in reading order ([`tools/final_file.py`](../tools/final_file.py) reads and writes it). A block without text (a figure, a printed rule) has one row, after the text of its page, with `line` and `text` empty. Each row is written with these fields, in this order:

| Field | Content |
|---|---|
| `page` | The name of the page image, without its ending |
| `block` | The number of the block on its page, from 1, in reading order |
| `zone` | The kind of the block, a SegmOnto zone: `MainZone`, `MarginTextZone`, `RunningTitleZone`, `NumberingZone`, `DropCapitalZone`, `GraphicZone`, `QuireMarksZone`, `TitlePageZone`, `TableZone`… |
| `line` | The kind of the line, a SegmOnto line: `DefaultLine`, `HeadingLine`, `DropCapitalLine`, `InterlinearLine`… |
| `box` | The place of the line on the page image (of the block, for a block without text): left, top, width, height, in pixels |
| `text` | The text of the line |
| `from` | The identifiers of the line or lines (or of the block) it comes from in the tool's file |

The file holds no date, no path and no identifier of a run, so that the same content always gives the same file and the same checksum. The outline of each line and the place of each letter are not copied into it: they stay in the tool's file, found again through `from`.

Beside it, `text.txt` holds the same text for reading, page by page, without the places. It is made from the final file and never read by a tool.

The work that follows, in another repository, takes `text.jsonl` and nothing else: its fields do not change without need.

## The tools

| Tool | For | Version | Where |
|---|---|---|---|
| Eynollah | Layout of printed books | 0.10.1 | https://github.com/qurator-spk/eynollah |
| Kraken | Reading the lines; lines of manuscripts | 7.1.1 | https://kraken.re |
| SegmOnto | Names of blocks and lines | 0.9 | https://segmonto.github.io/ |
| marimo | The notebooks | | https://marimo.io |

The exact versions of the programs are in [`pyproject.toml`](../pyproject.toml) and `uv.lock`; the model files they use are pinned in [`models.csv`](../models.csv) with their address and checksum. Eynollah and Kraken run in the same Python environment, with or without a graphics card.

## What is known of the tools

Seen on sample pages of eight printed books, from 1497 to 1916, by comparing Kraken reading eynollah's lines with Kraken finding the lines itself.

- **Eynollah helps where the layout is the difficulty.** Margin notes become blocks of their own, and no line of the main text is glued to one; two columns are told apart, also for notes in two columns at the foot of a page.
- **On a plain page it brings nothing, and sometimes a fault of its own**:
  - a printed line cut in two at the wide space after a full stop (the pieces stay in order);
  - on a small page, a few neighbouring lines swapped, or two lines drawn as one;
  - the pieces of a chapter opening out of order, around a large initial.
- **Eynollah does not tell everything apart.** It has one kind, "heading", for running heads and chapter headings, and no kind for page numbers or footnotes, which come out as ordinary paragraphs; the rule printed above the footnotes is found as a separator. Pieces of a woodcut are sometimes read as text.
- **Both tools give the same result at every run on the same computer**: eynollah the same layout (checked on one page), Kraken the same reading (checked on two). Only the dates and the identifiers of the run change in their files: Kraken's ALTO holds a random identifier of the run, eynollah's PAGE XML the time it was made. Given paths relative to the workspace folder, the files hold no path of the computer.

## Reading a whole book

A whole book is read on a graphics card: without one, a page takes one to three and a half minutes, and a book up to two days.

- **The packages differ there.** Here `pyproject.toml` leaves out what only a graphics card uses. A machine with one needs `onnxruntime-gpu` in place of `onnxruntime`, the NVIDIA libraries eynollah asks for, the build of `torch` for the card; and `tools/read_pages.py` must name the card to Kraken.
- **Only `work/` travels.** The scans go there, by their addresses or from the storage; `work/` comes back without `pages/`, whose images are large and no longer needed. The book is then judged, corrected and finished on any computer.

Proposal, not tried: Modal, or the university's server. First the five pages of a small book, to compare its text with the one made here and to measure the time and the cost.

## What is not settled

- Which reading model is best for each language and type. The pinned one has not been judged on Greek (Hort, Wellmann), on the Latin of 1582, on Old French, or on the French and Italian of the 16th and 17th centuries. For Greek, a specialised model is to be compared on the same pages.
- The names of blocks and lines are a default, the same in every notebook. A printed rule is called `CustomZone:separator`, for want of a SegmOnto name. Figures and rules come after the text of their page: their place in the reading order is the book's own step.
- Wished for by the project lead: the final file as ALTO with the SegmOnto names, one file per page; each figure cut out and shown on the text side of the viewer.
- The end of a book, and taking it up again, have been tried on a made-up book of one page only.
- Whether a notebook gives the same final file on another computer, which the checksum supposes: not tried.
- Orli (DOI 10.5281/zenodo.20558179, Apache 2.0) has not been tried, and no manuscript has been read.
- Whether Kraken reads eynollah's lines better as boxes, without the added baseline: not tried.
