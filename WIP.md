# What remains to do

In order; the first item is next. Done items are removed (history is in `git log`).

Every book is read on our side with eynollah and Kraken; the text a library gives with its scans is not used (`docs/Version_selection_method.md`, rule 2). The selection is done: ten books, on disk and verified (`works/Pilot_selected_versions.csv`; why each was taken and what else was looked at, per work, in `docs/selection/`). Every row is `proposed` until its sample pages are judged.

1. **A demonstration on five pages of each of the ten books**: a notebook per book (eynollah, adapting, Kraken, the book's own step, viewer) and its viewer, for the user to judge. One book at a time; before looking at page images, say how many.
   - **Order, a proposal**: Bostock's Pliny first (plain English, a clean scan: the easiest, to get the whole chain running), then Hort (Greek, the largest unknown), then the others.
   - **Greek: compare a reading model specialised in Greek with the pinned one** (`models.csv`), on the same sample pages of Hort and Wellmann, and keep the better. The pinned model is not checked on Greek. Which Greek models exist for Kraken, their licences and sizes: to look up; a model is added to `models.csv` with the user's go-ahead.
   - **The reading model for the other languages and types**: the Latin of Paris 1582 (roman type, some abbreviations), the Old French of Dorveaux, the 16th and 17th century French and Italian (long s, ligatures). Not checked.
   - **To verify on the sample pages of each book**: the title page (the edition is the one expected), the line spacing measured from the lines the layout step finds, and: for Ajasson, that Latin and French stand on facing pages; for Paris 1582, which images hold the Circa instans (the second part of the volume); for Hort, which pages are Greek and which English; for Du Pinet 1680, its figures.
   - **The final file as ALTO** (the user's wish): one ALTO file per page with the SegmOnto names as tags, in place of `final/lines.jsonl`; how its checksum is recorded. Then `docs/Scan_to_viewer_flow.md` ("The final file"), `docs/Folder_structure.md`, `tools/final_file.py` and `tools/viewer.py` change together.
   - **The table from eynollah's kinds of block to SegmOnto**, one for every book, written from what eynollah 0.10.1 names on the sample pages. Eynollah has one kind for running heads and chapter headings and none for page numbers or footnotes (`docs/Scan_to_viewer_flow.md`, "What is known of the tools"): telling those apart is the book's own step. The figures of the plants are to keep as blocks of their own.
   - The earlier notebooks, made for the libraries' text, were deleted: `git show e5a8148:works/<folder>/notebook.py` shows one. `tools/final_file.py` and `tools/viewer.py` remain from them. The HathiTrust archives hold plain JPEG files (`00000001.jpg` ...), the Internet Archive ones JPEG 2000: `tools/page_images.py` is to check on both.
2. **If a book reads badly on its sample pages**: its document in `docs/selection/` names the next copy to try. The choices rest on the libraries' records, on crops looked at, and on an expectation of what Kraken reads well, which is not tried: the modern Greek type of Hort and Wellmann against the early ones; the roman type of Paris 1582 against the gothic of Venice 1497 (Munich, bsb00061068, images 375 to 426, to download again if needed).
3. **Open points of the selection**, none blocking.
   - Pliny: the Latin printings before 1685 were not looked at; volume 4 of the sharper Smithsonian set of Bostock exists nowhere online.
   - Mattioli, French: Gallica's Des Moulins 1579 (`bpt6k1520492j`) is as sharp as the copy taken and has larger figures; it is another translation and comes one page at a time.
   - Not reached: Lyon's city library (offline until the end of 2027; Google scans) and the John Carter Brown Library's own site.
   - The editors' death dates used for copyright are from memory.
4. **The whole books**, once the demonstration is judged: where the computing is done (free hours on Modal and Google Colab; a server with an RTX 6000, 96 GB, expected in January; the job scheduler available locally is not known). The environment here is without a graphics card (`pyproject.toml`).
5. **The other books**, one at a time.
6. **A manuscript**, when one is chosen: Kraken finds its lines with Orli (DOI 10.5281/zenodo.20558179, Apache 2.0, 594 MB; its program is installed with `pip install orli`, which needs the user's go-ahead). Not tried.
7. **The open points of the flow** (`docs/Scan_to_viewer_flow.md`, "What is not settled").
8. **Define the steps after the text**: plant entries, translation, use records, classification (`docs/Project_context.md`, "The steps").
