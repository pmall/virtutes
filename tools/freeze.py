#!/usr/bin/env python3
"""Freeze a finished book: make its files a last time, list them, mark them as final.

Usage, from the workspace folder:
    uv run tools/freeze.py <book>

Before: the notebook has PAGES = None, the whole book was read and judged good, and the
notebook and the tools are committed and pushed. The script then
    1. checks that nothing the book depends on differs from the commit, and that the commit
       is on the shared repository, so that anyone can find it again;
    2. runs the notebook (the pages already read are not read again: after a change of the
       options or of a model, delete .work/<book>/ first);
    3. packs source/ into sources.zip and viewer/ into viewer.zip, reads every file back from
       the zips and compares it with the original;
    4. writes ORIGIN.txt: the book, the repository and the commit; and checksums.md5: every file
       of the folder, with the same list in notebooks/<book>/checksums.md5, to commit;
    5. deletes source/, viewer/ and the files made on the way (.work/<book>/).

library/<book>/ is then six files, complete by themselves, to store anywhere:
    sources.zip  viewer.zip  text.jsonl  text.txt  checksums.md5  ORIGIN.txt
To check a copy, from inside the folder:
    md5sum -c checksums.md5
To see the book: unpack viewer.zip, open index.html in the folder it gives.

The images are already compressed: the zips are for having one file, not for the size. The same
files always give the same zip.

The tools refuse to change a frozen book. To correct one: unpack sources.zip in its folder
(it gives source/ back; the zip comes from the storage if it is no longer here), delete ORIGIN.txt and the two zips, and freeze it again after the correction.
"""
import hashlib, shutil, subprocess, sys, time, zipfile

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from final_file import CHECKSUMS, FILE, PLAIN, read
from places import ORIGIN, ROOT, library_dir, notebook_dir, source_dir, stop_if_frozen, work_dir
from sources import listed, md5

PACK_TIME = (2026, 1, 1, 0, 0, 0)   # stored for every file, so that packing is repeatable
SHARED = ["tools", "pyproject.toml", "uv.lock", "models.csv"]   # what every book depends on


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def commit_of(book):
    """The commit the book is made with; stop if it is not what is on the disk, or not shared."""
    changed = git("status", "--porcelain", "--", f"notebooks/{book}", *SHARED)
    if changed:
        sys.exit(f"commit these first:\n{changed}")
    commit = git("rev-parse", "HEAD")
    if not git("branch", "--remotes", "--contains", commit):
        sys.exit("push the last commit first")
    return commit


def repository():
    """The address of the repository, as a web address."""
    url = git("remote", "get-url", "origin")
    if url.startswith("git@"):
        url = "https://" + url[4:].replace(":", "/", 1)
    return url.removesuffix(".git")


def pack(folder, target, top):
    """Pack the files of a folder into a zip, under the folder name top; read them back and stop
    if one differs."""
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    if not files:
        sys.exit(f"nothing in {folder.relative_to(ROOT)}")
    with zipfile.ZipFile(target, "w") as z:
        for p in files:
            info = zipfile.ZipInfo(f"{top}/{p.relative_to(folder).as_posix()}", date_time=PACK_TIME)
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED if p.suffix in (".html", ".json", ".csv") else zipfile.ZIP_STORED
            with open(p, "rb") as f, z.open(info, "w", force_zip64=True) as out:
                shutil.copyfileobj(f, out, 1 << 20)
    with zipfile.ZipFile(target) as z:
        for p in files:
            h = hashlib.md5()
            with z.open(f"{top}/{p.relative_to(folder).as_posix()}") as f:
                for block in iter(lambda: f.read(1 << 20), b""):
                    h.update(block)
            if h.hexdigest() != md5(p):
                sys.exit(f"{target.name}: {p.name} is not the same in the zip")


def main(argv):
    if len(argv) != 1:
        sys.exit(__doc__)
    book = Path(argv[0]).name
    folder = library_dir(book)
    if not (notebook_dir(book) / "notebook.py").exists():
        sys.exit(f"no notebooks/{book}/notebook.py")
    stop_if_frozen(book)
    commit = commit_of(book)

    start = time.time()
    subprocess.run([sys.executable, str(notebook_dir(book) / "notebook.py")], cwd=ROOT, check=True)
    if not (folder / FILE).exists() or (folder / FILE).stat().st_mtime < start - 1:
        sys.exit("the notebook did not make the whole book: set PAGES = None")

    pages = {row["page"] for row in read(folder / FILE)}
    images = {p.stem for p in (folder / "viewer").glob("*.webp")}
    if pages != images:
        sys.exit(f"viewer/ and {FILE} do not hold the same pages: {sorted(pages ^ images)[:10]}")
    for name, row in listed(book).items():
        path = source_dir(book) / name
        if not path.is_file() or md5(path) != row["md5"]:
            sys.exit(f"source/{name}: missing, or not the checksum of sources.csv")

    pack(source_dir(book), folder / "sources.zip", "source")
    pack(folder / "viewer", folder / "viewer.zip", book)
    origin = (f"book: {book}\nrepository: {repository()}\ncommit: {commit}\n"
              f"made by: notebooks/{book}/notebook.py\n"
              f"to see the book: unpack viewer.zip and open index.html\n"
              f"to check the files: md5sum -c {CHECKSUMS}\n").encode("utf-8")
    sums = {name: md5(folder / name) for name in ("sources.zip", "viewer.zip", FILE, PLAIN)}
    sums[ORIGIN] = hashlib.md5(origin).hexdigest()
    text = "".join(f"{s}  {n}\n" for n, s in sorted(sums.items()))
    (folder / CHECKSUMS).write_text(text, encoding="utf-8")
    (notebook_dir(book) / CHECKSUMS).write_text(text, encoding="utf-8")
    (folder / ORIGIN).write_bytes(origin)   # from here on the book is frozen
    for done in (source_dir(book), folder / "viewer", work_dir(book)):
        shutil.rmtree(done, ignore_errors=True)
    print(f"library/{book}: frozen. Now commit notebooks/{book}/{CHECKSUMS}")


if __name__ == "__main__":
    main(sys.argv[1:])
