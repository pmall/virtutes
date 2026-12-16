# What remains to do

In order; the first item is next. Done items are removed (history is in `git log`).

The approach was started again: every book is read on our side with eynollah and Kraken, and the text a library gives with its scans is no longer used (`docs/Version_selection_method.md`, rule 2). The viewers made earlier from the libraries' text are kept for comparison in `saved_viewers/library_text/` (not in git), until the new ones are judged.

1. **Bring the disk in line with the new selection** (`works/Pilot_selected_versions.csv`, redone from the edition map: for each slot the version and copy expected to give the best reading, `docs/Version_selection_method.md`, rule 4).
   - To delete, with the user's go-ahead: the folders no longer selected, `1_Theophrastus_original_Schneider_1818`, `2_Dioscorides_original_Soter_1529`, `3_Pliny_original-french_Poinsinet_1771`, `5_Mattioli_original_Discorsi_1544` (no figures), `4_Circa-instans_original_Venice_1497` (the fallback for the Circa instans: perhaps to keep).
   - To verify on the files newly downloaded (Wellmann 1906-1914, Ajasson 1829-1833 tomes 8 to 16, Paris 1582, the Discorsi of 1573): the title page, the page count, the line spacing; for Ajasson, that tome 12 holds book XIX and that Latin and French face each other; for Paris 1582, which images hold the Circa instans.
2. **A demonstration on five pages of each of the ten books**: a new notebook per book (download, eynollah, adapting, Kraken, the book's own step, viewer) and its viewer, for the user to judge. To settle with the user on the way:
   - **The final file as ALTO** (the user's wish): one ALTO file per page with the SegmOnto names as tags, in place of `final/lines.jsonl`; how its checksum is recorded. Then `docs/Scan_to_viewer_flow.md` ("The final file"), `docs/Folder_structure.md`, `tools/final_file.py` and `tools/viewer.py` change together.
   - **The table from eynollah's kinds of block to SegmOnto**, one for every book, written from what eynollah 0.10.1 names on the sample pages. Eynollah has one kind for running heads and chapter headings and none for page numbers or footnotes (`docs/Scan_to_viewer_flow.md`, "What is known of the tools"): telling those apart is the book's own step.
   - **The reading model for each language and script.** The pinned model (`models.csv`) is not checked on Greek, nor on the abbreviated Latin of 1497 and the Greek type of 1529.
   - The ten books of the present table (`works/Pilot_selected_versions.csv`, every row `proposed`) are the ones to demonstrate. The earlier notebooks, made for the libraries' text, were deleted: `git show e5a8148:works/<folder>/notebook.py` shows one. `tools/final_file.py` and `tools/viewer.py` remain from them.
3. **Open checks of the selection.** Each choice rests on the libraries' records and on an expectation of what Kraken reads well; the sample pages decide. The next to try is named in each row's `choice` or `note`.
   - Not tried: that Kraken reads the modern Greek type of Hort and Wellmann better than an early one, and the roman type of Paris 1582 better than the gothic of Venice 1497.
   - Petit Bauhin: the 1671 images are small (971x1817) and no complete copy with large images can be downloaded (each copy looked at is in the row's `choice`). To search in a browser, their sites refusing scripts: Gallica, Munich for other editions, the Biodiversity Heritage Library (a volume 2 of 1753, bibliography 74951). A French second volume scanned like the first volumes of 1719 (John Carter Brown Library) or 1737 (Wellcome) would be far better; a proposal to weigh with the user: volume 1 from 1719 and volume 2 from 1671, the text being reset page for page from one edition to the next.
   - Mattioli: an edition with the figures is wanted. Venice 1573 is the sharpest one that can be downloaded; Wellcome's larger scans (1550 to 1604) are restricted to a login. To search in a browser: Munich and Gallica, for a sharper illustrated copy in Italian or French.
   - Pliny: the early Latin printings (1469-1685) were not looked at; Bostock's volume 4 of the sharper Smithsonian set was not found.
   - The editors' death dates used for copyright are from memory.
4. **The whole books**, once the demonstration is judged: where the computing is done (free hours on Modal and Google Colab; a server with an RTX 6000, 96 GB, expected in January; the job scheduler available locally is not known). The environment here is without a graphics card (`pyproject.toml`).
5. **The other books**, one at a time.
6. **A manuscript**, when one is chosen: Kraken finds its lines with Orli (DOI 10.5281/zenodo.20558179, Apache 2.0, 594 MB; its program is installed with `pip install orli`, which needs the user's go-ahead). Not tried.
7. **The open points of the flow** (`docs/Scan_to_viewer_flow.md`, "What is not settled").
8. **Define the steps after the text**: plant entries, translation, use records, classification (`docs/Project_context.md`, "The steps").
