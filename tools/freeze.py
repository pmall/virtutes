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
    3. writes library/<book>/ORIGIN.txt: the book, the repository and the commit;
    4. writes library/<book>/checksums.md5: every file of the folder, the scans included;
       and the same list in notebooks/<book>/checksums.md5, to commit;
    5. adds the book to library/index.html and deletes the files made on the way (.work/<book>/).

library/<book>/ is then complete by itself and ready to be copied to a server. To check a copy,
from inside the folder:
    md5sum -c checksums.md5

The tools refuse to change a frozen book. To correct one: delete its ORIGIN.txt, and freeze it
again after the correction.
"""
import hashlib, shutil, subprocess, sys, time

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from final_file import CHECKSUMS, FILE, PLAIN, read
from index_page import make_index
from places import ORIGIN, ROOT, notebook_dir, library_dir, stop_if_frozen, work_dir
from sources import listed, md5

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


def files_of(folder):
    """Every file of the book, sorted; stop if one should not be there."""
    pages = {row["page"] for row in read(folder / FILE)}
    images = {p.stem for p in (folder / "viewer").glob("*.jpg")}
    if pages != images:
        sys.exit(f"viewer/ and {FILE} do not hold the same pages: {sorted(pages ^ images)[:10]}")
    files = sorted(p for p in folder.rglob("*") if p.is_file() and p.name not in (CHECKSUMS, ORIGIN))
    unknown = [str(p.relative_to(folder)) for p in files
               if p.parent not in (folder / "source", folder / "viewer") and p.name not in (FILE, PLAIN)]
    unknown += [p.name for p in files if p.suffix == ".part" or p.parent.suffix == ".parts"]
    if unknown:
        sys.exit(f"not one of the files of a finished book: {unknown[:10]}")
    return files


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

    origin = (f"book: {book}\nrepository: {repository()}\ncommit: {commit}\n"
              f"made by: notebooks/{book}/notebook.py\nto check the files: md5sum -c {CHECKSUMS}\n").encode("utf-8")
    sums = {str(p.relative_to(folder)): md5(p) for p in files_of(folder)}
    for name, row in listed(book).items():
        if sums.get(f"source/{name}") != row["md5"]:
            sys.exit(f"source/{name}: missing, or not the checksum of sources.csv")
    sums[ORIGIN] = hashlib.md5(origin).hexdigest()
    text = "".join(f"{s}  {n}\n" for n, s in sorted(sums.items()))
    (folder / CHECKSUMS).write_text(text, encoding="utf-8")
    (notebook_dir(book) / CHECKSUMS).write_text(text, encoding="utf-8")
    (folder / ORIGIN).write_bytes(origin)   # last: from here on the book is frozen
    make_index("library")
    shutil.rmtree(work_dir(book), ignore_errors=True)
    print(f"library/{book}: {len(sums)} files, frozen. Now commit notebooks/{book}/{CHECKSUMS}")


if __name__ == "__main__":
    main(sys.argv[1:])
