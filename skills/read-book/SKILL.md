---
name: read-book
description: Read a chosen book from its downloaded scans to the library - sample pages, corrections, whole book, end of the work - and take a finished book up again. Use when the user says to start, go on with, finish, store, fetch or correct a book.
---

# Task: read a book, from its scans to the library

**Read first:** `docs/Scan_to_viewer_flow.md` (the steps, the rules, what is known of the tools). Where the files are: `docs/Folder_structure.md`.

**A new book** begins before this skill: `map-editions` if its work has no edition map, then `select-and-download`. This one starts when the scans are in `notebooks/<book>/work/source/` and listed in `sources.csv`.

The user judges twice, in the viewer: the sample pages, then the whole book. Everything else is the assistant's work.

## Steps

1. **Store the scans**: `uv run tools/library.py scans <book>`, commit `checksums.md5`, copy `library/<book>/` to the storage. Skip it while there is no storage: the last step does it too.
2. **Make the notebook**: copy `skills/read-book/new_notebook.py` to `notebooks/<book>/notebook.py`; fill in the title, the description, `SOURCES` and `PAGES`, five pages spread over the book.
3. **Read the sample pages**: `uv run notebooks/<book>/notebook.py`. Give the user the link to `notebooks/<book>/work/viewer/index.html`.
4. **Correct** what the user points out, in step 5 of the notebook. After a change of `PAGES` or of that step, delete `sample.md5` before running again. Another reading model: delete `work/kraken/`. Again until the user is satisfied; then `status` = `kept` in `catalogue/Pilot_selected_versions.csv`, and commit. If the copy itself is bad: `select-and-download`, step 6.
5. **Read the whole book**: `PAGES = None`, on a graphics card (`docs/Scan_to_viewer_flow.md`, "Reading a whole book"). The user judges it; correct as in step 4.
6. **Finish**, when the user says the book is good: `FINISHED = True`, commit and push, run the notebook. Its last step puts the book into `library/<book>/`. Commit `notebooks/<book>/` and push.
7. **Store it**: copy `library/<book>/` to the storage, and `library/README.txt` if it has changed; check the copy with `md5sum -c checksums.md5` in its folder (if the storage cannot run it, copy back from it and check that).
8. **Clean up**, only once the zips are kept in two places and the user agrees: delete `notebooks/<book>/work/` and the zips of `library/<book>/`. The texts stay.

## To take up a finished book again

1. Copy `library/<book>/` from the storage, if its zips are not here.
2. `uv run tools/library.py open <book>`: it checks them and unpacks everything into `work/`. No graphics card is needed: the pages are already read.
3. Correct the notebook, run it, have the user judge, then steps 6 to 8. The corrected book takes the place of the earlier one, here and in the storage; git keeps what made the earlier one.
