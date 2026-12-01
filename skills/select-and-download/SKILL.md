---
name: select-and-download
description: Choose which versions of a work to use (original, English, French), download them after the user's go-ahead and record the choice. Use after a work's edition map exists.
---

# Task: choose the versions of a work and download them

**Read first:** `docs/Version_selection_method.md` (the rules and what "good enough" means; apply them in order, do not reinterpret them) and `docs/Folder_structure.md` (folder names, what goes in `source/`).

## Steps

1. **First selection.** Apply the method to the work's rows of the edition map: keep every candidate that is complete, free of copyright and has a copy downloadable in full. For each copy kept, note from the library's pages, without downloading: the size of its images, and whether the library gives a text with places, in what format and unit. Rank the first selection by rule 4.
2. **Record and present** the first selection: its rows in `works/Pilot_selected_versions.csv` (method, "Record"), and the ranking to the user.
3. **Sample pages of the first-ranked copy.** Download the library's text file with `tools/download_ia.py <version> <item> --file "{id}_djvu.xml"` (verified, listed in `metadata/sources.csv`), not the whole book. Check by script that it is usable, over the whole book: `tools/djvu_xml.py` (line by line, pages without text, distance between the lines of the main text). Then `tools/sample_pages.py` chooses six sample pages from the text (one per kind of layout, then spread over the book), takes only those images from the library, checks that the boxes fit them and makes the viewer of the sample pages from the library's text alone, in `work/samples/viewer/`. The user judges it. Do not run eynollah or Kraken for a book whose library gives a text: only if that text is not usable, or the user judges its viewer not good enough. Looking at the images yourself is costly: say how many first and wait for the go-ahead. If the copy fails, record why and go to the next one: the other copies of the same version first, then the next version (method, "Procedure"). To try a copy that may fail, check its text in your scratch folder first (fetch `<name>_djvu.xml`, compare its md5 with the item's record, run the functions of `tools/djvu_xml.py` on it), and make the version folder only for a copy that passes: what lands in `source/` is never deleted. Record every copy tried, with what was checked and the result, in the `reason` of its row.
4. **Final selection.** Mark the copy whose viewer the user judged good `final` = `yes`, with the way it takes and the deciding rule. Present the table the method prescribes, with the files to download, their total size and the expected duration. The user's judgment of the viewer is the go-ahead to download it.
5. **Download** the whole book with `tools/download_ia.py` (Internet Archive) or `tools/download_iiif_pages.py` (libraries serving single pages). They write into `source/`, verify checksums and put each verified file in the version's `metadata/sources.csv`. A file obtained another way gets its row by hand, after its size and checksum were verified against what its source publishes. Files keep the library's own names.
6. **Verify on the files** what the selection relied on: the edition is the one expected (title page), the copy is complete (page count), the image size is the one recorded.
7. **Commit** the selection rows, `metadata/sources.csv` and the library records.

## Facts about the libraries

- Internet Archive delivers a whole volume as one archive, with a published md5. One page image can be taken from inside the archive without downloading it: `https://archive.org/download/<id>/<name>_jp2.zip/<name>_jp2/<name>_<nnnn>.jp2`, where `<name>` is the prefix of the item's files (most often the identifier itself; see `https://archive.org/metadata/<id>`). Its texts with places are `<id>_djvu.xml` and `<id>_hocr.html`, made from those same images.
- Internet Archive's OCR is run in the language set in the item's record. A Greek text whose record does not name Greek (`grc`) has its Greek read as Latin letters: check the share of Greek letters (`tools/djvu_xml.py`) and read a few lines. The OCR of 16th- and 17th-century Greek type is often garbled even when Greek is set.
- Wellcome's image server blocks full-size page images after about 60 pages at one page per second: prefer the Internet Archive copy of a Wellcome item when one exists.
- WorldCat, Gallica, HathiTrust and ISTC often refuse automated access. A check that cannot be done is retried another way or reported as open, never assumed.
