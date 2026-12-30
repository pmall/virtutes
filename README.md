# Virtutes Herbarum

Research project of UCLy (research unit CONFLUENCE: Sciences et Humanités). From historical herbals, extract every statement "plant X, prepared this way, is good for Y", tied to its page and comparable across texts, places and centuries. The pilot covers six European works, from Theophrastus to a 17th-century French herbal.

Each book ends as a small folder that needs nothing else: its scans, a viewer that shows every page beside its text, the text itself, and the checksums ([`library/README.txt`](library/README.txt)). These folders are meant for the university's storage.

This repository holds how they are made: the methods, the tables of versions, the tools, and one notebook per book. With it and the storage, a book can be taken up again on any computer. What is done with the texts afterwards (the database, the plants and their uses) belongs to another repository.

## Setting up

Python and the packages the tools need are managed with [uv](https://docs.astral.sh/uv/), the only program to install by hand (reading a book delivered as a PDF also needs `pdfimages`, from Poppler). [`pyproject.toml`](pyproject.toml) names the Python version and the packages; `uv.lock` records the exact version and checksum of each. From the repository folder:

```bash
uv sync
```

This fetches the right Python if the computer does not have it and installs the packages in `.venv/`, inside the folder. Every script is then run with `uv run`. The model files the tools use are fetched and verified with:

```bash
uv run tools/models.py
```

A book's notebook runs with `uv run notebooks/<book>/notebook.py`, or opens in a browser with `uv run python -m marimo edit notebooks/<book>/notebook.py`. It works on the files of `notebooks/<book>/work/`, which are not in git. For a finished book, copy its folder from the storage into `library/`, then:

```bash
uv run tools/library.py open <book>
```

The whole procedure, from a new book to a stored one: [`skills/read-book/SKILL.md`](skills/read-book/SKILL.md).

## The documents

| To learn about | Read |
|---|---|
| The project, its steps, its vocabulary | [`docs/Project_context.md`](docs/Project_context.md) |
| How all versions of a work are found | [`docs/Edition_mapping_method.md`](docs/Edition_mapping_method.md) |
| How the versions to use are chosen, and what makes scans good enough | [`docs/Version_selection_method.md`](docs/Version_selection_method.md) |
| For each work, the versions and copies looked at, the one taken and why | [`docs/selection/`](docs/selection/) |
| How the scans of a book become text placed on its pages, and a viewer | [`docs/Scan_to_viewer_flow.md`](docs/Scan_to_viewer_flow.md) |
| What a finished book holds, how it is read and checked | [`library/README.txt`](library/README.txt) |
| How the folders are organised, what is in git | [`docs/Folder_structure.md`](docs/Folder_structure.md) |
| Classifying illnesses and remedies (Staub et al. 2015) | [`docs/Staub_2015_classification_summary.md`](docs/Staub_2015_classification_summary.md) |
| Identifying the plants of historical texts (Lardos et al. 2024) | [`docs/Lardos_2024_plant_identification_summary.md`](docs/Lardos_2024_plant_identification_summary.md) |
| The articles relied on | [`references/README.md`](references/README.md) |

## Two kinds of documents, each with one job

- **Documentation** (`README.md`, [`docs/`](docs/)): what the project is and how it is defined. No dates, no progress.
- **Instructions** ([`AGENTS.md`](AGENTS.md), [`skills/`](skills/)): how AI assistants must work here.

History is in git. Each tool is described in its own opening comment, each book's reading in its notebook.
