#!/usr/bin/env python3
"""Make the viewer of a book: each page image with its blocks and lines boxed, its text beside it.

Usage, from the workspace folder:
    uv run tools/viewer.py <book> [<title>]

Reads, in the work folder of the book (tools/places.py), the final file (text.jsonl) and the
page images (pages/<page>.png). Writes there viewer/:
    index.html     one HTML file holding the book's lines and their text, opened by a double
                   click: no server, nothing to install, no internet
    <page>.webp    the pages, reduced to 1,600 pixels wide
The folder can be copied or sent as it is (a zip) to anyone with a web browser.

The pages shown are those that have rows in the final file, in its order. Left, the page
image, a box around each line and a frame around each block (the rectangle around its rows),
with the block's number and its SegmOnto name; right, the text, block by block, each block
with its number and its kind. A block without text (a figure, a printed rule) has its frame
and an empty entry. Passing the mouse over a line on one side brings it to the same height
on the other; a click does so also near the top and bottom of the page.

The viewer is where a person judges a reading (docs/Scan_to_viewer_flow.md).

In a notebook:
    from viewer import make_viewer
"""
import html, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from final_file import FILE, read
from places import ROOT, work_dir

WIDTH = 1600

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root { --bg:#fbfaf7; --ink:#222; --muted:#6b6b6b; --rule:#ddd; --hi:#ffd54a;
  --MainZone:#2f6fdb; --MarginTextZone:#d9342b; --RunningTitleZone:#1f9440; --NumberingZone:#1f9440;
  --QuireMarksZone:#1f9440; --DropCapitalZone:#8e3fb5; --GraphicZone:#8e3fb5; --other:#e08a00; }
* { box-sizing:border-box; }
body { margin:0; font:15px/1.45 Georgia, "Times New Roman", serif; color:var(--ink); background:var(--bg); }
header { position:sticky; top:0; z-index:5; background:#fff; border-bottom:1px solid var(--rule); padding:8px 16px;
  display:flex; flex-wrap:wrap; gap:8px 16px; align-items:center; font-family:system-ui, sans-serif; font-size:14px; }
header h1 { font-size:16px; margin:0; font-weight:600; }
.pages button { font:inherit; border:1px solid var(--rule); background:#fff; border-radius:4px; padding:2px 8px; cursor:pointer; }
.pages button.on { background:var(--ink); color:#fff; border-color:var(--ink); }
label { color:var(--muted); cursor:pointer; }
.fig { width:100%; color:var(--muted); font-size:13px; }
main { display:flex; height:calc(100vh - 76px); }
#imgpane { flex:1 1 55%; overflow:auto; background:#eee; position:relative; padding-bottom:80vh; }
#imgwrap { position:relative; margin:0 auto; }
#imgwrap img { display:block; width:100%; height:auto; }
#imgwrap svg { position:absolute; inset:0; width:100%; height:100%; }
svg rect.frame { fill:none; stroke-width:2; stroke-dasharray:8 5; pointer-events:none; }
svg text { font:600 20px system-ui, sans-serif; paint-order:stroke; stroke:#fff; stroke-width:5px; pointer-events:none; }
.noframes svg .frame, .noframes svg text { display:none; }
svg rect { fill:transparent; stroke-width:3; cursor:pointer; vector-effect:non-scaling-stroke; }
svg rect.on { fill:rgba(255,213,74,.45); stroke-width:4; }
.noboxes svg rect { stroke:transparent !important; }
.noboxes svg rect.on { stroke:#000 !important; }
#textpane { flex:1 1 45%; overflow:auto; padding:12px 20px 80vh; border-left:1px solid var(--rule); background:#fff; }
.block { margin:0 0 14px; padding-left:10px; border-left:4px solid var(--c); }
.block h3 { margin:0 0 2px; font:600 12px system-ui, sans-serif; color:var(--c); text-transform:uppercase; letter-spacing:.04em; }
.ln { padding:1px 4px; border-radius:3px; cursor:pointer; white-space:pre-wrap; min-height:1.45em; }
.ln.HeadingLine { font-weight:600; }
.ln.none { color:var(--muted); font-style:italic; }
.block h3 small { font-weight:400; text-transform:none; letter-spacing:0; }
.ln:hover, .ln.on { background:var(--hi); }
@media (max-width: 800px) { main { flex-direction:column; height:auto; } #imgpane, #textpane { flex:none; height:70vh; } }
</style></head>
<body>
<header>
  <h1>__TITLE__</h1>
  <span class="pages" id="pages"></span>
  <label><input type="checkbox" id="boxes" checked> lines on the image</label>
  <label><input type="checkbox" id="frames" checked> blocks on the image</label>
  <div class="fig">Left: the scan, a box around each line and a dashed frame around each block, with its number and SegmOnto name. Right: its text, block by block. Pass the mouse over a line on either side: the other side moves so that the line stands at the same height.</div>
</header>
<main><div id="imgpane"><div id="imgwrap"><img id="img" alt="page image"><svg id="svg"></svg></div></div>
<div id="textpane"></div></main>
<script>
const BOOK = __DATA__;
const NAMES = {MainZone:"Main text", MarginTextZone:"Margin text", RunningTitleZone:"Running head", NumberingZone:"Page number",
  QuireMarksZone:"Quire marks", DropCapitalZone:"Large initial", GraphicZone:"Figure", TitlePageZone:"Title page", TableZone:"Table",
  CustomZone:"Other"};
const $ = id => document.getElementById(id);
function show(n) {
  const p = BOOK.pages[n];
  document.querySelectorAll(".pages button").forEach((b, k) => b.classList.toggle("on", k === n));
  $("img").src = p.image;
  $("svg").setAttribute("viewBox", `0 0 ${p.width} ${p.height}`);
  $("svg").innerHTML = ""; $("textpane").innerHTML = "";
  let block = null, last = null;
  const svgEl = (tag, attrs) => { const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attrs).forEach(([a, v]) => e.setAttribute(a, v)); return e; };
  const colour = zone => { const base = zone.split(":")[0];
    return `var(--${base in NAMES && base !== "TitlePageZone" && base !== "TableZone" ? base : "other"})`; };
  // the frame of each block: the rectangle around the boxes of its rows, with its number and SegmOnto name
  const frames = new Map();
  p.lines.forEach(l => { if (!l.box) return;
    const [x, y, w, h] = l.box, f = frames.get(l.block) || {zone:l.zone, x0:x, y0:y, x1:x + w, y1:y + h};
    f.x0 = Math.min(f.x0, x); f.y0 = Math.min(f.y0, y); f.x1 = Math.max(f.x1, x + w); f.y1 = Math.max(f.y1, y + h);
    frames.set(l.block, f); });
  frames.forEach((f, n) => {
    const r = svgEl("rect", {x:f.x0 - 4, y:f.y0 - 4, width:f.x1 - f.x0 + 8, height:f.y1 - f.y0 + 8, class:"frame"});
    r.style.stroke = colour(f.zone); $("svg").appendChild(r); });
  p.lines.forEach((l, k) => {
    const [base, sub] = l.zone.split(":");   // a SegmOnto zone, with its subtype if any
    const c = colour(l.zone);
    if (l.block !== last) {
      block = document.createElement("div"); block.className = "block"; block.style.setProperty("--c", c);
      const h = document.createElement("h3"); h.textContent = l.block + " · " + (NAMES[base] || base) + (sub ? ": " + sub : "") + " ";
      const small = document.createElement("small"); small.textContent = l.zone; h.appendChild(small); block.appendChild(h);
      $("textpane").appendChild(block); last = l.block;
    }
    const d = document.createElement("div"); d.className = "ln " + (l.line || "none"); d.id = "t" + k; d.textContent = l.line ? l.text : "(no text)";
    d.onmouseenter = () => hi(k, "text"); d.onclick = () => hi(k, "text", true);
    block.appendChild(d);
    if (l.box) {
      const r = document.createElementNS("http://www.w3.org/2000/svg", "rect");
      const [x, y, w, h] = l.box; Object.entries({x, y, width:w, height:h, id:"r" + k}).forEach(([a, v]) => r.setAttribute(a, v));
      r.style.stroke = c; r.onmouseenter = () => hi(k, "img"); r.onclick = () => hi(k, "img", true);
      $("svg").appendChild(r);
    }
  });
  frames.forEach((f, n) => {
    const t = svgEl("text", {x:f.x0, y:Math.max(f.y0 - 9, 18), class:"frame"}); t.textContent = n + " " + f.zone;
    t.style.fill = colour(f.zone); $("svg").appendChild(t); });
  location.hash = p.name;
}
function hi(k, from, click) {
  document.querySelectorAll(".on").forEach(e => { if (!e.closest(".pages")) e.classList.remove("on"); });
  const t = $("t" + k), r = $("r" + k);
  t && t.classList.add("on"); r && r.classList.add("on");
  if (!t || !r) return;
  // the other side scrolls so that the line stands at the same height on both sides
  const top = (el, pane) => el.getBoundingClientRect().top - $(pane).getBoundingClientRect().top;
  const [mine, other, el, oel] = from === "text" ? ["textpane", "imgpane", t, r] : ["imgpane", "textpane", r, t];
  $(other).scrollTop += top(oel, other) - top(el, mine);
  // near the top or bottom the other side cannot move far enough: on a click, this side moves the rest
  if (click) $(mine).scrollTop += top(el, mine) - top(oel, other);
}
BOOK.pages.forEach((p, n) => { const b = document.createElement("button"); b.textContent = p.name; b.onclick = () => show(n); $("pages").appendChild(b); });
$("boxes").onchange = e => document.body.classList.toggle("noboxes", !e.target.checked);
$("frames").onchange = e => document.body.classList.toggle("noframes", !e.target.checked);
const start = BOOK.pages.findIndex(p => "#" + p.name === location.hash);
show(start < 0 ? 0 : start);
</script></body></html>
"""


def page_size(work, page):
    """Width and height of a page image: from the image, or from eynollah's file if the image
    is no longer there (tools/page_images.py)."""
    from PIL import Image
    png = work / "pages" / f"{page}.png"
    if png.exists():
        return Image.open(png).size
    head = (work / "eynollah" / f"{page}.xml").read_text(encoding="utf-8")[:4000]
    return tuple(int(re.search(rf'{k}="(\d+)"', head).group(1)) for k in ("imageWidth", "imageHeight"))


def make_viewer(book, title=None):
    """Write viewer/ in the work folder of a book; return index.html."""
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    work = work_dir(book)
    folder = work / "viewer"
    folder.mkdir(parents=True, exist_ok=True)
    pages = {}
    for row in read(work / FILE):
        pages.setdefault(row["page"], []).append(row)
    shown = {"title": title or book, "pages": []}
    for name, rows in pages.items():
        width, height = page_size(work, name)
        scale = WIDTH / width
        small = folder / f"{name}.webp"
        if not small.exists():
            im = Image.open(work / "pages" / f"{name}.png").convert("RGB")
            im.resize((WIDTH, round(height * scale)), Image.LANCZOS).save(small, quality=80, method=6)
        lines = [{"block": r["block"], "zone": r["zone"], "line": r["line"], "text": r["text"],
                  "box": [round(v * scale) for v in r["box"]] if r["box"] else None} for r in rows]
        shown["pages"].append({"name": name, "image": small.name, "width": WIDTH, "height": round(height * scale),
                              "lines": lines})
    images = {p["image"] for p in shown["pages"]}
    for old in folder.iterdir():   # the images of pages no longer in the final file
        if old.suffix in (".webp", ".jpg") and old.name not in images:
            old.unlink()
    data = json.dumps(shown, ensure_ascii=False).replace("</", "<\\/")
    index = folder / "index.html"
    index.write_text(PAGE.replace("__TITLE__", html.escape(shown["title"])).replace("__DATA__", data), encoding="utf-8")
    return index


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    index = make_viewer(*sys.argv[1:])
    print(index.relative_to(ROOT))
