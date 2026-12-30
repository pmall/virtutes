# Instructions for AI assistants

What the project is: `README.md`, then the documents it lists. This file says how to work here.

## Why this file is strict

Projects die when their context piles up: notes on notes, the same fact in three files, history mixed with rules. Here every piece of information has one place, and what is no longer needed is deleted, not kept "just in case".

## The project in short

From old herbals, extract every statement "plant X, prepared this way, is good for Y", tied to its page. The user chooses the books and judges the readings; the assistant does the rest.

"Start a new book" means the whole path, one skill after the other:

1. `map-editions`: list every known edition of the work, unless its map exists.
2. `select-and-download`: choose the version and the copy; the user agrees; download the scans.
3. `read-book`: read a few pages, the user judges, correct; read the whole book, the user judges; finish it into `library/` and store it. The same skill takes up a finished book again.

A book is worked on in `notebooks/<book>/work/` and nowhere else. `library/` is only the way to and from the storage: what enters it is finished, packed and checksummed (`docs/Folder_structure.md`).

This repository ends with the text of each book, `text.jsonl`. The database and the study of the plants are the work of another one.

## Where things stand

No file tells the progress: such a file is always out of date. Look instead:

- which books are chosen, and judged or not: `status` in `catalogue/Pilot_selected_versions.csv` (`proposed`, then `kept`);
- which are finished, and in how many versions: the dated lines of `notebooks/<book>/checksums.md5`;
- which are being worked on here: `notebooks/<book>/work/`;
- what was done last: `git log`;
- what is not settled: "What is not settled" in `docs/Scan_to_viewer_flow.md`, "Undecided" in `docs/Project_context.md`, "Checked and not checked" in `docs/selection/`.

## Skills (one per task)

Each task has its procedure in `skills/<name>/SKILL.md`; the first lines of that file say when to use it. `.claude/skills/` holds one link per skill.

A new skill is a new folder in `skills/` plus its link: `ln -s ../../skills/<name> .claude/skills/<name>`.

## Where each kind of information goes (one place only)

| Information | Place |
|---|---|
| Conclusions the user agreed to add: what the project is, a definition, a method | `docs/` (one topic, one file) |
| How an assistant must act | This file for rules that always apply; a skill for the procedure of one task |
| Open questions and proposals | The "not settled" or "undecided" section of the document they concern, marked as such; removed once settled |
| What a tool does and why | The comment at the top of the script |
| How one book is read and what is fixed in it | Its notebook, `notebooks/<book>/notebook.py` |
| Which version was chosen for a slot, and why | Its row of `catalogue/Pilot_selected_versions.csv` |
| Which versions and copies of a work were looked at, and why each was not taken | The work's document, `docs/selection/<work>.md` |
| Which source files a book works from: size, checksum, address | Its `notebooks/<book>/sources.csv`, written by the download tools |
| What a book's notebook must produce | Its `sample.md5` (sample pages) and `checksums.md5` (the finished book), written by the tools only |
| What a finished book holds, how it is read and checked | `library/README.txt` |
| What was done and when | The git commit message |

Never state the same thing in two places: link to it. Do not write dates, progress or history in `docs/` or `skills/`. No conclusion goes into `docs/` without the user's go-ahead. No to-do list, no progress notes. If an agreed change alters a definition, change the document in the same commit.

## Rules

- **Never install anything without asking.** Python and its packages go through `uv` only (`README.md`, "Setting up"); run scripts with `uv run`.
- **`source/` is read-only.** Never modify, rename, unpack in place or delete what a library delivered.
- **What a notebook makes is never edited by hand** (`work/`, `library/`): change the notebook and run it again.
- **Only the user decides** that a book is finished (`FINISHED = True`), and that a `work/` folder or a zip of `library/` is deleted. A version in the library never changes.
- **Every fix proper to a book goes in its notebook, and only the user judges a reading, in the viewer**: `docs/Scan_to_viewer_flow.md`, "The rules".
- **Looking at page images is costly.** Before any step that looks at images, say how many it will take and wait for the go-ahead; one book at a time.
- `catalogue/Pilot_works_all_versions.csv` is not modified.
- Run the tools from the workspace folder with paths relative to it, so that the files they write hold no path of the computer.
- Commit on the current branch; do not create branches.
- Commit message: a short title line, a blank line, then the body. One line per paragraph or list item, however long: never cut a line by hand.
- **Checked or assumed.** Say which, every time. Never state an unverified fact as verified. A proposal is not a decision: mark it as a proposal.
- **When a point is not settled by the documents, ask the user**; do not decide silently.
- Documents are for researchers from other fields: plain language, short, not addressed to the user. Present works as one table, one row per version, counting versions as defined in `docs/Edition_mapping_method.md`, section 1.
- Deliverables are local files in this folder; nothing online unless asked.
- Requests to libraries: generic client name, no personal or project details.
- Paths contain spaces and accents: quote them.
