#!/usr/bin/env python3
"""Fetch the model files listed in models.csv, and verify them (standard library only).

Usage, from the workspace folder:
    uv run tools/models.py

models.csv has one row per model file: name, role, file, bytes, md5, address. The name is
unique; a notebook asks for a model by it. The address is the DOI of the exact version of
the model on Zenodo, a public research archive (https://doi.org/10.5281/zenodo.<record>);
the file is kept in models/<record>/<file> (not in git: it can be fetched again). A file
already there is only verified; a missing one is downloaded, then verified. A file whose
size or checksum is not the listed one stops the command; a downloaded one is removed first.

A zip (eynollah's models come as one) is unpacked beside itself once verified.

In a notebook:
    from models import model_path, eynollah_models
    reader = model_path("PP-OCRv6 (medium)")                    # the file
    zoo = eynollah_models("eynollah layout models (v0.9.1)")    # the folder to give eynollah with -m
"""
import csv, hashlib, re, sys, urllib.request, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def models():
    """The rows of models.csv, by name."""
    with open(ROOT / "models.csv", newline="", encoding="utf-8") as f:
        return {r["name"]: r for r in csv.DictReader(f)}


def model_path(name):
    """Where a listed model file is."""
    row = models()[name]
    record = re.search(r"zenodo\.(\d+)$", row["address"])
    if not record:
        sys.exit(f"{name}: the address is not a Zenodo DOI: {row['address']}")
    return ROOT / "models" / record.group(1) / row["file"]


def eynollah_models(name):
    """The folder to give eynollah with -m: the one that holds models_eynollah/, the folder
    inside the listed zip."""
    return model_path(name).parent


def main(argv):
    if argv:
        sys.exit(__doc__)
    for name, row in models().items():
        path = model_path(name)
        fetched = False
        if not path.exists():
            url = f"https://zenodo.org/records/{path.parent.name}/files/{row['file']}?download=1"
            path.parent.mkdir(parents=True, exist_ok=True)
            part = path.with_suffix(path.suffix + ".part")
            req = urllib.request.Request(url, headers={"User-Agent": "generic-client"})
            with urllib.request.urlopen(req) as r, open(part, "wb") as out:
                while block := r.read(1 << 20):
                    out.write(block)
            part.rename(path)
            fetched = True
        if path.stat().st_size != int(row["bytes"]) or md5(path) != row["md5"]:
            if fetched:
                path.unlink()
            sys.exit(f"{path}: not the listed file (size or checksum)")
        if path.suffix == ".zip":
            with zipfile.ZipFile(path) as z:
                if not all((path.parent / n).exists() for n in z.namelist()):
                    z.extractall(path.parent)
        print(f"ok  {row['role']:<8} {name}" + ("  (downloaded)" if fetched else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
