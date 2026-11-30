---
name: select-and-download
description: Choose which versions of a work to use (original, English, French), download them after the user's go-ahead and record the choice. Use after a work's edition map exists.
---

# Task: choose the versions of a work and download them

**Read first:** `docs/Version_selection_method.md` (the rules and what "good enough" means; apply them in order, do not reinterpret them) and `docs/Folder_structure.md` (folder names, what goes in `source/`).

## Steps

1. **Rank on paper.** Apply the method to the work's rows of the edition map. For each digitised copy of a candidate, note from the library's pages, without downloading: the size of its images, and whether the library gives a text with places, in what format and unit.
2. **Present** the result to the user as the table the method prescribes, with the files to download, their total size and the expected duration. **Wait for the go-ahead.**
3. **Download** with `tools/download_ia.py` (Internet Archive) or `tools/download_iiif_pages.py` (libraries serving single pages). They write into `source/`, verify checksums and put each verified file in the version's `metadata/sources.csv`. A file obtained another way gets its row by hand, after its size and checksum were verified against what its source publishes. Files keep the library's own names.
4. **Verify on the files** what the selection relied on: the edition is the one expected (title page), the copy is complete (page count), the image size is the one recorded.
5. **Check the thresholds on sample pages.** Choose five or six pages spread over the book, one for each kind of layout. Say how many page images this takes and wait for the go-ahead. Measure the distance between the lines of the main text by running the layout step on them. If the library gives a text: check by script that it is usable, then make the two viewers of the sample pages (the library's text, our own reading) and let the user judge which is better.
6. **Record and commit.** One row per slot in `works/Pilot_selected_versions.csv`, with the columns of the method: the chosen version or the reason the slot is empty, the way it takes, the deciding rule, why the better-ranked candidates were rejected, with sources. Commit the selection rows, `metadata/sources.csv` and the library records.

## Facts about the libraries

- Internet Archive delivers a whole volume as one archive, with a published md5.
- Wellcome's image server blocks full-size page images after about 60 pages at one page per second: prefer the Internet Archive copy of a Wellcome item when one exists.
- WorldCat, Gallica, HathiTrust and ISTC often refuse automated access. A check that cannot be done is retried another way or reported as open, never assumed.
