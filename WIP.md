# What remains to do

In order; the first item is next. Done items are removed (history is in `git log`).

This repository starts again from the selection of the versions. The catalogue, the edition map and the tools come from an earlier repository, now archived, which also holds the experiment the flow comes from: several ways of reading scans compared on sample pages of eight books, with a viewer for each.

1. **Finish running the notebooks.** The full downloads were started for all eleven books; a book whose `viewer/` folder is missing has not finished. Run its notebook again from the workspace folder, one book at a time, e.g. `uv run works/5_Mattioli_french_DuPinet_1561/notebook.py`: a download that was cut off resumes from its `.part` file, and a file already verified is not fetched again. Then check that each viewer has its five pages, and commit the new rows of `metadata/sources.csv`.
2. **The user looks at the eleven viewers** (`works/<version>/viewer/index.html`, five pages each, made from the library's text alone by each book's notebook) and says whether each is good enough (`docs/Version_selection_method.md`, "What \"good enough\" means"). The selection, with every copy tried and why it was taken or not, is in `works/Pilot_selected_versions.csv` (`final` = `yes`):
   - Theophrastus: Wimmer 1842 (Greek); Hort 1916 (English).
   - Dioscorides: Sprengel 1829-1830 (Greek); Mathée 1553 (French).
   - Pliny: Poinsinet de Sivry 1771-1782 (Latin and French); Bostock and Riley 1855-1857 (English).
   - Circa instans: Paris 1582 (Latin); Dorveaux 1913 (French).
   - Mattioli: Venice 1544 (Italian); Du Pinet 1561 (French).
   - Petit Bauhin: Lyon 1719 (French).
   - For the user to decide: Wimmer 1866 (Rome copy, Greek and Latin, rank 3) missed only by its line spacing, 34 px against 35; it would come before Wimmer 1842.
   - The pages without text inside the book, to be looked at: Hort 7, Du Pinet 3, Petit Bauhin 5 (`tools/djvu_xml.py` lists them). The Circa instans of Paris 1582 is the second part of its volume: where it starts is not yet read.
3. **Each book's notebook, then the whole book.** Each of the eleven notebooks downloads the book and checks it, brings the library's text to the final file and makes the viewer, for five pages (`PAGES`). Next, with the user: the names of the blocks (the notebooks only tell margin notes and running heads by their place on the page, a proposal), the fixes proper to each book, `PAGES = None` for the whole book, when the checksum of the final file is recorded (proposal: once the user has judged the viewer good), and the skill for making a book's notebook. To verify on the downloaded files: the title page and the page count of each book (skill, step 6).
4. **Open checks of the selection**, to do in a browser: the 1497 Circa instans at the Bayerische Staatsbibliothek and the 1564 one on Gallica (both behind a bot check), the Petit Bauhin editions before 1719 on Gallica and Google Books, whether Littré 1848 has notes, and the copies of the scholarly Latin editions of Pliny. The editors' death dates used for copyright are from memory. Mattioli's original language is Italian: the *Discorsi* were first printed in Italian (Venice 1544), the Latin *Commentarii* ten years later (Venice 1554), both seen in USTC (edition map).
5. **A book read on our side** (eynollah and Kraken), when a slot has no copy with a usable and good enough library text: none so far. The environment is set up and the layout, the adapting and the reading were run in it on one page. `tools/download_iiif_pages.py` has not been run here.
6. **The other books**, one at a time.
7. **A manuscript**, when one is chosen: Kraken finds its lines with Orli (DOI 10.5281/zenodo.20558179, Apache 2.0, 594 MB; its program is installed with `pip install orli`, which needs the user's go-ahead). Not tried.
8. **The open points of the flow** (`docs/Scan_to_viewer_flow.md`, "What is not settled"): the same final file on another computer; keeping the tools' files; Kraken reading eynollah's lines as boxes.
9. **Define the steps after the text**: plant entries, translation, use records, classification (`docs/Project_context.md`, "The steps").
