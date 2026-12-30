#!/usr/bin/env python3
"""Put a book into library/, take it out again, check it (standard library only).

What library/ holds and for whom: library/README.txt. When each command is used:
skills/read-book/SKILL.md. Nothing else writes in library/.

Usage, from the workspace folder:
    uv run tools/library.py scans <book>             pack the scans, once downloaded and verified
    uv run tools/library.py open <book>              unpack a finished book into its work folder
    uv run tools/library.py check [<book>]           compare what is in library/ with the
                                                     checksums kept in git

A book is finished by its notebook, whose last step calls
    from library import finish
    finish(BOOK, PAGES)
It packs the work folder into library/<book>/. It stops if the notebook or the tools are not
committed and pushed, since ORIGIN.txt names the commit. A corrected book takes the place of the
earlier one; if nothing changed, nothing is written.

The checksums of the files are in notebooks/<book>/checksums.md5, in git, with a copy in
library/<book>/. What the book was before a correction is in the history of git: its notebook,
its tools and its checksums.

Every file is read back from its zip and compared with the original. The same files always
give the same zip.
"""
import hashlib, shutil, subprocess, sys, zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from places import ROOT, library_dir, notebook_dir, source_dir, work_dir
from sources import listed, md5, require

SUMS = "checksums.md5"
SCANS = "sources.zip"
TEXTS = ("text.jsonl", "text.txt")
CONTENT = ("viewer.zip", "reading.zip", *TEXTS)
SHARED = ["tools", "pyproject.toml", "uv.lock", "models.csv"]   # what every book depends on
PACK_TIME = (2026, 1, 1, 0, 0, 0)   # stored for every file, so that packing is repeatable


def recorded(book):
    """The checksums kept in git: {path inside library/<book>/: md5}."""
    path = notebook_dir(book) / SUMS
    if not path.exists():
        return {}
    return {n: s for s, n in (line.split("  ", 1) for line in path.read_text(encoding="utf-8").splitlines())}


def record(book, sums):
    text = "".join(f"{s}  {n}\n" for n, s in sorted(sums.items()))
    for folder in (notebook_dir(book), library_dir(book)):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / SUMS).write_text(text, encoding="utf-8")


def pack(files, target):
    """Pack files ({name in the zip: path}) into target; stop if one does not read back the same."""
    if not files:
        sys.exit(f"nothing to put in {target.name}")
    part = target.with_name(target.name + ".part")
    with zipfile.ZipFile(part, "w") as z:
        for name, path in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=PACK_TIME)
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED if path.suffix in (".html", ".xml") else zipfile.ZIP_STORED
            with open(path, "rb") as f, z.open(info, "w", force_zip64=True) as out:
                shutil.copyfileobj(f, out, 1 << 20)
    with zipfile.ZipFile(part) as z:
        for name, path in files.items():
            h = hashlib.md5()
            with z.open(name) as f:
                for block in iter(lambda: f.read(1 << 20), b""):
                    h.update(block)
            if h.hexdigest() != md5(path):
                sys.exit(f"{target.name}: {name} is not the same in the zip")
    part.replace(target)


def scans(book):
    """Pack the listed scans into library/<book>/sources.zip, unless it is done already."""
    sums = recorded(book)
    if SCANS in sums:
        return
    files = {s.name: s.path for s in require(book, list(listed(book)))}
    library_dir(book).mkdir(parents=True, exist_ok=True)
    pack(files, library_dir(book) / SCANS)
    record(book, {**sums, SCANS: md5(library_dir(book) / SCANS)})


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def commit_of(book):
    """The commit a book is made with; stop if it is not what is on the disk, or not shared."""
    here = f"notebooks/{book}"
    changed = git("status", "--porcelain", "--", here, *SHARED, f":!{here}/{SUMS}", f":!{here}/sample.md5")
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


def finish(book, pages=None):
    """Put the work folder into the library; return a sentence that says what was done."""
    from final_file import read
    if pages is not None:
        sys.exit("only a whole book is finished: set PAGES = None")
    work = work_dir(book)
    names = {row["page"] for row in read(work / "text.jsonl")}
    images = {p.stem for p in (work / "viewer").glob("*.webp")}
    if names != images:
        sys.exit(f"the viewer and the text do not hold the same pages: {sorted(names ^ images)[:10]}")
    commit = commit_of(book)
    scans(book)

    new = library_dir(book) / "new.part"
    shutil.rmtree(new, ignore_errors=True)
    new.mkdir(parents=True)
    pack({f"{book}/{p.name}": p for p in (work / "viewer").iterdir()}, new / "viewer.zip")
    pack({f"{tool}/{p.name}": p for tool in ("eynollah", "kraken") for p in (work / tool).glob("*.xml")},
         new / "reading.zip")
    for text in TEXTS:
        shutil.copyfile(work / text, new / text)
    made = {n: md5(new / n) for n in CONTENT}
    if all(recorded(book).get(n) == s for n, s in made.items()):
        shutil.rmtree(new)
        return f"{book}: the same as already finished, nothing written"

    origin = [f"book: {book}", f"repository: {repository()}", f"commit: {commit}",
              f"made by: notebooks/{book}/notebook.py", f"scans, in {SCANS}:"]
    origin += [f"    {name}  {row['address']}" for name, row in listed(book).items()]
    (new / "ORIGIN.txt").write_text("\n".join(origin) + "\n", encoding="utf-8")
    made["ORIGIN.txt"] = md5(new / "ORIGIN.txt")
    for n in made:
        (new / n).replace(library_dir(book) / n)
    new.rmdir()
    record(book, {**recorded(book), **made})
    (notebook_dir(book) / "sample.md5").unlink(missing_ok=True)   # the whole book has its own checksums
    return f"{book}: finished, in library/. Now commit notebooks/{book}/"


def check(book):
    """Print the state of each file of a book in library/; return the number of damaged ones."""
    sums, folder = recorded(book), library_dir(book)
    here = {n for n in sums if (folder / n).is_file()}
    wrong = [n for n in sorted(here) if md5(folder / n) != sums[n]]
    unknown = [str(p.relative_to(folder)) for p in folder.rglob("*")
               if p.is_file() and str(p.relative_to(folder)) not in sums and p.name != SUMS]
    print(f"{book}: {len(here) - len(wrong)} files good, {len(sums) - len(here)} not here")
    for n in wrong:
        print(f"    DAMAGED {n}")
    for n in unknown:
        print(f"    not in the checksums: {n}")
    return len(wrong)


def open_book(book):
    """Unpack a finished book into its work folder, which must not exist."""
    work, folder, sums = work_dir(book), library_dir(book), recorded(book)
    if work.exists():
        sys.exit(f"notebooks/{book}/work/ exists already: it may hold work in progress")
    if SCANS not in sums:
        sys.exit(f"{book} was never put in the library")
    finished = "text.jsonl" in sums
    for n in (SCANS, *CONTENT) if finished else (SCANS,):
        if not (folder / n).is_file():
            sys.exit(f"library/{book}/{n} is not here: bring it back from the storage")
        if md5(folder / n) != sums[n]:
            sys.exit(f"library/{book}/{n} is not the file listed in git: bring it back from the storage")
    with zipfile.ZipFile(folder / SCANS) as z:
        z.extractall(source_dir(book))
    if finished:
        for name in ("reading.zip", "viewer.zip"):
            with zipfile.ZipFile(folder / name) as z:
                z.extractall(work)
        (work / book).rename(work / "viewer")
        for text in TEXTS:
            shutil.copyfile(folder / text, work / text)
    print(f"notebooks/{book}/work/: {'the finished book' if finished else 'the scans only'}")


def main(argv):
    command, rest = (argv[0], argv[1:]) if argv else (None, [])
    for book in rest[:1]:
        if not notebook_dir(book).is_dir():
            sys.exit(f"no notebooks/{book}/")
    if command == "scans" and len(rest) == 1:
        scans(rest[0])
        print(f"library/{rest[0]}/{SCANS}: recorded. Commit notebooks/{rest[0]}/{SUMS}")
    elif command == "open" and len(rest) == 1:
        open_book(rest[0])
    elif command == "check" and len(rest) < 2:
        books = rest or sorted(p.name for p in (ROOT / "library").iterdir() if p.is_dir())
        sys.exit(1 if sum([check(b) for b in books]) else 0)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
