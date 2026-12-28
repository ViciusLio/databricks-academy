#!/usr/bin/env python3
"""Assemble the book (book/front, book/chapters, book/back) into HTML, optionally PDF and EPUB.

Usage:
    python book/build_book.py                 # book/_out/libro.html
    python book/build_book.py --pdf           # + PDF, printed by an installed Edge/Chrome (headless)
    python book/build_book.py --epub          # + EPUB 3 (zipfile, stdlib only), not validated with epubcheck
    python book/build_book.py --trim 6in,9in  # paperback trim size (default 6in x 9in, a size KDP.com lists)

Only the standard library plus `markdown` (already in requirements.txt). Nothing installed, nothing deployed.
Look: site/theme.css is inlined as it is (navy/azure/gold, Red Hat Display, VL monogram, .callout .card .joke .terminal
.flow .badge-slide). Only layout and print rules are added here (BOOK_CSS); no new visual component is invented.

Source conventions (see BIBLE.md):
  header block  --- key: value ---   (kind: front|chapter|back, part, chapter, title, modules, shelf_life, ...)
  {{modulo:09}} -> link to modules/09-* in the GitHub repo, {{lab:09}} -> its lab folder, {{cap:3}} -> link to chapter 3.
  <div class="station" id="s-1-1">Stazione 1.1 · modulo 03 · titolo</div> marks a numbered station (feeds the TOC).
"""
from __future__ import annotations

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import uuid
import zipfile
from pathlib import Path
from xml.dom import minidom

import markdown

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
OUT = ROOT / "_out"
THEME = REPO / "site" / "theme.css"
REPO_URL = "https://github.com/ViciusLio/databricks-academy"
SITE_URL = "https://viciuslio.github.io/databricks-academy/"

BOOK_TITLE = "La Grande Opera dei Dati"          # working title, see BIBLE.md
BOOK_SUB = "Il viaggio di Sara dalla selva oscura alla pipeline in produzione"
MD_EXT = ["footnotes", "md_in_html", "tables", "fenced_code", "attr_list", "sane_lists", "nl2br"]
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@400;600;700;800;900&display=swap" rel="stylesheet">'

BOOK_CSS = r"""
/* ---- book layer: layout and print only; components come from site/theme.css ---- */
body{background:#fff;font-family:'Red Hat Display',system-ui,sans-serif;color:var(--dark);line-height:1.55;font-size:10.5pt;hyphens:auto}
.page.book{max-width:none;margin:0;padding:0}
.book p{margin:0 0 2.6mm;text-align:left;color:var(--dark)}
.book h1{font-size:24pt;font-weight:900;line-height:1.1;letter-spacing:-.02em;color:var(--dark-light);margin:0}
.book h2{font-size:14pt;font-weight:900;margin:7mm 0 2mm;color:var(--dark-light);border-bottom:2px solid var(--card);padding-bottom:1.5mm;page-break-after:avoid}
.book h3,.book h4{page-break-after:avoid}
.book a{color:var(--blue);text-decoration:none;overflow-wrap:anywhere}
.book code{font-family:Consolas,'Courier New',monospace;font-size:.86em;background:rgba(26,126,224,.14);padding:0 .25em;border-radius:4px}
.book pre{background:var(--dark);color:#e6edf7;border-radius:8px;padding:3mm 4mm;font-size:8pt;line-height:1.4;white-space:pre-wrap;overflow-wrap:anywhere;page-break-inside:avoid}
.book pre code{background:none;padding:0;color:inherit}
/* cover, monogram */
.cover{page:cover;page-break-after:always;color:#fff;background:linear-gradient(140deg,var(--dark),var(--dark-mid) 60%,var(--dark-light));
       display:flex;flex-direction:column;justify-content:center;padding:0 18mm;min-height:100vh;box-sizing:border-box}
.cover .eyebrow{color:var(--gold);letter-spacing:.2em;text-transform:uppercase;font-size:8pt;font-weight:700}
.cover h1{color:var(--gold);font-size:34pt;margin:6mm 0 4mm}
.cover p.sub{color:var(--blue-light);font-size:12pt;margin:0;text-align:left}
.cover .draft{margin-top:16mm;font-size:8pt;color:var(--gold-light);border:1px dashed var(--gold);border-radius:12px;padding:3mm 4mm}
.vl-mark{display:flex;align-items:center;gap:10px;margin-bottom:14mm}
.vl-box{width:32px;height:32px;background:var(--blue);border-radius:7px;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:900;font-size:13px}
.vl-name{font-size:13px;font-weight:800;color:rgba(255,255,255,.75)}
/* toc */
.toc{page-break-after:always}
.toc ol{list-style:none;margin:0;padding:0}
.toc .part{margin:6mm 0 1.5mm;font-size:8.5pt;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--ochre)}
.toc .ch{margin:1.4mm 0;font-weight:800}
.toc .st{margin:0 0 0 6mm;font-size:9pt;font-weight:600;color:var(--gray)}
.toc a{color:var(--dark)} .toc .st a{color:var(--gray)}
/* sections */
section.unit{page-break-before:always}
.unit-head{border-bottom:3px solid var(--gold);margin-bottom:6mm;padding-bottom:3mm}
.unit-head .eyebrow{font-size:8pt;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--ochre)}
.unit-head h1{margin-top:1.5mm}
.station{margin:8mm 0 3mm;font-size:8.5pt;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--blue);border-top:1px solid var(--card);padding-top:2mm;page-break-after:avoid}
/* epigraph: dark card in the slide palette */
.epigraph{background:linear-gradient(140deg,var(--dark),var(--dark-mid) 60%,var(--dark-light));color:#fff;border-radius:14px;padding:5mm 6mm;margin:0 0 6mm;page-break-inside:avoid}
.epigraph p{color:#fff;margin:0 0 2mm}
.epigraph em{color:#fff}
.epigraph .cite{display:block;font-size:7.5pt;color:var(--blue-light)}
.epigraph a,.epigraph sup a{color:var(--gold)}
.remake{border-top:1px solid rgba(245,178,0,.5);margin-top:3mm;padding-top:3mm}
.remake strong{color:var(--gold)}
/* recurring boxes = theme components: callout.warn (business track), card (under the hood), callout tip (ask the data team), badge-slide */
.book .callout{page-break-inside:avoid;font-size:9.4pt;font-weight:500}
.book .callout h4,.book .card h4{margin:0 0 2mm;font-size:10.5pt}
.book .callout h4{color:var(--gold)}
.book .callout p,.book .callout li{color:#fff!important}
.book .callout a{color:var(--gold-light)}
.book .callout code{background:rgba(255,255,255,.15)}
.book .card{margin:5mm 0;font-size:9.4pt}
.book .card p{font-size:9.4pt!important;line-height:1.5!important;margin:0 0 2mm!important}
.book .badge-slide{page-break-inside:avoid;margin:7mm 0 0}
.book .badge-slide h3{margin:0 0 1.5mm}
.book .badge-slide p{margin:0 0 1mm}
.book .stations-list{font-size:9pt;color:var(--gray);margin:0 0 5mm}
figure{margin:5mm 0;text-align:center;page-break-inside:avoid}
figure svg{max-width:100%;height:auto}
figcaption{font-size:8pt;color:var(--gray);margin-top:1.5mm}
/* footnotes at the end of each unit */
.footnote{margin-top:8mm;border-top:1px solid #C7D6EA;padding-top:2mm;font-size:7.4pt;line-height:1.35;color:var(--gray)}
.footnote hr{display:none} .footnote ol{padding-left:5mm;margin:0} .footnote li{margin-bottom:1mm} .footnote p{margin:0;color:var(--gray)}
.footnote-backref{display:none}
sup a{font-size:.75em;color:var(--ochre);font-weight:700}
.slot{border:1px dashed var(--ochre);border-radius:12px;padding:4mm;color:var(--ochre)}
table{font-size:9pt}
@media screen{.page.book{max-width:760px;margin:0 auto;padding:24px}.cover{min-height:70vh;border-radius:18px}}
@page{size:%(w)s %(h)s;margin:%(mt)s %(mo)s %(mb)s %(mi)s}
@page:left{margin:%(mt)s %(mi)s %(mb)s %(mo)s;@top-left{content:"%(title)s";font:7.5pt 'Red Hat Display',sans-serif;color:#50607A;letter-spacing:.08em;text-transform:uppercase}@bottom-left{content:counter(page);font:9pt 'Red Hat Display',sans-serif;color:#50607A}}
@page:right{@top-right{content:"%(title)s";font:7.5pt 'Red Hat Display',sans-serif;color:#50607A;letter-spacing:.08em;text-transform:uppercase}@bottom-right{content:counter(page);font:9pt 'Red Hat Display',sans-serif;color:#50607A}}
@page:first{margin:0;@top-left{content:none}@top-right{content:none}@bottom-left{content:none}@bottom-right{content:none}}
@media print{.cover{min-height:%(h)s;width:%(w)s}.page.book{padding:0}}
"""


def parse(path: Path) -> tuple[dict, str]:
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", raw, re.S)
    meta: dict[str, str] = {}
    body = raw
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = raw[m.end():]
    return meta, body


def module_dir(num: str) -> Path | None:
    hits = sorted((REPO / "modules").glob(f"{num}-*"))
    return hits[0] if hits else None


def expand_refs(body: str, cap_ids: dict[str, str]) -> str:
    def mod(m: re.Match) -> str:
        d = module_dir(m.group(2))
        if not d:
            return f"modulo {m.group(2)} (in scrittura, non ancora nel repo)"
        sub = "/lab" if m.group(1) == "lab" else ""
        label = "lab del modulo" if m.group(1) == "lab" else "modulo"
        return f"[{label} {m.group(2)}]({REPO_URL}/tree/main/modules/{d.name}{sub})"
    body = body.replace("{{REPO}}", REPO_URL).replace("{{SITE}}", SITE_URL)
    body = re.sub(r"\{\{(modulo|lab):(\d\d)\}\}", mod, body)
    body = re.sub(r"\{\{cap:(\w+)\}\}", lambda m: (f"[capitolo {m.group(1)}](#{cap_ids[m.group(1)]})" if m.group(1) in cap_ids else f"capitolo {m.group(1)}"), body)
    return body


def inline_svgs(body: str, base: Path) -> str:
    def repl(m: re.Match) -> str:
        alt, rel = m.group(1), m.group(2)
        p = (base / rel).resolve()
        if not p.exists():
            return f'<div class="slot">[figura mancante: {html.escape(rel)}]</div>'
        svg = re.sub(r"<\?xml.*?\?>", "", p.read_text(encoding="utf-8")).strip()
        return f'\n<figure markdown="0">{svg}<figcaption>{html.escape(alt)}</figcaption></figure>\n'
    return re.sub(r"!\[([^\]]*)\]\(([^)]+\.svg)\)", repl, body)


class Unit:
    def __init__(self, path: Path, idx: int, cap_ids: dict[str, str]):
        self.meta, body = parse(path)
        self.kind = self.meta.get("kind", "chapter")
        self.uid = f"u{idx:02d}"
        md = markdown.Markdown(extensions=MD_EXT, extension_configs={"footnotes": {"BACKLINK_TITLE": "", "SEPARATOR": "-"}})
        out = md.convert(inline_svgs(expand_refs(body, cap_ids), path.parent))
        out = re.sub(r'(id|href)="(#?)(fn|fnref)([:-])', lambda m: f'{m.group(1)}="{m.group(2)}{self.uid}-{m.group(3)}{m.group(4)}', out)
        self.stations = re.findall(r'<div class="station" id="([^"]+)">(.*?)</div>', out)
        label = self.meta.get("label", "")
        self.title = self.meta.get("title", "Senza titolo")
        eyebrow = " · ".join(x for x in (self.meta.get("part", ""), label) if x)
        head = (f'<header class="unit-head"><div class="eyebrow">{html.escape(eyebrow)}</div>'
                f'<h1>{html.escape(self.title)}</h1></header>')
        self.html = f'<section class="unit {self.kind}" id="{self.uid}">{head}{out}</section>'


def collect() -> list[Path]:
    files: list[Path] = []
    for sub in ("front", "chapters", "back"):
        files += sorted((ROOT / sub).glob("[0-9][0-9]*-*.md"))
    return files


def build(trim: tuple[str, str]) -> tuple[str, str, list[Unit]]:
    files = collect()
    cap_ids: dict[str, str] = {}
    for i, f in enumerate(files, 1):
        meta, _ = parse(f)
        if "ref" in meta:
            cap_ids[meta["ref"]] = f"u{i:02d}"
    units = [Unit(f, i, cap_ids) for i, f in enumerate(files, 1)]
    toc, last = [], None
    for u in units:
        part = u.meta.get("part", "")
        if part and part != last:
            last = part
            toc.append(f'<li class="part">{html.escape(part)}</li>')
        toc.append(f'<li class="ch"><a href="#{u.uid}">{html.escape((u.meta.get("label", "") + ": ") if u.meta.get("label") else "")}{html.escape(u.title)}</a></li>')
        for sid, text in u.stations:
            toc.append(f'<li class="st"><a href="#{sid}">{re.sub("<[^>]+>", "", text)}</a></li>')
    cover = (f'<div class="cover"><div class="vl-mark"><div class="vl-box">VL</div><span class="vl-name">Databricks Academy</span></div>'
             f'<div class="eyebrow">Edizione di prova, Fase 1</div><h1>{html.escape(BOOK_TITLE)}</h1><p class="sub">{html.escape(BOOK_SUB)}</p>'
             f'<div class="draft">Bozza di lavoro. Titolo non definitivo. Nessun lab è stato eseguito su un workspace. '
             f'Bozza scritta con un modello di intelligenza artificiale: vedi la Nota sul metodo.</div></div>')
    toc_html = f'<nav class="toc"><h1>Indice</h1><ol>{"".join(toc)}</ol></nav>'
    w, h = trim
    bcss = BOOK_CSS
    for k, v in {"w": w, "h": h, "mt": "18mm", "mb": "20mm", "mi": "16mm", "mo": "13mm", "title": BOOK_TITLE}.items():
        bcss = bcss.replace(f"%({k})s", v)
    css = THEME.read_text(encoding="utf-8") + bcss
    body = f'<div class="page book">{cover}{toc_html}{"".join(u.html for u in units)}</div>'
    doc = (f'<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           f'<title>{html.escape(BOOK_TITLE)}</title>{FONTS}<style>{css}</style></head><body>{body}</body></html>')
    return doc, css, units


# ---------------------------------------------------------------- EPUB
def make_epub(units: list[Unit], css: str, path: Path) -> None:
    css = re.sub(r"@page[^{]*\{(?:[^{}]|\{[^{}]*\})*\}", "", css)   # strip print-only @page rules
    css = re.sub(r"@media print\{.*?\}\}", "", css, flags=re.S)
    book_id = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, REPO_URL + "/book"))
    def xhtml(title: str, inner: str) -> str:
        return ('<?xml version="1.0" encoding="utf-8"?><!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="it">'
                f'<head><meta charset="utf-8"/><title>{html.escape(title)}</title><link rel="stylesheet" href="style.css"/></head><body><div class="page book">{inner}</div></body></html>')
    items, spine, nav = [], [], []
    files: dict[str, str] = {}
    for u in units:
        name = f"{u.uid}.xhtml"
        files[name] = xhtml(u.title, u.html)
        items.append(f'<item id="{u.uid}" href="{name}" media-type="application/xhtml+xml"/>')
        spine.append(f'<itemref idref="{u.uid}"/>')
        nav.append(f'<li><a href="{name}">{html.escape((u.meta.get("label", "") + ": ") if u.meta.get("label") else "")}{html.escape(u.title)}</a></li>')
    files["nav.xhtml"] = ('<?xml version="1.0" encoding="utf-8"?><!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="it">'
                          f'<head><meta charset="utf-8"/><title>Indice</title></head><body><nav epub:type="toc"><h1>Indice</h1><ol>{"".join(nav)}</ol></nav></body></html>')
    opf = ('<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bid">'
           f'<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="bid">{book_id}</dc:identifier>'
           f'<dc:title>{html.escape(BOOK_TITLE)}</dc:title><dc:language>it</dc:language>'
           '<meta property="dcterms:modified">2026-12-28T00:00:00Z</meta></metadata><manifest>'
           '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
           '<item id="css" href="style.css" media-type="text/css"/>' + "".join(items) + '</manifest><spine>' + "".join(spine) + '</spine></package>')
    bad = []
    for n, x in files.items():
        try:
            minidom.parseString(x.encode("utf-8"))
        except Exception as e:                 # noqa: BLE001
            bad.append(f"{n}: {e}")
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
        z.writestr("OEBPS/content.opf", opf)
        z.writestr("OEBPS/style.css", css)
        for n, x in files.items():
            z.writestr(f"OEBPS/{n}", x)
    print(f"EPUB: {path} ({len(units)} unità; XML ben formato: {'sì' if not bad else 'NO'}; non validato con epubcheck)")
    for b in bad:
        print("  ", b)


# ---------------------------------------------------------------- PDF
def find_browser() -> str | None:
    for name in ("msedge", "chrome", "google-chrome", "chromium", "chromium-browser"):
        p = shutil.which(name)
        if p:
            return p
    for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if os.path.exists(p):
            return p
    return None


def make_pdf(html_path: Path, pdf_path: Path) -> bool:
    b = find_browser()
    if not b:
        print("PDF: nessun browser Chromium trovato. Apri libro.html e stampa su PDF, oppure installa Edge/Chrome.")
        return False
    cmd = [b, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf_path}", html_path.as_uri()]
    try:
        subprocess.run(cmd, check=True, timeout=180, capture_output=True)
    except (subprocess.SubprocessError, OSError) as e:
        print(f"PDF: fallito ({e})")
        return False
    ok = pdf_path.exists() and pdf_path.stat().st_size > 0
    print(f"PDF: {'creato' if ok else 'non creato'} con {Path(b).name}: {pdf_path}")
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--epub", action="store_true")
    ap.add_argument("--trim", default="6in,9in", help="larghezza,altezza della pagina (default 6in,9in)")
    a = ap.parse_args()
    trim = tuple(a.trim.split(","))  # type: ignore[assignment]
    if not collect():
        print("Nessun file in book/front, book/chapters, book/back", file=sys.stderr)
        return 1
    OUT.mkdir(exist_ok=True)
    doc, css, units = build(trim)  # type: ignore[arg-type]
    hp = OUT / "libro.html"
    hp.write_text(doc, encoding="utf-8")
    print(f"HTML: {hp} ({len(units)} unità)")
    if a.pdf:
        make_pdf(hp, OUT / "libro.pdf")
    if a.epub:
        make_epub(units, css, OUT / "libro.epub")
    return 0


if __name__ == "__main__":
    sys.exit(main())
