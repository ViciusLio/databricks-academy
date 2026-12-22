#!/usr/bin/env python3
"""Link rot guard: fetches every URL found in modules/**/(slides|theory|sources) and reports dead ones.
404/410 -> error; 403/429/timeouts -> warning (some doc hosts throttle bots). Exit 1 on errors."""
import re, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
urls = {}
for f in ROOT.glob("modules/*/*"):
    if f.suffix in (".md", ".yml") and not f.parent.name.startswith("_"):
        for u in re.findall(r"https://[^\s)>\"'`,\]]+", f.read_text(encoding="utf-8")):
            urls.setdefault(u.rstrip(".;"), set()).add(f.relative_to(ROOT).as_posix())

def check(u):
    req = urllib.request.Request(u.split("#")[0], headers={"User-Agent": "Mozilla/5.0 academy-linkcheck"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r: return u, r.status
    except urllib.error.HTTPError as e: return u, e.code
    except Exception as e: return u, str(e)[:60]

with ThreadPoolExecutor(8) as ex: res = list(ex.map(check, urls))
errs = 0
for u, s in res:
    if s == 200: continue
    hard = s in (404, 410)
    errs += hard
    print(("ERROR " if hard else "WARN  ") + f"{s} {u}  <- {', '.join(sorted(urls[u]))}")
print(f"{len(urls)} urls checked, {errs} dead")
sys.exit(1 if errs else 0)
