# From the scans of a book to its viewer

How the scans of a chosen version become text that keeps its place on the page images, and a viewer where a person checks it. Which versions are chosen, and what makes scans or a library's text good enough: [`Version_selection_method.md`](Version_selection_method.md). Where the files are: [`Folder_structure.md`](Folder_structure.md).

## The aim

For each book: its page images, and one file that gives its text line by line, each line with its page, its place on the image and the kind of block it belongs to (main text, margin note, running head…). A viewer shows the image and the text side by side: the page as it is in the book, every printed line boxed where it stands, the main text clean.

## The steps

One notebook per book does everything in order (a marimo notebook: a notebook kept as a plain Python file).

| Step | What it does | What it gives |
|---|---|---|
| 1 | Download the source files from the library and check them against their recorded checksums | The scans, and the library's text if it comes with one |
| 2 | **Layout.** Eynollah finds the blocks of each page, their kind, their lines and the reading order | One PAGE XML file per page |
| 3 | **Adapting for Kraken.** The same for every book; nothing but what Kraken needs to read the file | One adapted PAGE XML file per page |
| 4 | **Reading.** Kraken reads each line | One ALTO file per page |
| 5 | **The book's own step.** From Kraken's ALTO, or from the library's text, to the final file: the fixes proper to this book, and the kinds of block and line named with SegmOnto | The final file |
| 6 | **Viewer**, made from the final file and the page images | A web page opened in a browser |

Two other ways into step 5:

- **A book whose scans come with a good text placed on them** (ALTO, hOCR, DjVu XML or another format from the library) skips steps 2 to 4. The kinds of its blocks and lines are those the library gives, renamed with SegmOnto; none is guessed (see "The library's names of blocks and lines" below).
- **A manuscript** has its lines found and read by Kraken alone, with its author's line finder Orli, in place of steps 2 to 4.

PAGE XML and ALTO are the two usual formats for the text of a page with its places on the image. SegmOnto is a shared list of names for the parts of a page.

## The rules

- **Adjust as little as possible.** No rule fits every book, so no attempt is made to mend every fault for all books at once.
- **Only step 3 is the same for every book**, and it holds nothing but what Kraken needs. Every fix and every naming is done in step 5, which is by definition proper to its book: it is written for that book, in that book's notebook, and no general form is sought for it.
- **One final file, in the same format for any book.** This is where all the ways meet: whatever the library delivered, every book ends in this one format, and the viewer and the later steps know no other.
- **Git holds the notebook, not what it makes.** The notebook makes everything again from the source files. Of the files produced, only the final file has its checksum recorded.
- **For a printed book read on our side, eynollah always finds the layout; the reading model fits the book's language and script.** The model pinned in [`models.csv`](../models.csv) is not the only possible one: another (for Greek, for instance) is first tried on a few pages and judged in the viewer before a whole book is read with it.
- **Large initials are left alone.** Eynollah makes a large initial a block of its own, so the line beside it starts without its first letter. This is not an error to mend.
- **The viewer is the evaluation.** A person looking at the page and the text decides whether a reading is good. A transcription written by an AI is not accurate enough to judge by.

## What step 3 does

Eynollah's file is kept untouched; the changes are made in a copy ([`tools/page_for_kraken.py`](../tools/page_for_kraken.py)).

1. The image is named by the path given to the tool.
2. A point of an outline that lies on the very edge of the image is brought one pixel inside: Kraken reads a line with such a point as nothing.
3. The blocks are put in the order of eynollah's reading order: Kraken keeps the order of the file, not the list eynollah gives.
4. Each line gets a baseline: eynollah draws a line as an outline only, and Kraken drops a line without a baseline. The baseline added is a straight stroke along the lower part of the outline.

## The final file

One file per book, `final/lines.jsonl`: plain text, one row per line of text, in reading order ([`tools/final_file.py`](../tools/final_file.py) reads and writes it). Each row is written with these fields, in this order:

| Field | Content |
|---|---|
| `page` | The name of the page image, without its ending |
| `block` | The number of the block on its page, from 1, in reading order |
| `zone` | The kind of the block, a SegmOnto zone: `MainZone`, `MarginTextZone`, `RunningTitleZone`, `NumberingZone`, `DropCapitalZone`, `GraphicZone`, `QuireMarksZone`, `TitlePageZone`, `TableZone`… |
| `line` | The kind of the line, a SegmOnto line: `DefaultLine`, `HeadingLine`, `DropCapitalLine`, `InterlinearLine`… |
| `box` | The place of the line on the page image: left, top, width, height, in pixels |
| `text` | The text of the line |
| `from` | The identifiers of the line or lines it comes from in the tool's or the library's file |

The file holds no date, no path and no identifier of a run, so that the same content always gives the same file and the same checksum. The outline of each line and the place of each letter are not copied into it: they stay in the tool's file, found again through `from`.

## The library's names of blocks and lines

A book read by its library comes with the file its OCR wrote, which names the parts of the page. That file is downloaded and checked like the scans, and step 5 takes from it every line, its place, its text and its kind. Only the name of the kind is changed, into SegmOnto, by one table, the same for every book ([`tools/library_layout.py`](../tools/library_layout.py)). Where the library gives no kind, the line is main text, and nothing more is guessed. A kind not in the table stops the notebook until it is added.

Internet Archive gives two such files, according to the OCR that read the item:

| The library's file | The library's name | Zone | Line |
|---|---|---|---|
| ABBYY FineReader (`_abbyy.gz`) | Text block, no role given (older files) | `MainZone` | `DefaultLine` |
| | paragraph "text" | `MainZone` | `DefaultLine` |
| | paragraph "heading" | `MainZone` | `HeadingLine` |
| | paragraph "rt" (running title) | `RunningTitleZone` | `DefaultLine` |
| | paragraph "footnote" | `MarginTextZone:note` | `DefaultLine` |
| | paragraph "pictureCaption" | `GraphicZone` | `HeadingLine` |
| | paragraph "tableCaption" | `TableZone` | `HeadingLine` |
| | paragraph "contents" | `CustomZone:contents` | `DefaultLine` |
| | paragraph "other" | `CustomZone:other` | `DefaultLine` |
| | Table block | `TableZone` | `DefaultLine` |
| | drop capital (first letters of a paragraph) | `DropCapitalZone` | `DropCapitalLine` |
| Tesseract (`_hocr.html`) | `ocr_line` | `MainZone` | `DefaultLine` |
| | `ocr_header` | `MainZone` | `HeadingLine` |
| | `ocr_caption` | `GraphicZone` | `HeadingLine` |
| | `ocr_textfloat` (text outside the flow of the page) | `CustomZone:textfloat` | `DefaultLine` |

The SegmOnto guidelines decide the doubtful cases: a caption is part of its figure's zone and its line is a heading line; a footnote is text in a margin, the lower one; a table of contents is in most cases not a table; a kind SegmOnto has no name for is a `CustomZone` with the library's name as subtype. A block of the final file is the library's block, cut in two where the zone changes inside it. Pictures and separators hold no text and give no row. An item that has both files is taken from ABBYY's: its hOCR is made from it and names nothing. A library that serves its book page by page by IIIF gives one hOCR file per page (the Bayerische Staatsbibliothek); its lines take the same table, and those seen so far name nothing but the line, so all is main text.

## The tools

| Tool | For | Version | Where |
|---|---|---|---|
| Eynollah | Layout of printed books | 0.10.1 | https://github.com/qurator-spk/eynollah |
| Kraken | Reading the lines; lines of manuscripts | 7.1.1 | https://kraken.re |
| SegmOnto | Names of blocks and lines | 0.9 | https://segmonto.github.io/ |
| marimo | The notebooks | | https://marimo.io |

The exact versions of the programs are in [`pyproject.toml`](../pyproject.toml) and `uv.lock`; the model files they use are pinned in [`models.csv`](../models.csv) with their address and checksum. Eynollah and Kraken run in the same Python environment and on a laptop without a graphics card: about 20 seconds a page for the layout, one to three minutes for the reading.

## What is known of the tools

Seen on sample pages of eight printed books, from 1497 to 1916, by comparing Kraken reading eynollah's lines with Kraken finding the lines itself.

- **Eynollah helps where the layout is the difficulty.** Margin notes become blocks of their own, and no line of the main text is glued to one; two columns are told apart, also for notes in two columns at the foot of a page.
- **On a plain page it brings nothing, and sometimes a fault of its own**:
  - a printed line cut in two at the wide space after a full stop (the pieces stay in order);
  - on a small page, a few neighbouring lines swapped, or two lines drawn as one;
  - the pieces of a chapter opening out of order, around a large initial.
- **Eynollah does not tell everything apart.** It has one kind, "heading", for running heads and chapter headings, and no kind for page numbers or footnotes, which come out as ordinary paragraphs; the rule printed above the footnotes is found as a separator. Pieces of a woodcut are sometimes read as text.
- **Both tools give the same result at every run on the same computer**: eynollah the same layout (checked on one page), Kraken the same reading (checked on two). Only the dates and the identifiers of the run change in their files: Kraken's ALTO holds a random identifier of the run, eynollah's PAGE XML the time it was made. Given paths relative to the workspace folder, the files hold no path of the computer.

## What is not settled

- Whether a notebook gives the same final file on another computer, which the checksum supposes: not tried.
- Whether the tools' own files are kept once the final file is made: Kraken's ALTO is heavy (about 3 MB for a dense page), and it is needed again only to find the outline of a line or to give the standard file to others.
- Orli has not been tried, and no manuscript has been read.
- Whether Kraken reads eynollah's lines better as boxes, without the added baseline: not tried.
