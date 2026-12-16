# Instructions for AI assistants

What the project is: `README.md`, then the documents it lists. This file says how to work here.

## Why this file is strict

Projects die when their context piles up: notes on notes, the same fact in three files, history mixed with rules. Here every piece of information has one place, and what is no longer needed is deleted, not kept "just in case".

## WIP.md

`WIP.md` is the list of what remains to do, in order; the first item is what to do next. Read it first. Every commit leaves it true: remove what is done, add what was discovered.

## Skills (one per task)

Each task has its procedure in `skills/<name>/SKILL.md`; the first lines of that file say when to use it. `.claude/skills/` holds one link per skill. Current skills: `map-editions`, `select-and-download`.

A new skill is a new folder in `skills/` plus its link: `ln -s ../../skills/<name> .claude/skills/<name>`.

## Where each kind of information goes (one place only)

| Information | Place |
|---|---|
| Conclusions the user agreed to add: what the project is, a definition, a method | `docs/` (one topic, one file) |
| How an assistant must act | This file for rules that always apply; a skill for the procedure of one task |
| What remains to do, experiments under way, proposals and open questions | `WIP.md` |
| What a tool does and why | The comment at the top of the script |
| How one book is read and what is fixed in it | Its notebook, `works/<version>/notebook.py` |
| Which version was chosen for a slot, and why | Its row of `works/Pilot_selected_versions.csv` |
| Which versions and copies of a work were looked at, and why each was not taken | The work's document, `docs/selection/<work>.md` |
| Which source files a version works from: size, checksum, address | Its `metadata/sources.csv`, written by the download tools |
| What a version's notebook must produce: the checksum of the final file | Its `metadata/final.md5`, written by `tools/final_file.py` only |
| What was done and when | The git commit message |

Never state the same thing in two places: link to it. Do not write dates, progress or history in `docs/` or `skills/`. Nothing goes into `docs/` without the user's go-ahead: experiments under way, proposals and open questions stay in `WIP.md` until the user agrees to a conclusion. If an agreed change alters a definition, change the document in the same commit.

## Rules

- **Never install anything without asking.** Python and its packages go through `uv` only (`README.md`, "Setting up"); run scripts with `uv run`.
- **`source/` is read-only.** Never modify, rename, unpack in place or delete what a library delivered.
- **What a notebook makes is never edited by hand** (`work/`, `final/`, `viewer/`): change the notebook and run it again.
- **Only the adapting step is the same for every book** (`tools/page_for_kraken.py`), and it holds nothing but what Kraken needs. Every fix proper to a book goes in that book's notebook; do not look for a rule that fits all books.
- **The viewer is the evaluation.** A reading is good when the user, looking at the viewer, says so. Do not judge a reading against a transcription written by an AI.
- **Looking at page images is costly.** Before any step that looks at images, say how many it will take and wait for the go-ahead; one book at a time.
- `works/Pilot_works_all_versions.csv` is not modified.
- Run the tools from the workspace folder with paths relative to it, so that the files they write hold no path of the computer.
- Commit on the current branch; do not create branches.
- Commit message: a short title line, a blank line, then the body. One line per paragraph or list item, however long: never cut a line by hand.
- **Checked or assumed.** Say which, every time. Never state an unverified fact as verified. A proposal is not a decision: mark it as a proposal.
- **When a point is not settled by the documents, ask the user**; do not decide silently.
- Documents are for researchers from other fields: plain language, short, not addressed to the user. Present works as one table, one row per version, counting versions as defined in `docs/Edition_mapping_method.md`, section 1.
- Deliverables are local files in this folder; nothing online unless asked.
- Requests to libraries: generic client name, no personal or project details.
- Paths contain spaces and accents: quote them.
