# What remains to do

In order; the first item is next. Done items are removed (history is in `git log`).

The approach was started again: every book is read on our side with eynollah and Kraken, and the text a library gives with its scans is no longer used (`docs/Version_selection_method.md`, rule 2). The viewers made earlier from the libraries' text are kept for comparison in `saved_viewers/library_text/` (not in git), until the new ones are judged.

1. **A fresh search for the best scans of every book**, which is the point of the new selection and was not done: the selection table follows the new rules only on the copies already known, almost all on Internet Archive. For each of the eleven books (`skills/select-and-download`, steps 1 to 3), search every library again (Gallica, e-rara, HathiTrust, Google Books, BIU Santé, Wellcome, the Bayerische Staatsbibliothek, the catalogues' lists of digitised copies), compare the copies by rule 5 of the method, then update the table, delete the copies replaced and download the new ones.
   - Weakest scans, to search first: Schneider 1818 (a black and white Google scan), Poinsinet 1771-1782 (Google scans, 1789x2500), the Petit Bauhin of 1671 (971x1817).
   - Searched today, on Internet Archive only: Bostock (five sets compared), Schneider, Poinsinet. Soter 1529: two copies compared. Not searched again: Hort, Mathée, Dorveaux, Mattioli 1544, Du Pinet 1561, Venice 1497.
   - To settle with the user: what "best scans for our workflow" means beyond rule 5 (image size, colour or grey against black and white, compression), so that copies can be compared from the libraries' records.
2. **A demonstration on five pages of each of the eleven books**: a new notebook per book (download, eynollah, adapting, Kraken, the book's own step, viewer) and its viewer, for the user to judge. To settle with the user on the way:
   - **The final file as ALTO** (the user's wish): one ALTO file per page with the SegmOnto names as tags, in place of `final/lines.jsonl`; how its checksum is recorded. Then `docs/Scan_to_viewer_flow.md` ("The final file"), `docs/Folder_structure.md`, `tools/final_file.py` and `tools/viewer.py` change together.
   - **The table from eynollah's kinds of block to SegmOnto**, one for every book, written from what eynollah 0.10.1 names on the sample pages. Eynollah has one kind for running heads and chapter headings and none for page numbers or footnotes (`docs/Scan_to_viewer_flow.md`, "What is known of the tools"): telling those apart is the book's own step.
   - **The reading model for each language and script.** The pinned model (`models.csv`) is not checked on Greek, nor on the abbreviated Latin of 1497 and the Greek type of 1529.
   - The eleven books of the present table are downloaded and verified (`works/Pilot_selected_versions.csv`, every row `proposed`); item 1 may replace some. The earlier notebooks, made for the libraries' text, were deleted: `git show e5a8148:works/<folder>/notebook.py` shows one. `tools/final_file.py` and `tools/viewer.py` remain from them.
3. **Open checks of the selection.**
   - Schneider 1818: which New York item holds tome II (the Latin translation). Its tome I is a Google scan in indexed colours, 2725x4867: if its sample pages do not read well, the next copy or version (Wimmer 1866, Oxford copy theophrastioper00theogoog, 5367x6509).
   - Soter 1529: if its early Greek type does not read well on the sample pages, Sprengel 1829-1830 (Wellcome, Internet Archive b33286978_0001, _0002; 1.1 GB, deleted here).
   - Bostock: volume 4 of the Smithsonian set, sharper than the set taken, was not found.
   - Poinsinet: the image size of the three Ghent volumes.
   - Petit Bauhin: the 1671 images are small (971x1817); Lyon 1707 (e-rara), 1689 (numelyo) and 1706 (Université Lyon 1) are not looked at.
   - Copies not searched for: Bodaeus 1649 (no copy in USTC's list); Wölfel 1939; the Petit Bauhin of 1670 (only restricted or licensed copies found). The copy the edition map gives for the Circa instans of Paris 1564 (Gallica bpt6k8706155g) is in fact the 1582 edition; no copy of 1564 is known.
   - Whether Littré 1848 has notes, and the copies of the scholarly Latin editions of Pliny. The editors' death dates used for copyright are from memory.
   - To verify on the downloaded files: the title page and the page count of each book (skill, step 5).
4. **The whole books**, once the demonstration is judged: where the computing is done (free hours on Modal and Google Colab; a server with an RTX 6000, 96 GB, expected in January; the job scheduler available locally is not known). The environment here is without a graphics card (`pyproject.toml`).
5. **The other books**, one at a time.
6. **A manuscript**, when one is chosen: Kraken finds its lines with Orli (DOI 10.5281/zenodo.20558179, Apache 2.0, 594 MB; its program is installed with `pip install orli`, which needs the user's go-ahead). Not tried.
7. **The open points of the flow** (`docs/Scan_to_viewer_flow.md`, "What is not settled").
8. **Define the steps after the text**: plant entries, translation, use records, classification (`docs/Project_context.md`, "The steps").
