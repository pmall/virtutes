#!/usr/bin/env python3
"""Adapt the PAGE XML file eynollah wrote for a page, so that Kraken can read its lines.

Usage, from the workspace folder:
    uv run tools/page_for_kraken.py <eynollah's file> <adapted file> <image path>

This is step 3 of the flow (docs/Scan_to_viewer_flow.md): the only processing applied to
every book alike. It holds nothing but what Kraken needs; every fix proper to a book is done
later, in that book's notebook. Eynollah's own file is not touched: the changes are made in
the copy. Four changes:
- the image is named by <image path>, as given: Kraken looks for it from the folder of the
  adapted file, so a path relative to that folder (../pages/p0134.png) keeps the files free
  of any path of the computer they were made on;
- a point of an outline that eynollah put on the very edge of the image (x equal to the
  image's width, y to its height) is brought one pixel inside: Kraken reads a line with such
  a point as nothing (seen on a book whose text runs into the binding);
- the blocks are put in the order of eynollah's reading order: Kraken keeps the order of the
  elements of the file, not the <ReadingOrder> list. A block absent from that list is put
  after the listed block that stands before it in the file;
- each line gets a baseline. Eynollah draws a line as an outline only, and Kraken drops a
  line that has no baseline. The baseline added is a straight stroke from the left end of
  the outline to its right end, a quarter of the outline's height above its bottom at each
  end (about where the letters sit, descenders below).

Kraken then reads the adapted file and writes ALTO:
    kraken -a -f page -i <adapted file> <ALTO file> ocr -m <reading model>

In a notebook:
    from page_for_kraken import adapt
"""
import sys
import xml.etree.ElementTree as ET

NS = "http://schema.primaresearch.org/PAGE/gts/pagecontent/2019-07-15"


def points(el):
    return [tuple(int(float(v)) for v in p.split(",")) for p in el.get("points").split()]


def baseline(outline):
    """A straight baseline for a line given by its outline."""
    xs = [x for x, _ in outline]
    left, right = min(xs), max(xs)
    ends = []
    for x0, x1 in ((left, left + (right - left) * 0.1), (right - (right - left) * 0.1, right)):
        ys = [y for x, y in outline if x0 <= x <= x1]
        ends.append(max(ys) - (max(ys) - min(ys)) * 0.25)
    return f"{left},{round(ends[0])} {right},{round(ends[1])}"


def adapt(source, target, image):
    ET.register_namespace("", NS)
    tree = ET.parse(source)
    ns = tree.getroot().tag[1:].split("}")[0]
    q = lambda name: f"{{{ns}}}{name}"
    page = tree.getroot().find(q("Page"))
    page.set("imageFilename", str(image))
    width, height = int(page.get("imageWidth")), int(page.get("imageHeight"))
    for coords in page.iter(q("Coords")):
        inside = [(min(max(x, 0), width - 1), min(max(y, 0), height - 1)) for x, y in points(coords)]
        coords.set("points", " ".join(f"{x},{y}" for x, y in inside))
    listed = [r.get("regionRef") for r in page.iter(q("RegionRefIndexed"))]
    blocks = [el for el in page if el.tag == q("TextRegion")]
    rank, last = {}, -1
    for el in blocks:  # a block not listed follows the listed block before it in the file
        if el.get("id") in listed:
            last = listed.index(el.get("id"))
        rank[el.get("id")] = last
    place = list(page).index(blocks[0]) if blocks else 0
    for el in blocks:
        page.remove(el)
    for i, el in enumerate(sorted(blocks, key=lambda el: rank[el.get("id")])):
        page.insert(place + i, el)
    for line in page.iter(q("TextLine")):
        coords = line.find(q("Coords"))
        if coords is not None and line.find(q("Baseline")) is None:
            b = ET.Element(q("Baseline"), points=baseline(points(coords)))
            line.insert(list(line).index(coords) + 1, b)
    tree.write(target, encoding="UTF-8", xml_declaration=True)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    adapt(*sys.argv[1:])
