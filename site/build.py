#!/usr/bin/env python3
"""Builds the Academy site: Reveal.js decks + theory pages + index, per language.

Usage:  python site/build.py [--out _site] [--strict]
--strict  fails (exit 1) on lint errors (missing sources, non-official domains, missing files).

Slide source format (modules/<id>/slides.<lang>.md):
  <!-- slide dark|light | eyebrow: Text | src: https://a, https://b -->
  markdown body (raw HTML allowed, use markdown="1" inside HTML blocks)
  Note: speaker notes (until next slide marker)
Layout 'title' slides may omit src; every other slide MUST carry >=1 official src.
"""
import argparse, html, re, shutil, sys
from pathlib import Path
from urllib.parse import urlparse
import markdown, yaml

ROOT = Path(__file__).resolve().parent.parent
LANGS = ["en", "it"]
REPO_URL = "https://github.com/ViciusLio/databricks-academy"
ALLOWED = (  # official / primary sources only
    "docs.databricks.com", "www.databricks.com", "learn.microsoft.com", "docs.azure.cn",
    "github.com/databricks", "spark.apache.org", "delta.io", "docs.delta.io", "iceberg.apache.org",
    "docs.github.com", "github.blog", "kafka.apache.org", "docs.getdbt.com", "mlflow.org",
    "openid.net", "learn.microsoft.com/azure/databricks", "it.wikisource.org", "en.wikisource.org",
)
UI = {
    "en": dict(title="Databricks Academy", sub="From Zero to Hero for Data and AI Engineers, built with Declarative Automation Bundles (DABs)",
               slides="Slides", theory="Theory", lab="Lab", sources="Sources", min="min", level="Level", draft="draft", verified="verified",
               prereq="Prerequisites", other="Italiano", notes="Content verified against official Databricks documentation. See each module's sources."),
    "it": dict(title="Databricks Academy", sub="From Zero to Hero per Data e AI Engineer, sviluppato con Declarative Automation Bundles (DABs)",
               slides="Slide", theory="Teoria", lab="Lab", sources="Fonti", min="min", level="Livello", draft="bozza", verified="verificato",
               prereq="Prerequisiti", other="English", notes="Contenuti verificati sulla documentazione ufficiale Databricks. Vedi le fonti di ogni modulo."),
}
errors, warnings = [], []
MD_EXT = ["extra", "md_in_html", "fenced_code", "tables", "sane_lists", "attr_list"]

def md(text): return markdown.markdown(text, extensions=MD_EXT)

def official(url):
    p = urlparse(url)
    if p.scheme != "https": return False
    hp = p.netloc + p.path
    return any(hp == a or hp.startswith(a) or p.netloc == a for a in ALLOWED)

def load_modules():
    mods = []
    for d in sorted((ROOT / "modules").iterdir()):
        if d.name.startswith("_") or not (d / "module.yml").exists(): continue
        m = yaml.safe_load((d / "module.yml").read_text(encoding="utf-8")); m["dir"] = d; m["id"] = d.name
        mods.append(m)
    mods.sort(key=lambda m: (m.get("book_order", m.get("track_order", 0)), m.get("order", 0)))
    return mods

SLIDE_RE = re.compile(r"<!--\s*slide\s+(.*?)-->", re.S)

def parse_slides(path, mid):
    text = path.read_text(encoding="utf-8")
    parts = SLIDE_RE.split(text)
    out = []
    for i in range(1, len(parts), 2):
        head, body = parts[i], parts[i + 1]
        fields = [f.strip() for f in head.split("|")]
        layout = fields[0] if fields and fields[0] in ("dark", "light", "title") else "light"
        kv = dict(f.split(":", 1) for f in fields[1:] if ":" in f)
        kv = {k.strip(): v.strip() for k, v in kv.items()}
        notes = ""
        if re.search(r"^Note:", body, re.M):
            body, notes = re.split(r"^Note:", body, maxsplit=1, flags=re.M)
        srcs = [s.strip() for s in re.split(r"[,\s]+", kv.get("src", "")) if s.strip()]
        n = (len(out) + 1)
        if layout != "title" and not srcs:
            errors.append(f"{mid}/{path.name} slide {n}: no 'src:' (every content slide needs an official link)")
        for s in srcs:
            if not official(s): errors.append(f"{mid}/{path.name} slide {n}: non-official source {s}")
        out.append(dict(layout=layout, eyebrow=kv.get("eyebrow", ""), src=srcs, body=body.strip(), notes=notes.strip()))
    if not out: errors.append(f"{mid}/{path.name}: no slides found")
    return out

def render_slide(s, lang):
    cls = "slide-dark" if s["layout"] in ("dark", "title") else "slide-light"
    src = ""
    if s["src"]:
        links = " ".join(f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(urlparse(u).path.strip("/").split("/")[-1] or urlparse(u).netloc)}</a>' for u in s["src"])
        src = f'<div class="src"><b>{UI[lang]["sources"]}</b> {links}</div>'
    notes = f'<aside class="notes">{html.escape(s["notes"])}</aside>' if s["notes"] else ""
    return f'''<section><div class="slide {cls}">
<div class="slide-header"><div class="vl-mark"><div class="vl-box">VL</div><span class="vl-name">Databricks Academy</span></div><div class="eyebrow">{html.escape(s["eyebrow"])}</div></div>
<div class="slide-body">{md(s["body"])}</div>{src}</div>{notes}</section>'''

DECK = '''<!DOCTYPE html><html lang="{lang}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Databricks Academy</title>
<link href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5.1.0/dist/reveal.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5.1.0/plugin/highlight/monokai.css">
<link rel="stylesheet" href="{up}theme.css"></head><body><div class="reveal"><div class="slides">
{slides}
</div></div>
<script src="https://cdn.jsdelivr.net/npm/reveal.js@5.1.0/dist/reveal.js"></script>
<script src="https://cdn.jsdelivr.net/npm/reveal.js@5.1.0/plugin/highlight/highlight.js"></script>
<script src="https://cdn.jsdelivr.net/npm/reveal.js@5.1.0/plugin/notes/notes.js"></script>
<script>Reveal.initialize({{hash:true,slideNumber:'c/t',progress:true,controlsTutorial:false,transition:'fade',transitionSpeed:'fast',center:false,width:1280,height:720,margin:0.04,plugins:[RevealHighlight,RevealNotes]}});</script></body></html>'''

PAGE = '''<!DOCTYPE html><html lang="{lang}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><link href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@400;600;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}theme.css"></head><body><div class="page {cls}">{content}</div></body></html>'''

def build(out, strict):
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copy(ROOT / "site" / "theme.css", out / "theme.css")
    mods = load_modules()
    (out / "index.html").write_text('<meta http-equiv="refresh" content="0; url=en/">', encoding="utf-8")
    for lang in LANGS:
        u = UI[lang]; cards = {}; (out / lang).mkdir(parents=True, exist_ok=True)
        for m in mods:
            d = m["dir"]; md_out = out / lang / m["id"]; md_out.mkdir(parents=True, exist_ok=True)
            sp = d / f"slides.{lang}.md"; tp = d / f"theory.{lang}.md"
            have_s, have_t = sp.exists(), tp.exists()
            if not have_s and m.get("status") != "planned": errors.append(f"{m['id']}: missing slides.{lang}.md")
            if not have_t and m.get("status") != "planned": errors.append(f"{m['id']}: missing theory.{lang}.md")
            if m.get("status") == "verified" and not (d / "sources.yml").exists(): errors.append(f"{m['id']}: verified but no sources.yml")
            if have_s:
                slides = parse_slides(sp, m["id"])
                (md_out / "slides.html").write_text(DECK.format(lang=lang, title=html.escape(m["title"][lang]), up="../../", slides="\n".join(render_slide(s, lang) for s in slides)), encoding="utf-8")
            if have_t:
                body = md(tp.read_text(encoding="utf-8"))
                for url in re.findall(r'href="(https?://[^"]+)"', body):
                    if not official(url) and "github.com/ViciusLio" not in url: warnings.append(f"{m['id']}/{tp.name}: non-allowlisted link {url}")
                (md_out / "theory.html").write_text(PAGE.format(lang=lang, title=html.escape(m["title"][lang]), up="../../", cls="doc", content=f'<p><a href="../">&larr; {u["title"]}</a></p>{body}'), encoding="utf-8")
            st = m.get("status", "draft")
            links = (f'<a href="{m["id"]}/slides.html">{u["slides"]}</a>' if have_s else "") + (f'<a href="{m["id"]}/theory.html">{u["theory"]}</a>' if have_t else "") + \
                    (f'<a href="{REPO_URL}/tree/main/modules/{m["id"]}/lab">{u["lab"]}</a>' if (d / "lab").exists() and any((d / "lab").iterdir()) else "")
            pre = ", ".join(m.get("prerequisites", [])) or "-"
            outs = (m.get("outcomes") or {}).get(lang) or []
            if not outs and st != "planned": warnings.append(f"{m['id']}: module.yml has no outcomes.{lang} (skills/README sections will be empty)")
            bdg = (m.get("badge") or {}).get(lang)
            outs_html = '<ul class="out">' + "".join(f"<li>{html.escape(o)}</li>" for o in outs[:4]) + "</ul>" if outs else ""
            bdg_html = f'<span class="bdg">🏅 {html.escape(bdg)}</span><br>' if bdg else ""
            badge = f'<span class="badge {"verified" if st == "verified" else ""}">{u["verified"] if st == "verified" else (u["draft"] if st != "planned" else "planned")}</span>'
            cards.setdefault((m.get("book") or m["track"])[lang] if isinstance(m.get("book") or m["track"], dict) else m["track"][lang], []).append(
                f'<div class="mod {"draft" if st != "verified" else ""}"><h3>{html.escape(m["id"].split("-")[0].upper())} · {html.escape(m["title"][lang])}</h3>'
                f'{bdg_html}<p>{html.escape(m["summary"][lang])}</p>{outs_html}<div class="meta">{m.get("duration_min", "?")} {u["min"]} · {u["level"]}: {m.get("level", "-")} · {u["prereq"]}: {html.escape(pre)} {badge}</div><div class="links">{links}</div></div>')
        grid = "".join(f'<div class="track">{html.escape(t)}</div><div class="mods">{"".join(c)}</div>' for t, c in cards.items())
        other = "it" if lang == "en" else "en"
        hero = f'<div class="hero"><div class="lang"><a href="../{other}/">{u["other"]}</a></div><h1>{u["title"]}</h1><p>{u["sub"]}</p></div>'
        (out / lang / "index.html").write_text(PAGE.format(lang=lang, title=u["title"], up="../", cls="", content=hero + grid + f'<footer class="note">{u["notes"]}</footer>'), encoding="utf-8")
    for w in warnings: print("WARN ", w)
    for e in errors: print("ERROR", e)
    print(f"built {len(mods)} modules x {len(LANGS)} langs -> {out}  ({len(errors)} errors, {len(warnings)} warnings)")
    if strict and errors: sys.exit(1)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="_site"); ap.add_argument("--strict", action="store_true")
    a = ap.parse_args(); build(ROOT / a.out, a.strict)
