# What remains to do

In order; the first item is next. Done items are removed (history is in `git log`).

This repository starts again from the selection of the versions. The catalogue, the edition map and the tools come from an earlier repository, now archived, which also holds the experiment the flow comes from: several ways of reading scans compared on sample pages of eight books, with a viewer for each.

1. **Redo the selection of the six pilot works**, with the skill `select-and-download` and `docs/Version_selection_method.md`. Start by looking up, from the libraries' pages only, what each library gives with its scans: a text with places or not, in what format and unit. Two points of the method were written by the assistant and wait for the user's word:
   - the benchmark edition (rule 4.1) stands before a library's text (rule 4.2);
   - the definition of "good enough", which has not met a real case: no library's text has been looked at yet.
2. **Download the chosen versions**, after the user's go-ahead. The two download tools and `tools/page_images.py` were brought over from the earlier repository with only names changed and have not been run here: check them on the first download.
3. **Write the first book's notebook** (marimo, `works/<version>/notebook.py`): the six steps of `docs/Scan_to_viewer_flow.md`, calling the tools. The environment is set up (`uv sync`, models verified) and the layout, the adapting and the reading were run in it on one page; marimo is installed and no notebook has been written yet. Which book first is the user's choice (proposal: one with margin notes, where eynollah helps most). Its step 5 is written for it: the SegmOnto names of its blocks and lines, and its own fixes. To decide with the user on this first book: when the checksum of the final file is recorded (proposal: once the user has judged the viewer good), and whether the tools' own files are kept. Then write the skill for making a book's notebook.
4. **Bring a library's text to the final file**, when the first book that comes with one is chosen: no tool reads hOCR or DjVu XML yet; `tools/final_file.py` reads the lines of an ALTO file.
5. **The other books**, one at a time.
6. **A manuscript**, when one is chosen: Kraken finds its lines with Orli (DOI 10.5281/zenodo.20558179, Apache 2.0, 594 MB; its program is installed with `pip install orli`, which needs the user's go-ahead). Not tried.
7. **The open points of the flow** (`docs/Scan_to_viewer_flow.md`, "What is not settled"): the same final file on another computer; keeping the tools' files; Kraken reading eynollah's lines as boxes.
8. **Define the steps after the text**: plant entries, translation, use records, classification (`docs/Project_context.md`, "The steps").
