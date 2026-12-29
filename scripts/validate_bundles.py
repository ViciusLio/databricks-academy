#!/usr/bin/env python3
"""Validates every modules/*/lab/**/databricks.yml (WITH its `include`d files merged) against the JSON schema emitted by the
Databricks CLI (`databricks bundle schema`). Offline: needs the CLI binary, no workspace, no credentials.
Also enforces the Academy rules: no hard-coded host/profile/secrets.
Also builds the one big Academy bundle (scripts/build_academy_bundle.py) in a temporary folder for several tier/pipeline combinations
and validates each generated databricks.yml the same way (a generator failure counts as a failure).
Usage: python scripts/validate_bundles.py [repo_root]
Note: the CLI schema contains Go-style regex classes (\\p{L}) that Python's `re` rejects; they are translated (\\p{L} -> letters, \\p{N} -> digits)."""
import json, re, subprocess, sys, tempfile
from pathlib import Path
import yaml
from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
files = sorted(set(ROOT.glob("modules/*/lab/**/databricks.yml")) | set(ROOT.glob("modules/*/lab/databricks.yml")) | set(ROOT.glob("base/databricks.yml")))
bad = 0
LABELS = {}  # path -> label shown in the output (generated bundles live in a temp folder)
GENERATOR = ROOT / "scripts" / "build_academy_bundle.py"
if GENERATOR.exists():
    sys.path.insert(0, str(GENERATOR.parent))
    import build_academy_bundle as academy
    tmp = Path(tempfile.mkdtemp(prefix="academy_bundle_"))
    # (tier, pipeline slot, with cluster policy): every pipeline module once, plus the biggest build.
    for tier, pipe, pol in [("core", "05", False), ("core", "06", False), ("ops", "12", False), ("capstone", "99", False), ("all", "all", True)]:
        label = f"academy-bundle (generated: --tier {tier} --pipeline {pipe}{' --with-cluster-policy' if pol else ''})"
        try:
            academy.build(tier, pipe, tmp / f"{tier}-{pipe}", pol)
        except academy.BuildError as e:
            print("FAIL " + label); print(f"  {e}"); bad += 1; continue
        g = tmp / f"{tier}-{pipe}" / "databricks.yml"
        files.append(g); LABELS[g] = label
    # one variant built from the example configuration file (modules, variable defaults)
    example = ROOT / "academy.config.example.yml"
    if example.exists():
        label = "academy-bundle (generated: --config academy.config.example.yml)"
        try:
            academy.build("core", "auto", tmp / "from-config", config=academy.load_config(example), select_by_config=True)
            g = tmp / "from-config" / "databricks.yml"
            files.append(g); LABELS[g] = label
        except academy.BuildError as e:
            print("FAIL " + label); print(f"  {e}"); bad += 1
if not files:
    print("no lab bundles yet"); sys.exit(0)

def fix_regex(node):
    """Translate Go/RE2 unicode classes to Python equivalents (\\p{L} -> letters, \\p{N} -> digits). Patterns that still
    fail to compile are kept out of the schema (never silently widening the common case)."""
    def tr(p): return p.replace("\\p{L}", "\\w").replace("\\p{N}", "\\d")
    if isinstance(node, dict):
        pat = node.get("pattern")
        if isinstance(pat, str):
            node["pattern"] = tr(pat)
            try: re.compile(node["pattern"])
            except re.error: del node["pattern"]
        pp = node.get("patternProperties")
        if isinstance(pp, dict):
            for k in list(pp):
                nk = tr(k)
                try: re.compile(nk)
                except re.error: del pp[k]; continue
                if nk != k: pp[nk] = pp.pop(k)
        for v in node.values(): fix_regex(v)
    elif isinstance(node, list):
        for v in node: fix_regex(v)

def deep_merge(a, b):
    for k, v in b.items():
        if k in a and isinstance(a[k], dict) and isinstance(v, dict): deep_merge(a[k], v)
        elif k in a and isinstance(a[k], list) and isinstance(v, list): a[k] = a[k] + v
        else: a[k] = v
    return a

raw = subprocess.run(["databricks", "bundle", "schema"], capture_output=True, text=True, encoding="utf-8")
schema = json.loads(raw.stdout[raw.stdout.find("{"):])
fix_regex(schema)
v = Draft202012Validator(schema)
for f in files:
    text = f.read_text(encoding="utf-8"); data = yaml.safe_load(text)
    all_text = text
    for pattern in list(data.get("include") or []):
        for inc in sorted(f.parent.glob(pattern)):
            t = inc.read_text(encoding="utf-8"); all_text += "\n" + t
            deep_merge(data, yaml.safe_load(t) or {})
    data.pop("include", None)
    def leaf(e):
        while e.context: e = best_match(e.context)
        return e
    errs = []
    for e in v.iter_errors(data):
        l = leaf(e); errs.append(f"  {'/'.join(map(str, l.absolute_path))}: {l.message[:160]}")
    if re.search(r"^\s*profile\s*:", all_text, re.M): errs.append("  hard-coded 'profile:' (use --profile at the CLI)")
    if re.search(r"(dapi[0-9a-f]{20,}|client_secret\s*:\s*\S{8,})", all_text): errs.append("  possible secret in file")
    if re.search(r"https://adb-\d+\.\d+\.azuredatabricks\.net|https://dbc-[0-9a-f-]+\.cloud\.databricks\.com", all_text): errs.append("  hard-coded workspace host")
    print(("FAIL " if errs else "ok   ") + (LABELS[f] if f in LABELS else str(f.relative_to(ROOT))))
    if errs: errs.append(f"  hint: schema comes from the installed CLI ({subprocess.run(['databricks','--version'],capture_output=True,text=True).stdout.strip()}); keys documented for newer releases fail on older CLIs. Upgrade the CLI (CI always uses the latest setup-cli).")
    for e in errs: print(e)
    bad += bool(errs)
sys.exit(1 if bad else 0)
