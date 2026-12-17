#!/usr/bin/env python3
"""Run eynollah and Kraken on the page images of a version (steps 2 to 4 of the flow).

docs/Scan_to_viewer_flow.md describes the steps. A book's notebook calls the two functions:

    from read_pages import layout, reading
    layout(VDIR, pages)                         # step 2: work/eynollah/<page>.xml (PAGE XML)
    reading(VDIR, pages, "PP-OCRv6 (medium)")   # steps 3 and 4: work/kraken_in/<page>.xml,
                                                # then work/kraken/<page>.xml (ALTO)

pages is the list of page names (p0134: the image work/pages/p0134.png). The models are
those of models.csv, asked by name (tools/models.py).

A page whose file is already there is not made again: a run that stops (a whole book takes
hours) goes on from where it stopped. So after changing the options or the model, delete
work/eynollah/ or work/kraken/ of the version first, or the old files stay.

Both programs are started from the workspace folder with paths relative to it, so that
their files hold no path of the computer. They are started through Python (not through the
commands "eynollah" and "kraken" of .venv/bin), which works wherever the workspace folder is.

Eynollah is given all the pages at once, in a folder of links (work/eynollah_in/, removed
afterwards), and Kraken all the pages in one command: the models are loaded once.

Not a command.
"""
import os, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from models import eynollah_models, model_path
from page_for_kraken import adapt

ROOT = Path(__file__).resolve().parents[1]
LAYOUT_MODELS = "eynollah layout models (v0.9.1)"
FULL_LAYOUT = ("-fl",)  # eynollah also names headings and large initials
BATCH = 50              # pages given to Kraken in one command


def run(program, args):
    """Start eynollah or Kraken from the workspace folder; stop if it fails."""
    start = {"eynollah": "from eynollah.cli import main; main()",
             "kraken": "from kraken.kraken import cli; cli()"}[program]
    code = f"import sys; sys.argv[0] = {program!r}; {start}"
    done = subprocess.run([sys.executable, "-c", code, *map(str, args)], cwd=ROOT,
                          stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if done.returncode:
        sys.exit(f"{program} failed:\n{done.stderr[-3000:]}")


def layout(vdir, pages, options=FULL_LAYOUT):
    """Step 2. Eynollah's layout of each page; return the PAGE XML files, in the order of pages."""
    vdir = Path(vdir).resolve().relative_to(ROOT)
    out = vdir / "work" / "eynollah"
    (ROOT / out).mkdir(parents=True, exist_ok=True)
    todo = [p for p in pages if not (ROOT / out / f"{p}.xml").exists()]
    if todo:
        links = ROOT / vdir / "work" / "eynollah_in"
        shutil.rmtree(links, ignore_errors=True)
        links.mkdir()
        for p in todo:
            os.symlink(os.path.join("..", "pages", f"{p}.png"), links / f"{p}.png")
        try:
            run("eynollah", ["-m", eynollah_models(LAYOUT_MODELS).relative_to(ROOT), "layout", *options,
                             "-di", vdir / "work" / "eynollah_in", "-o", out])
        finally:
            shutil.rmtree(links, ignore_errors=True)
    missing = [p for p in pages if not (ROOT / out / f"{p}.xml").exists()]
    if missing:
        sys.exit(f"eynollah gave no layout for: {' '.join(missing)}")
    return [ROOT / out / f"{p}.xml" for p in pages]


def reading(vdir, pages, model):
    """Steps 3 and 4. Adapt each page's layout for Kraken, then Kraken reads its lines;
    return the ALTO files, in the order of pages."""
    vdir = Path(vdir).resolve().relative_to(ROOT)
    adapted, out = vdir / "work" / "kraken_in", vdir / "work" / "kraken"
    for folder in (adapted, out):
        (ROOT / folder).mkdir(parents=True, exist_ok=True)
    todo = [p for p in pages if not (ROOT / out / f"{p}.xml").exists()]
    for p in todo:
        adapt(ROOT / vdir / "work" / "eynollah" / f"{p}.xml", ROOT / adapted / f"{p}.xml",
              f"../pages/{p}.png")
    for i in range(0, len(todo), BATCH):
        pairs = [a for p in todo[i:i + BATCH] for a in ("-i", adapted / f"{p}.xml", out / f"{p}.xml")]
        run("kraken", ["-a", "-f", "page", *pairs, "ocr", "-m", model_path(model).relative_to(ROOT)])
    missing = [p for p in pages if not (ROOT / out / f"{p}.xml").exists()]
    if missing:
        sys.exit(f"Kraken gave no reading for: {' '.join(missing)}")
    return [ROOT / out / f"{p}.xml" for p in pages]
