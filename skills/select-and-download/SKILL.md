---
name: select-and-download
description: Choose which versions of a work to use (original, English, French), download them after the user's go-ahead and record the choice. Use after a work's edition map exists.
---

# Task: choose the versions of a work and download them

**Read first:** `docs/Version_selection_method.md` (the rules and what "good enough" means; apply them in order, do not reinterpret them) and `docs/Folder_structure.md` (folder names, what goes in `source/`).

## Steps

1. **Candidates and rank.** Apply the method to the work's rows of the edition map: keep every candidate that is complete, free of copyright and has a copy downloadable in full. Find the copies from the catalogues' lists of digitised copies first (USTC record pages, in a browser; the incunabula catalogue GW), then the libraries' own searches; check whether the archived repository (`../archive/virtutes/works/`) already holds the copy before downloading it. For each copy, note from the library's records, without downloading: the size of its images (Internet Archive: `<name>_scandata.xml`; IIIF: the `info.json` of a page) and the size of the download. Rank the candidates by rule 4.
2. **The best copy of the first-ranked version** (rule 5). Where the library gives a text with its scans, its boxes can serve as a ruler for the line spacing before any download (`tools/djvu_xml.py`); that text is used for nothing else.
3. **Record and present**: the slot's row in `works/Pilot_selected_versions.csv` with `status` = `proposed` (method, "Record"), and the table the method prescribes, with the files to download, their total size and the expected duration. Wait for the user's go-ahead before downloading.
4. **Download.** Internet Archive delivers a volume as one file: `tools/download_ia.py`. A library serving single pages (IIIF): `tools/download_iiif_pages.py`, one request a second. The tools write into `source/`, verify checksums and put each verified file in the version's `metadata/sources.csv`. A file obtained another way gets its row by hand, after its size and checksum were verified against what its source publishes. Files keep the library's own names. A site that blocks programs (Gallica, behind its check) is a last resort, at a single reader's pace in the user's browser.
5. **Verify on the files** what the selection relied on: the edition is the one expected (title page), the copy is complete (page count), the image size is the one recorded. Looking at the images yourself is costly: say how many first and wait for the go-ahead.
6. **Sample pages.** The book's notebook reads five sample pages and makes their viewer (`docs/Scan_to_viewer_flow.md`). The user judges it. Kept: `status` = `kept`. Not kept: record why in `choice`, and go to the next copy, then the next version (method, "Procedure", step 5). What landed in `source/` is deleted only at the user's request.
7. **Commit** the selection rows, `metadata/sources.csv` and the library records.

## Facts about the libraries

- Many copies on Internet Archive are Google scans (identifiers ending in `goog` or starting with `bub_gb_`): their image size can be large while the print is black and white only; judge them on the sample pages.
- Internet Archive delivers a whole volume as one archive, with a published md5. One page image can be taken from inside the archive without downloading it: `https://archive.org/download/<id>/<name>_jp2.zip/<name>_jp2/<name>_<nnnn>.jp2`, where `<name>` is the prefix of the item's files (most often the identifier itself; see `https://archive.org/metadata/<id>`). Its texts with places are `<name>_djvu.xml`, `<name>_hocr.html` and, for an item read by ABBYY FineReader, `<name>_abbyy.gz`, all made from those same images. The DjVu XML names no part of the page; ABBYY's file and the hOCR of an item read by Tesseract do (the hOCR of an item read by ABBYY is made from ABBYY's file and names nothing).
- A library's record can be wrong about what a volume holds: Internet Archive's histoiredesplant02unkn, recorded as volume 2 of the French Petit Bauhin of 1719, is the Portuguese translation, and the Bayerische Staatsbibliothek's Lyon 1512 copy (bsb10164466) holds the Dispensarium without the Circa instans. Read the title page and pages spread over every volume, in the library's text, before taking a copy.
- Wellcome's image server blocks full-size page images after about 60 pages at one page per second: prefer the Internet Archive copy of a Wellcome item when one exists.
- WorldCat, Gallica, HathiTrust and ISTC often refuse automated access. A check that cannot be done is retried another way or reported as open, never assumed.
