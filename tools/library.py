#!/usr/bin/env python3
"""Put a book into library/, take it out again, check it (standard library only).

What library/ holds and for whom: library/README.txt. When each command is used:
skills/read-book/SKILL.md. Nothing else writes in library/.

Usage, from the workspace folder:
    uv run tools/library.py scans <book>             pack the scans, once downloaded and verified
    uv run tools/library.py open <book> [<version>]  unpack a finished book into its work folder
                                                     (the last version if none is given)
    uv run tools/library.py check [<book>]           compare what is in library/ with the
                                                     checksums kept in git

A book is finished by its notebook, whose last step calls
    from library import finish
    finish(BOOK, PAGES)
It packs the work folder as a new version, library/<book>/<date>/. It stops if the notebook or
the tools are not committed and pushed, since ORIGIN.txt names the commit. If nothing changed
since the last version, it makes none.

The checksums of everything ever put in the library for a book are in
notebooks/<book>/checksums.md5, in git, with a copy in library/<book>/. A version never changes:
a correction makes another one. sources.zip is common to all of them.

Every file is read back from its zip and compared with the original. The same files always
give the same zip.
"""
import datetime, hashlib, shutil, subprocess, sys, zipfile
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


def versions(book):
    """The versions of a finished book, the last one last."""
    found = {n.split("/")[0] for n in recorded(book) if "/" in n}
    return sorted(found, key=lambda v: (v[:10], int(v[11:] or 1)))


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
    """Put the work folder into the library as a new version; return a sentence that says so."""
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
    sums, before = recorded(book), versions(book)
    if before and all(sums.get(f"{before[-1]}/{n}") == s for n, s in made.items()):
        shutil.rmtree(new)
        return f"{book}: nothing changed since version {before[-1]}, no new version made"

    today = datetime.date.today().isoformat()
    same_day = sum(v.startswith(today) for v in before)
    version = f"{today}-{same_day + 1}" if same_day else today
    origin = [f"book: {book}", f"version: {version}", f"repository: {repository()}", f"commit: {commit}",
              f"made by: notebooks/{book}/notebook.py", "scans, in ../sources.zip:"]
    origin += [f"    {name}  {row['address']}" for name, row in listed(book).items()]
    (new / "ORIGIN.txt").write_text("\n".join(origin) + "\n", encoding="utf-8")
    made["ORIGIN.txt"] = md5(new / "ORIGIN.txt")
    new.rename(library_dir(book) / version)
    record(book, {**sums, **{f"{version}/{n}": s for n, s in made.items()}})
    (notebook_dir(book) / "sample.md5").unlink(missing_ok=True)   # the whole book has its own checksums
    return f"{book}: version {version} is in library/. Now commit notebooks/{book}/"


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


def open_book(book, version=None):
    """Unpack a finished book into its work folder, which must not exist."""
    work, folder, sums = work_dir(book), library_dir(book), recorded(book)
    if work.exists():
        sys.exit(f"notebooks/{book}/work/ exists already: it may hold work in progress")
    known = versions(book)
    version = version or (known[-1] if known else None)
    if version and version not in known:
        sys.exit(f"no version {version}; there are: {', '.join(known) or 'none'}")
    wanted = [SCANS] + ([f"{version}/{n}" for n in CONTENT] if version else [])
    for n in wanted:
        if n not in sums:
            sys.exit(f"{n} was never put in the library")
        if not (folder / n).is_file():
            sys.exit(f"library/{book}/{n} is not here: bring it back from the storage")
        if md5(folder / n) != sums[n]:
            sys.exit(f"library/{book}/{n} is damaged: bring it back from the storage")
    with zipfile.ZipFile(folder / SCANS) as z:
        z.extractall(source_dir(book))
    if version:
        with zipfile.ZipFile(folder / version / "reading.zip") as z:
            z.extractall(work)
        with zipfile.ZipFile(folder / version / "viewer.zip") as z:
            z.extractall(work)
        (work / book).rename(work / "viewer")
        for text in TEXTS:
            shutil.copyfile(folder / version / text, work / text)
    print(f"notebooks/{book}/work/: {'version ' + version if version else 'the scans only'}")


def main(argv):
    command, rest = (argv[0], argv[1:]) if argv else (None, [])
    for book in rest[:1]:
        if not notebook_dir(book).is_dir():
            sys.exit(f"no notebooks/{book}/")
    if command == "scans" and len(rest) == 1:
        scans(rest[0])
        print(f"library/{rest[0]}/{SCANS}: recorded. Commit notebooks/{rest[0]}/{SUMS}")
    elif command == "open" and len(rest) in (1, 2):
        open_book(*rest)
    elif command == "check" and len(rest) < 2:
        books = rest or sorted(p.name for p in (ROOT / "library").iterdir() if p.is_dir())
        sys.exit(1 if sum([check(b) for b in books]) else 0)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
