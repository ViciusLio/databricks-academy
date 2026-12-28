#!/usr/bin/env python3
"""Assemble book/chapters/*.md into one print-friendly HTML book (and, if a browser is found, a PDF).

Usage:
    python book/build_book.py            # writes book/_out/libro.html
    python book/build_book.py --pdf      # also tries a headless Chromium-family browser (Edge/Chrome) already on the machine

Needs only what requirements.txt already lists (markdown). Nothing is installed and nothing is deployed.
Look: navy / azure / gold, same palette as site/theme.css (colours copied as CSS variables, theme.css itself is untouched).
"""
from __future__ import annotations

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
CHAPTERS = ROOT / "chapters"
FIGURES = ROOT / "figures"
OUT = ROOT / "_out"

BOOK_TITLE = "La Grande Opera dei Dati"          # working title, see BIBLE.md
BOOK_SUB = "Il viaggio di Sara dalla selva oscura alla pipeline in produzione"
MD_EXT = ["footnotes", "md_in_html", "tables", "fenced_code", "attr_list", "sane_lists", "nl2br"]

CSS = r"""
:root{--dark:#030D1E;--dark-mid:#071D38;--dark-light:#0C2E58;--blue:#1A7EE0;--blue-light:#48A8FF;
      --ochre:#D08828;--gold:#F5B200;--bg:#F3F8FE;--card:#E4EEF9;--gray:#50607A}
@page{size:A5;margin:18mm 15mm 20mm 15mm;
      @top-center{content:"%(title)s";font:8pt 'Red Hat Display',Helvetica,Arial,sans-serif;color:#50607A;letter-spacing:.08em;text-transform:uppercase}
      @bottom-center{content:counter(page);font:9pt 'Red Hat Display',Helvetica,Arial,sans-serif;color:#50607A}}
@page cover{margin:0;@top-center{content:none}@bottom-center{content:none}}
@page chapter{@top-center{content:"%(title)s"}}
@page{ }
html{font-size:10.2pt}
body{font-family:Georgia,'Iowan Old Style','Times New Roman',serif;color:#030D1E;line-height:1.5;margin:0;background:#fff;
     hyphens:auto;-webkit-hyphens:auto;widows:2;orphans:2}
h1,h2,h3,h4,.eyebrow,.cite,.box h4,.toc a,.footnote{font-family:'Red Hat Display',Helvetica,Arial,sans-serif}
/* cover */
.cover{page:cover;page-break-after:always;height:210mm;width:148mm;background:linear-gradient(140deg,var(--dark),var(--dark-mid) 60%%,var(--dark-light));
       color:#fff;display:flex;flex-direction:column;justify-content:center;padding:0 16mm;box-sizing:border-box}
.cover .eyebrow{color:var(--gold);letter-spacing:.2em;text-transform:uppercase;font-size:8pt;font-weight:700}
.cover h1{font-size:30pt;line-height:1.05;margin:6mm 0 4mm;font-weight:900;letter-spacing:-.02em}
.cover h1 span{color:var(--gold)}
.cover p{font:11pt 'Red Hat Display',Helvetica,sans-serif;color:var(--blue-light);margin:0}
.cover .draft{margin-top:18mm;border:1px dashed var(--gold);padding:3mm 4mm;color:var(--gold);font-size:8pt}
/* toc */
.toc{page-break-after:always}
.toc h2{font-size:18pt;color:var(--dark-light)}
.toc ol{list-style:none;padding:0;margin:0}
.toc li{margin:2.4mm 0;font-size:10pt}
.toc .part{margin-top:6mm;font-weight:800;color:var(--ochre);text-transform:uppercase;font-size:8pt;letter-spacing:.12em}
.toc a{color:var(--dark);text-decoration:none}
/* chapter */
section.chapter{page:chapter;page-break-before:always}
.chapter-head{border-bottom:2px solid var(--gold);margin-bottom:6mm;padding-bottom:3mm}
.chapter-head .eyebrow{color:var(--ochre);font-size:8pt;font-weight:700;letter-spacing:.14em;text-transform:uppercase}
.chapter-head h1{font-size:21pt;line-height:1.1;margin:2mm 0 0;color:var(--dark-light);font-weight:900;letter-spacing:-.02em}
h2{font-size:13pt;color:var(--dark-light);margin:7mm 0 2mm;page-break-after:avoid}
h3{font-size:11pt;page-break-after:avoid}
p{margin:0 0 2.6mm;text-align:justify}
code{font-family:Consolas,'Courier New',monospace;font-size:.88em;background:rgba(26,126,224,.12);padding:0 .25em;border-radius:3px}
pre{background:var(--dark);color:#e6edf7;border-radius:6px;padding:3mm 4mm;font-size:8pt;line-height:1.4;overflow-wrap:anywhere;white-space:pre-wrap;page-break-inside:avoid}
pre code{background:none;padding:0;color:inherit}
a{color:var(--blue);text-decoration:none;overflow-wrap:anywhere}
/* epigraph */
.epigraph{background:linear-gradient(140deg,var(--dark),var(--dark-mid));color:#fff;border-radius:8px;padding:5mm 6mm;margin:0 0 7mm;page-break-inside:avoid}
.epigraph p{text-align:left;margin:0 0 2mm;font-style:normal}
.epigraph em{color:#fff}
.epigraph .cite{display:block;font-size:7.5pt;color:var(--blue-light);letter-spacing:.04em}
.epigraph a{color:var(--gold)}
.remake{border-top:1px solid rgba(245,178,0,.5);margin-top:3mm;padding-top:3mm}
.remake strong{color:var(--gold)}
/* figure */
figure{margin:5mm 0;text-align:center;page-break-inside:avoid}
figure svg,figure img{max-width:100%%;height:auto}
figcaption{font:8pt 'Red Hat Display',Helvetica,sans-serif;color:var(--gray);margin-top:1.5mm}
/* side layers */
.box{border-radius:8px;padding:3.5mm 5mm;margin:5mm 0;page-break-inside:avoid;font-size:9.2pt}
.box h4{margin:0 0 2mm;font-size:10pt}
.box p{text-align:left}
.box.smanetta{background:#FFF7DB;border-left:4px solid var(--gold)}
.box.smanetta h4{color:#7A5800}
.box.cofano{background:var(--card);border-left:4px solid var(--blue)}
.box.cofano h4{color:var(--dark-light)}
/* footnotes (kept at the end of each chapter) */
.footnote{margin-top:8mm;border-top:1px solid #C7D6EA;padding-top:2mm;font-size:7.4pt;line-height:1.35;color:var(--gray)}
.footnote hr{display:none}
.footnote ol{padding-left:5mm;margin:0}
.footnote li{margin-bottom:1mm}
.footnote p{text-align:left;margin:0}
sup a{font-family:'Red Hat Display',Helvetica,sans-serif;font-size:.75em;color:var(--ochre);font-weight:700}
.footnote-backref{display:none}
.slot{border:1px dashed var(--ochre);padding:4mm;color:var(--ochre)}
@media screen{body{max-width:150mm;margin:0 auto;padding:10mm}.cover{height:210mm}}
"""


def parse_chapter(path: Path) -> tuple[dict, str]:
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


def inline_svgs(body: str) -> str:
    """Replace ![alt](../figures/x.svg) with <figure> + inline SVG (self-contained HTML, prints crisply)."""
    def repl(m: re.Match) -> str:
        alt, rel = m.group(1), m.group(2)
        svg_path = (CHAPTERS / rel).resolve()
        if not svg_path.exists():
            return f'<div class="slot">[figura mancante: {html.escape(rel)}]</div>'
        svg = svg_path.read_text(encoding="utf-8")
        svg = re.sub(r"<\?xml.*?\?>", "", svg).strip()
        return f'\n<figure markdown="0">{svg}<figcaption>{html.escape(alt)}</figcaption></figure>\n'
    return re.sub(r"!\[([^\]]*)\]\(([^)]+\.svg)\)", repl, body)


def render_chapter(meta: dict, body: str, idx: int) -> str:
    md = markdown.Markdown(extensions=MD_EXT, extension_configs={"footnotes": {"BACKLINK_TITLE": "", "SEPARATOR": "-"}})
    out = md.convert(inline_svgs(body))
    # make footnote ids unique across chapters (each chapter restarts its numbering at 1)
    pfx = f"c{idx:02d}"
    out = re.sub(r'(id|href)="(#?)(fn|fnref)([:-])', lambda m: f'{m.group(1)}="{m.group(2)}{pfx}-{m.group(3)}{m.group(4)}', out)
    num = meta.get("chapter", str(idx))
    head = (f'<header class="chapter-head"><div class="eyebrow">{html.escape(meta.get("part", ""))} · capitolo {html.escape(num)}'
            f'</div><h1>{html.escape(meta.get("title", "Senza titolo"))}</h1></header>')
    return f'<section class="chapter" id="{pfx}">{head}{out}</section>'


def build_html(chapters: list[Path]) -> str:
    rendered, toc_items, last_part = [], [], None
    for i, p in enumerate(chapters, 1):
        meta, body = parse_chapter(p)
        rendered.append(render_chapter(meta, body, i))
        if meta.get("part") != last_part:
            last_part = meta.get("part")
            toc_items.append(f'<li class="part">{html.escape(last_part or "")}</li>')
        toc_items.append(f'<li><a href="#c{i:02d}">{html.escape(meta.get("chapter", str(i)))}. {html.escape(meta.get("title", ""))}</a></li>')
    cover = (f'<div class="cover"><div class="eyebrow">Edizione di prova · Fase 1</div>'
             f'<h1><span>{html.escape(BOOK_TITLE)}</span></h1><p>{html.escape(BOOK_SUB)}</p>'
             f'<div class="draft">Bozza di lavoro. Un solo capitolo. Titolo non definitivo. Nessun lab è stato eseguito su un workspace.</div></div>')
    toc = f'<nav class="toc"><h2>Indice</h2><ol>{"".join(toc_items)}</ol></nav>'
    css = CSS % {"title": BOOK_TITLE}
    return (f'<!doctype html><html lang="it"><head><meta charset="utf-8"><title>{html.escape(BOOK_TITLE)}</title>'
            f'<style>{css}</style></head><body>{cover}{toc}{"".join(rendered)}</body></html>')


def find_browser() -> str | None:
    for name in ("msedge", "chrome", "google-chrome", "chromium", "chromium-browser"):
        p = shutil.which(name)
        if p:
            return p
    for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if os.path.exists(p):
            return p
    return None


def make_pdf(html_path: Path, pdf_path: Path) -> bool:
    browser = find_browser()
    if not browser:
        print("PDF: nessun browser Chromium trovato (Edge/Chrome). Apri il file HTML e stampa su PDF, oppure installa un browser o WeasyPrint.")
        return False
    cmd = [browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf_path}", html_path.as_uri()]
    try:
        subprocess.run(cmd, check=True, timeout=120, capture_output=True)
    except (subprocess.SubprocessError, OSError) as e:
        print(f"PDF: il browser ({browser}) ha fallito: {e}")
        return False
    ok = pdf_path.exists() and pdf_path.stat().st_size > 0
    print(f"PDF: {'creato' if ok else 'non creato'} con {Path(browser).name}: {pdf_path}")
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", action="store_true", help="prova a produrre anche il PDF con Edge/Chrome headless")
    args = ap.parse_args()
    chapters = sorted(CHAPTERS.glob("[0-9][0-9]-*.md"))
    if not chapters:
        print("Nessun capitolo in book/chapters/", file=sys.stderr)
        return 1
    OUT.mkdir(exist_ok=True)
    html_path = OUT / "libro.html"
    html_path.write_text(build_html(chapters), encoding="utf-8")
    print(f"HTML: {html_path} ({len(chapters)} capitoli)")
    if args.pdf:
        make_pdf(html_path, OUT / "libro.pdf")
    return 0


if __name__ == "__main__":
    sys.exit(main())
