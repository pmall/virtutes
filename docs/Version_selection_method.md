# Selecting the versions of a work

Applies to every work of the catalogue.

**Starting point:** the map of all known versions of the work ([`Edition_mapping_method.md`](Edition_mapping_method.md)).
**Result:** for each work, the versions to download, each of which will end as scans with their text placed on them ([`Scan_to_viewer_flow.md`](Scan_to_viewer_flow.md)).

## The rules

1. **For each work, choose up to 3 versions:** original language, English, French.

2. **Every version ends as scans with its text placed on them.** A text typed by a scholarly project is not what is looked for: it is not tied to the page images. It can at most help to check a reading.

3. **A version is eligible only if:**
   - it is complete (not a selection or an abridgement);
   - its text is free of copyright;
   - a scan of it can be downloaded in full (not only viewed, lent or searched);
   - that scan is good enough (below).

4. **Among eligible versions, choose in this order:**
   - **4.1** the edition used by a benchmark study we compare with;
   - **4.2** a version whose scans come with a text placed on them by the library (ALTO, hOCR, DjVu XML or any other format that gives each line with its place), if that text is usable and good enough (below);
   - **4.3** a printed book over a handwritten manuscript;
   - **4.4** a scholarly edition over an old printing;
   - **4.5** a bilingual book;
   - **4.6** among versions still equal, the earliest edition.

5. **The way a chosen version takes** follows from rule 4.2: with a usable and good enough text from the library, that text is brought to the final file; otherwise the scans are read with eynollah and Kraken.

6. **If no version is eligible,** leave the slot empty and say why.

## What "good enough" means

The goal is the viewer: the page as a person sees it in the book, every printed line boxed where it stands, its text beside it, the main text clean. Both thresholds follow from it. They are checked on **sample pages**: five or six pages spread over the book, one for each kind of layout it has.

**The scans are good enough when:**

1. **The book is whole**: every page, in order, each one as its own image.
2. **The page is whole**: no print cut by the edge of the image or lost in the binding, and no mark laid over the text.
3. **The print is sharp enough**: the lines of the main text stand at least 35 pixels apart, from one line to the next, and a person reads the smallest print of the main text without effort. The figure is the sharpness of the least sharp scans known to give a good viewer (36 to 41 pixels, on three books); nothing less sharp was tried. It is measured by running the layout step on the sample pages.

**A library's text is usable when** (checked by script, on the whole book):

1. **It goes line by line**: each printed line with its place and its text. Words grouped by line will do; whole paragraphs without lines will not.
2. **Its places fit our images**: brought to pixels, the boxes fall on the printed lines of the images we download. The file must have been made from those very images, and give its places in pixels or in a unit that can be brought to pixels.
3. **It covers the book**: no page with print is left without text.

**A usable text is good enough when**, on the sample pages, the viewer made from it is at least as good as the viewer made by our own reading of the same pages (eynollah and Kraken). A person looks at the two side by side, for three things in this order:

1. the main text is clean: no line of it mixed with a margin note, a running head or the other column, and the lines in reading order;
2. no line of the main text is missing;
3. the words are read as well.

So a library's text is never taken on trust and never judged against a figure: the better of the two is kept.

## Applying the rules in order

**Candidates.** For each work and slot, the candidates are every version in the edition map in that language whose type is edition, translation, edition + translation or manuscript (a single manuscript, not a summary row). Facsimiles and derivatives are not candidates (a facsimile counts through the edition it reproduces).

**Procedure: best on paper first, then the next.**

1. **Rank the candidates on paper**, from the edition map and the libraries' pages, using rule 4 in order. For rule 4.2, note for each digitised copy whether the library gives a text with places, in what format and in what unit. A scholarly edition (4.4) is prepared by a named scholar with introduction, notes or critical apparatus.
2. **Check the first candidate** against rule 3: complete, free of copyright (EU: editor and translator died 70 or more years ago), downloadable in full, and its scans good enough on the sample pages. Look for its copies in the main libraries (Internet Archive, Gallica, Google Books, Bayerische Staatsbibliothek, BIU Santé, e-rara, Biodiversity Heritage Library, Wellcome, HathiTrust, and any library holding it).
3. **If it passes, it is chosen and the slot is decided.** If not, record why and check the next candidate.
4. **A candidate ranked by rule 4.2 whose text turns out not usable or not good enough** loses that advantage: it is ranked again without it.

A check that cannot be done (site blocked, server down) is retried another way (for example with a browser) or reported as open, never assumed.

**Record.** The candidates are the rows of the edition map; no separate table of candidates is kept. The selection file, `works/Pilot_selected_versions.csv`, has one row per work and slot:

```
work_no,work,slot,version,language,copy,link,image_px,line_px,library_text,way,rights,download,deciding_rule,why_not_others,note
```

| Column | Content |
|---|---|
| slot | Original, English or French |
| version | The chosen version, or empty if the slot is empty |
| copy, link | The digitised copy chosen and its address |
| image_px | Size of a page image, in pixels |
| line_px | Pixels from one line of the main text to the next, measured on the sample pages |
| library_text | The format and the unit of the text the library gives with the scans, or `none` |
| way | `library text` or `own reading` (rule 5) |
| rights | The rights on the text and on the images |
| download | Size to download |
| deciding_rule | The rule that decided |
| why_not_others | Why each better-ranked candidate was rejected, with sources |

## Presenting the result

One table, one row per work:

| Work | Original | English | French |
|---|---|---|---|

Each cell names the chosen version and the way it takes, or says why the slot is empty.
