# What remains to do

In order; the first item is next. Done items are removed (history is in `git log`).

This repository starts again from the selection of the versions. The catalogue, the edition map and the tools come from an earlier repository, now archived, which also holds the experiment the flow comes from: several ways of reading scans compared on sample pages of eight books, with a viewer for each.

1. **Set up the environment.** `uv sync` installs the packages of `pyproject.toml` (Kraken, eynollah with the NVIDIA libraries it lists, marimo: several GB) and needs the user's go-ahead; then `uv run tools/models.py` fetches the model files (1.9 GB). Nothing has been run in this repository yet. What was tried, from a copy of the tools and with the environment of the earlier repository, on two pages of one book: `tools/models.py` verifying the files, `tools/page_for_kraken.py`, Kraken reading the adapted files with relative paths, `tools/final_file.py`, `tools/viewer.py`. Not tried here: the two download tools and `tools/page_images.py` (brought over as they were, with only names changed), and marimo, which has never been installed.
2. **Redo the selection of the six pilot works**, with the skill `select-and-download` and `docs/Version_selection_method.md`. Start by looking up, from the libraries' pages only, what each library gives with its scans: a text with places or not, in what format and unit. Two points of the method were written by the assistant and wait for the user's word:
   - the benchmark edition (rule 4.1) stands before a library's text (rule 4.2);
   - the definition of "good enough", which has not met a real case: no library's text has been looked at yet.
3. **Download the chosen versions**, after the user's go-ahead.
4. **Write the first book's notebook** (marimo, `works/<version>/notebook.py`): the six steps of `docs/Scan_to_viewer_flow.md`, calling the tools. Which book first is the user's choice (proposal: one with margin notes, where eynollah helps most). Its step 5 is written for it: the SegmOnto names of its blocks and lines, and its own fixes. To decide with the user on this first book: when the checksum of the final file is recorded (proposal: once the user has judged the viewer good), and whether the tools' own files are kept. Then write the skill for making a book's notebook.
5. **Bring a library's text to the final file**, when the first book that comes with one is chosen: no tool reads hOCR or DjVu XML yet; `tools/final_file.py` reads the lines of an ALTO file.
6. **The other books**, one at a time.
7. **A manuscript**, when one is chosen: Kraken finds its lines with Orli (DOI 10.5281/zenodo.20558179, Apache 2.0, 594 MB; its program is installed with `pip install orli`, which needs the user's go-ahead). Not tried.
8. **The open points of the flow** (`docs/Scan_to_viewer_flow.md`, "What is not settled"): the same final file on another computer; keeping the tools' files; Kraken reading eynollah's lines as boxes.
9. **Define the steps after the text**: plant entries, translation, use records, classification (`docs/Project_context.md`, "The steps").
