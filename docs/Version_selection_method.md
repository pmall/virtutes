# Selecting the versions of a work

Applies to every work of the catalogue.

**Starting point:** the map of all known versions of the work ([`Edition_mapping_method.md`](Edition_mapping_method.md)).
**Result:** for each work, the versions to download, each of which will end as scans with their text placed on them ([`Scan_to_viewer_flow.md`](Scan_to_viewer_flow.md)).

## The rules

1. **For each work, choose up to 3 versions:** original language, English, French. A bilingual book can fill two slots.

2. **Every version ends as scans with its text placed on them.** A text typed by a scholarly project is not what is looked for: it is not tied to the page images. It can at most help to check a reading.

3. **A version is eligible only if:**
   - it is complete (not a selection or an abridgement);
   - its text is free of copyright;
   - a scan of it can be downloaded in full (not only viewed, lent or searched);
   - that scan is good enough (below).

4. **Among eligible versions, choose in this order:**
   - **4.1** a version whose scans come with a text placed on them by the library (ALTO, hOCR, DjVu XML or any other format that gives each line with its place), if that text is usable and good enough (below);
   - **4.2** a printed book over a handwritten manuscript;
   - **4.3** a scholarly edition over an old printing;
   - **4.4** a bilingual book (its other language may be any, in a slot or not);
   - **4.5** among versions still equal, the earliest edition.

5. **The way a chosen version takes** follows from rule 4.1: with a usable and good enough text from the library, that text is brought to the final file; otherwise the scans are read with eynollah and Kraken.

6. **If no version is eligible,** leave the slot empty and say why.

## What "good enough" means

The goal is the viewer: the page as a person sees it in the book, every printed line boxed where it stands, its text beside it, the main text clean. Both thresholds follow from it. They are checked on **sample pages**: five or six pages spread over the book, one for each kind of layout it has.

**The scans are good enough when:**

1. **The book is whole**: every page, in order, each one as its own image.
2. **The page is whole**: no print cut by the edge of the image or lost in the binding, and no mark laid over the text.
3. **The print is sharp enough**: the lines of the main text stand at least 35 pixels apart, from one line to the next, and a person reads the smallest print of the main text without effort. The figure is the sharpness of the least sharp scans known to give a good viewer (36 to 41 pixels, on three books); nothing less sharp was tried. It is measured from the boxes of the lines: those of the library's text when there is one ([`tools/djvu_xml.py`](../tools/djvu_xml.py)), otherwise those the layout step finds on the sample pages.

**A library's text is usable when** (checked by script, on the whole book):

1. **It goes line by line**: each printed line with its place and its text. Words grouped by line will do; whole paragraphs without lines will not.
2. **Its places fit our images**: brought to pixels, the boxes fall on the printed lines of the images we download. The file must have been made from those very images, and give its places in pixels or in a unit that can be brought to pixels.
3. **It covers the book**: no page with print is left without text.

**A usable text is good enough when** a person looking at the viewer made from it on the sample pages ([`tools/sample_pages.py`](../tools/sample_pages.py)) says so, looking for three things in this order:

1. the main text is clean: no line of it mixed with a margin note, a running head or the other column, and the lines in reading order;
2. no line of the main text is missing;
3. the words are read well enough to work from.

The point of a library's text is that nothing is run on our side: eynollah and Kraken are run only on a book whose library gives no usable text, or whose text the person judged not good enough. So a library's text is never taken on trust and never judged against a figure, nor against a reading of our own.

## Applying the rules in order

**Candidates.** For each work and slot, the candidates are every version in the edition map in that language whose type is edition, translation, edition + translation or manuscript (a single manuscript, not a summary row). Facsimiles and derivatives are not candidates (a facsimile counts through the edition it reproduces).

**Procedure: a first selection, then the final one.**

1. **First selection: every candidate that could qualify.** Keep each candidate that meets rule 3 on paper: complete, free of copyright (EU: editor and translator died 70 or more years ago), and a copy found that can be downloaded in full. Look for copies in the main libraries (Internet Archive, Gallica, Google Books, Bayerische Staatsbibliothek, BIU Santé, e-rara, Biodiversity Heritage Library, Wellcome, HathiTrust, and any library holding it). For each copy kept, note from the library's pages, without downloading: the size of its images, and whether the library gives a text with places, in what format and in what unit. Look first at the lists of digitised copies the catalogues give (USTC for books printed before 1650, the incunabula catalogue GW for those before 1501), then at the libraries' own searches.
2. **Rank the first selection** by rule 4. A scholarly edition (4.3) is prepared by a named scholar with introduction, notes or critical apparatus. **Among copies of equal rank, a copy that a script can download** (a library serving its files to programs: Internet Archive, IIIF services such as the Bayerische Staatsbibliothek's or the Austrian National Library's) **comes before one that only a person can fetch in a browser** (a site that blocks programs): its notebook can download it again. A copy that only a browser can fetch is tried only when no copy a script can download is good enough, and then at the pace of a single reader.
3. **Check the first-ranked copy on its sample pages**: download only those pages and the library's text, not the whole book. Check that the scans are good enough and that the library's text is usable, and make the viewer of the sample pages from the library's text for a person to judge. Only without a usable library text is the layout step run on the sample pages.
4. **If it passes, it is the slot's one version, put to the person**: the selection ends with one version per slot, each with its viewer; the person keeps it or not. Only the version kept is downloaded in full. A library that serves its book page by page (one request per page, hundreds per book) is asked for the whole book only for that version, and the checks over its whole book are made then, on the downloaded files; before, only its sample pages are fetched.
   **Rank and cost.** A version ranking above one already downloaded and good enough is taken only when it brings something that one lacks (a text that reads better, an earlier text of the same quality) for the downloading it costs; otherwise the version at hand is kept, and the judgment is written in the rows of both. If not, record why and check the next: the other copies of the same version first, then the next version in rank order, until a copy passes.
5. **Only if no copy of any candidate has a usable and good enough text** does the slot go to our own reading: the candidates are ranked again without rule 4.1, and the first whose scans are good enough is read with eynollah and Kraken.
6. **The version for our own reading is chosen for every slot, ahead of need**, by step 5, even when a library text is taken: if that text is later judged not good enough, the slot's fallback is ready. It is often the same version.

A check that cannot be done (site blocked, server down) is retried another way (for example with a browser) or reported as open, never assumed.

**Record.** The candidates are the rows of the edition map; no table of all candidates is kept. The selection file, `works/Pilot_selected_versions.csv`, has one row per version of the first selection and slot (a bilingual book filling two slots has two rows), and one row with an empty version for a slot left empty. A version without a copy that can be downloaded in full cannot be selected and has no row: it stays in the edition map only. While a search for such a copy is not finished (a library not searched or not reached), it is an open check in `WIP.md`.

```
work_no,work,slot,version,language,copy,link,image_px,line_px,library_text,way,rights,download,final,library_reading,own_reading,note
```

| Column | Content |
|---|---|
| slot | Original, English or French |
| version | The version (year, place, printer or publisher, editor), or empty if the slot is empty |
| copy, link | The digitised copy and its address |
| image_px | Size of a page image, in pixels |
| line_px | Pixels from one line of the main text to the next, measured on the sample pages |
| library_text | The format and the unit of the text the library gives with the scans, or `none` |
| way | `library text` or `own reading` (rule 5), once checked |
| rights | The rights on the text and on the images |
| download | Size to download |
| final | `yes` for the version taken for the slot, otherwise empty |
| library_reading | The choice for the library's text (steps 3 and 4): for every copy tested, what was checked and the result; for the final selection, the rule that decided; for another row, why it was not taken, with sources; for an empty slot, why no version qualifies |
| own_reading | The choice for a reading of our own (step 6): for the version that would be read, why it is the best fit; for a version ranking above it, why it would not be read; empty otherwise |

## Presenting the result

One table, one row per work:

| Work | Original | English | French |
|---|---|---|---|

Each cell names the chosen version and the way it takes, and the version for our own reading when it is another; or it says why the slot is empty.
