#!/usr/bin/env python3
"""Generates modules/<id>/README.md (EN + IT sections) and the module table in the root README
from modules/*/module.yml (single source of truth). Do not edit generated files by hand.
Usage: python scripts/gen_readmes.py"""
import re
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://viciuslio.github.io/databricks-academy"
mods = []
for d in sorted((ROOT / "modules").iterdir()):
    if d.name.startswith("_") or not (d / "module.yml").exists(): continue
    m = yaml.safe_load((d / "module.yml").read_text(encoding="utf-8")); m["id"] = d.name; m["dir"] = d
    mods.append(m)
mods.sort(key=lambda m: (m.get("book_order", m.get("track_order", 0)), m.get("order", 0)))

def g(m, k, lang, default=""):
    v = m.get(k) or {}
    return v.get(lang, default) if isinstance(v, dict) else default

L = {
    "en": dict(h="English", mission="Mission", you="After this module you can", skills="Skills", badge="Badge", pre="Prerequisites", dur="Duration",
               lvl="Level", free="Free Edition", status="Status", content="What is inside", slides="Slides", theory="Theory recap", lab="Lab (bundle)",
               src="Sources", none="none", note="Generated from module.yml by scripts/gen_readmes.py. Edit module.yml, not this file."),
    "it": dict(h="Italiano", mission="Missione", you="Dopo questo modulo sai", skills="Competenze", badge="Badge", pre="Prerequisiti", dur="Durata",
               lvl="Livello", free="Free Edition", status="Stato", content="Cosa contiene", slides="Slide", theory="Ripasso teorico", lab="Lab (bundle)",
               src="Fonti", none="nessuno", note="Generato da module.yml con scripts/gen_readmes.py. Modifica module.yml, non questo file."),
}

def section(m, lang):
    t = L[lang]; mid = m["id"]
    outs = (m.get("outcomes") or {}).get(lang) or []
    skills = ", ".join(f"`{s}`" for s in (m.get("skills") or [])) or "-"
    pre = ", ".join(f"`{p}`" for p in m.get("prerequisites") or []) or t["none"]
    has = lambda f: (m["dir"] / f).exists()
    links = []
    if has(f"slides.{lang}.md"): links.append(f"- [{t['slides']}]({SITE}/{lang}/{mid}/slides.html) · `slides.{lang}.md`")
    if has(f"theory.{lang}.md"): links.append(f"- [{t['theory']}]({SITE}/{lang}/{mid}/theory.html) · `theory.{lang}.md`")
    if (m["dir"] / "lab").exists(): links.append(f"- {t['lab']}: [`lab/`](lab/)")
    if has("sources.yml"): links.append(f"- {t['src']}: [`sources.yml`](sources.yml)")
    out = [f"### {t['h']}", ""]
    if g(m, "mission", lang): out += [f"**{t['mission']}.** {g(m, 'mission', lang)}", ""]
    if outs: out += [f"**{t['you']}:**", ""] + [f"- {o}" for o in outs] + [""]
    out += [f"| {t['skills']} | {t['badge']} | {t['dur']} | {t['lvl']} | {t['pre']} | {t['free']} | {t['status']} |", "|---|---|---|---|---|---|---|",
            f"| {skills} | {('🏅 ' + g(m, 'badge', lang)) if g(m, 'badge', lang) else '-'} | {m.get('duration_min', '?')} min | {m.get('level', '-')} | {pre} | {m.get('free_edition', '?')} | {m.get('status', 'draft')} |", "",
            f"**{t['content']}**", ""] + links + [""]
    return "\n".join(out)

for m in mods:
    title = g(m, "title", "en") or m["id"]
    body = [f"# {m['id'].split('-')[0]} · {title}", "", f"> {g(m, 'summary', 'en')}", "", section(m, "en"), section(m, "it"),
            f"<sub>{L['en']['note']}</sub>", ""]
    (m["dir"] / "README.md").write_text("\n".join(body), encoding="utf-8")

rows = ["| Module | What you can do after it | Skills | Badge |", "|---|---|---|---|"]
cur = None
for m in mods:
    tr = g(m, "book", "en") or g(m, "track", "en")
    if tr != cur: rows.append(f"| **{tr}** | | | |"); cur = tr
    outs = (m.get("outcomes") or {}).get("en") or []
    rows.append(f"| [{m['id']}](modules/{m['id']}/) · {g(m, 'title', 'en')} | {' '.join(outs[:2]) or g(m, 'summary', 'en')} | {', '.join(m.get('skills') or [])} | {g(m, 'badge', 'en') or '-'} |")
table = "\n".join(rows)
rp = ROOT / "README.md"; txt = rp.read_text(encoding="utf-8")
block = f"<!-- modules:start -->\n{table}\n<!-- modules:end -->"
if "<!-- modules:start -->" in txt:
    txt = re.sub(r"<!-- modules:start -->.*?<!-- modules:end -->", lambda _: block, txt, flags=re.S)
else:
    txt = txt.rstrip() + "\n\n## Modules\n\n" + block + "\n"
rp.write_text(txt, encoding="utf-8")
print(f"generated {len(mods)} module READMEs and the root table")
