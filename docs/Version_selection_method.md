# Selecting the versions of a work

Applies to every work of the catalogue.

**Starting point:** the map of all known versions of the work ([`Edition_mapping_method.md`](Edition_mapping_method.md)).
**Result:** for each work, the versions to download and, for each, the one copy taken. Every one is then read on our side, the same way for all ([`Scan_to_viewer_flow.md`](Scan_to_viewer_flow.md)).

## The rules

1. **For each work, choose up to 3 versions:** original language, English, French. A bilingual book can fill two slots.

2. **Every version ends as scans with its text placed on them, read on our side.** The text a library gives with its scans is not used: such texts are old, of uneven quality, and differ from one library to the next. A text typed by a scholarly project is not used either: it is not tied to the page images. Both can at most help to check a reading.

3. **A version is eligible only if:**
   - it is complete (not a selection or an abridgement);
   - its text is free of copyright;
   - a scan of it can be downloaded in full (not only viewed, lent or searched);
   - that scan is good enough (below).

4. **Among the eligible versions and their copies, take the one that will give the best reading.** This is a judgment towards the goal (the viewer and its text), not a ranking by fixed criteria. What weighs in it:
   - the scans: sharp enough, in grey or colour rather than black and white only, made by a library rather than a Google scan, little compressed. Past the point where the print reads well, a larger image adds nothing; and a large image is not always a sharp one (some are enlarged from a small file), so a crop is looked at before trusting a size;
   - the figures: where a work has illustrated editions, one with the figures of the plants, which help to identify them and make the viewer worth looking at;
   - the print: a typeface and a layout our tools read well (a modern Greek type over an early one full of ligatures, roman type over an abbreviated gothic, one column over small print in several);
   - the download: a copy delivered whole to a script (Internet Archive, an IIIF service) over one that must be asked page by page in great number or fetched by hand; scans that cannot be taken politely are not the best ones;
   - the whole version from one library over volumes gathered from several;
   - one bilingual book that fills two slots over two books;
   - between versions that would read equally well, the scholarly edition, then the earliest.

5. **If no version is eligible,** leave the slot empty and say why.

## What "good enough" means

The goal is the viewer: the page as a person sees it in the book, every printed line boxed where it stands, its text beside it, the main text clean.

**The scans are good enough when:**

1. **The book is whole**: every page, in order, each one as its own image.
2. **The page is whole**: no print cut by the edge of the image or lost in the binding, and no mark laid over the text.
3. **The print is sharp enough**: the lines of the main text stand at least 35 pixels apart, from one line to the next, and a person reads the smallest print of the main text without effort. The figure is the sharpness of the least sharp scans known to give a good viewer (36 to 41 pixels, on three books); nothing less sharp was tried. It is measured from the boxes of the lines the layout step finds on the sample pages. Before any download, the boxes of the text a library gives with its scans can serve as a ruler ([`tools/djvu_xml.py`](../tools/djvu_xml.py)).

**The reading is good enough when** a person looking at the viewer of the sample pages says so. The sample pages are five pages spread over the book, one for each kind of layout it has, read on our side. The person looks for three things, in this order:

1. the main text is clean: no line of it mixed with a margin note, a running head or the other column, and the lines in reading order;
2. no line of the main text is missing;
3. the words are read well enough to work from.

A reading is never judged against a figure, nor against the library's text.

## Applying the rules in order

**Candidates.** For each work and slot, the candidates are every version in the edition map in that language whose type is edition, translation, edition + translation or manuscript (a single manuscript, not a summary row). Facsimiles and derivatives are not candidates (a facsimile counts through the edition it reproduces).

**Procedure.**

1. **Keep every candidate that could qualify**: complete, free of copyright (EU: editor and translator died 70 or more years ago), and a copy found that can be downloaded in full. Look for copies in the main libraries (Internet Archive, Gallica, Google Books, Bayerische Staatsbibliothek, BIU Santé, e-rara, Biodiversity Heritage Library, Wellcome, HathiTrust, and any library holding it). Look first at the lists of digitised copies the catalogues give (USTC for books printed before 1650, the incunabula catalogue GW for those before 1501), then at the libraries' own searches. For each copy, note from the library's pages, without downloading: the size of its images and the size of the download.
2. **Compare their copies** from the libraries' records, and where the records do not settle it, on a few pages downloaded from each.
3. **Take the version and copy that will give the best reading** (rule 4).
4. **Download it, read its sample pages and put the viewer to the person.** A library that serves its book page by page is asked one page at a time, with a pause between requests, as a single reader would. Check on the files that the scans are good enough.
5. **If the person keeps it, it is the slot's version.** If not, record why and try the next: the other copies of the same version first, then the next best version, until one is kept.

A check that cannot be done (site blocked, server down) is retried another way (for example with a browser) or reported as open, never assumed.

**Record.** The candidates are the rows of the edition map; no table of all candidates is kept. For each work, a short document in [`selection/`](selection/) says which versions and copies were looked at, which was taken and why. The selection file, `catalogue/Pilot_selected_versions.csv`, has one row per work and slot (a bilingual book filling two slots has two rows): the copy taken, or why the slot is empty. A search for a copy that is not finished (a library not searched or not reached) is written in the work's document.

```
work_no,work,slot,version,language,copy,link,image_px,line_px,rights,download,folder,status,choice,note
```

| Column | Content |
|---|---|
| slot | Original, English or French |
| version | The version (year, place, printer or publisher, editor), or empty if the slot is empty |
| copy, link | The digitised copy taken and its address |
| image_px | Size of a page image, in pixels |
| line_px | Pixels from one line of the main text to the next |
| rights | The rights on the text and on the images |
| download | Size to download |
| folder | The name of the version's folder in `notebooks/` and `library/` |
| status | `proposed` until the person has judged the viewer of its sample pages, then `kept` |
| choice | Why this version and this copy, in a sentence or two (the others looked at are in the work's document); for an empty slot, why no version qualifies |
| note | What the volumes hold, other copies known, what is still to verify |

## Presenting the result

One table, one row per work:

| Work | Original | English | French |
|---|---|---|---|

Each cell names the chosen version and its copy, or says why the slot is empty.
