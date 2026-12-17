#!/usr/bin/env python3
"""Make the page images of a version from its source files (needs Pillow).

Usage, from the workspace folder:
    uv run tools/page_images.py <version folder> <file in source/> <first> [<last>] [--prefix p]

Writes works/<version>/work/pages/<prefix><number>.png for each image from <first> to <last>
(p0134.png). The image is taken as the library delivered it and written without loss:
nothing is resized, straightened or cleaned. A page already there is not made again.

<number> is the position of the image in its file: the number at the end of the image's name
in an archive (b31364317_0134.jp2 and 0134.jpg are image 134), the page of a PDF. It is not
the printed page number. A book in several files gives each its own prefix (--prefix v2_p).
A PDF needs the program pdfimages (Poppler). source/ is only read.

In a notebook:
    from page_images import page_image          # one image, as a Pillow image
    from page_images import make_pages          # the files, as the command does
    from page_images import image_numbers       # the numbers of all the images of a file
"""
import io, re, subprocess, sys, tempfile, zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
Image.MAX_IMAGE_PIXELS = None  # the largest scans are over Pillow's safety limit


def page_image(source, number):
    """Image <number> of a source file (a zip of page images, or a PDF), as a Pillow image."""
    source = Path(source)
    if source.suffix == ".pdf":
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["pdfimages", "-png", "-f", str(number), "-l", str(number), str(source),
                            f"{tmp}/p"], check=True)
            found = sorted(Path(tmp).glob("*.png"), key=lambda p: p.stat().st_size)
            if not found:
                sys.exit(f"no image on page {number} of {source.name}")
            image = Image.open(found[-1])  # the full-page image is the largest
            image.load()
            return image
    with zipfile.ZipFile(source) as z:
        names = [n for n in z.namelist()
                 if (m := re.search(r"(?:^|[_/])(\d+)\.(jp2|jpg)$", n)) and int(m.group(1)) == int(number)]
        if len(names) != 1:
            sys.exit(f"{len(names)} images numbered {number} in {source.name}")
        image = Image.open(io.BytesIO(z.read(names[0])))
        image.load()
        return image


def image_numbers(source):
    """The numbers of the images of a source file (a zip of page images), in order."""
    with zipfile.ZipFile(source) as z:
        return sorted(int(m.group(1)) for n in z.namelist()
                      if (m := re.search(r"(?:^|[_/])(\d+)\.(jp2|jpg)$", n)))


def make_pages(version, file, first, last=None, prefix="p"):
    """Write the page images <first> to <last> of one source file; return their paths."""
    vdir = ROOT / "works" / Path(version).name
    out = vdir / "work" / "pages"
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for number in range(int(first), int(last or first) + 1):
        path = out / f"{prefix}{number:04d}.png"
        if not path.exists():
            page_image(vdir / "source" / file, number).save(path)
        paths.append(path)
    return paths


def main(argv):
    prefix = "p"
    if "--prefix" in argv:
        i = argv.index("--prefix")
        prefix, argv = argv[i + 1], argv[:i] + argv[i + 2:]
    if len(argv) not in (3, 4):
        sys.exit(__doc__)
    for path in make_pages(argv[0], argv[1], argv[2], argv[3] if len(argv) == 4 else None, prefix):
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
