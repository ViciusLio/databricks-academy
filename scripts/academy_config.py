#!/usr/bin/env python3
"""Reads academy.config.yml (the one file a learner edits) and writes what every Academy bundle needs.

NOTHING here contacts a workspace. It reads the config and the bundle files under modules/, and writes small JSON files.

What it does:
  * validates the config (names, prefix, modules, placeholders);
  * for every chosen module bundle (modules/NN-*/lab), for the generated big bundle (academy-bundle/build) and for base/ (when it
    exists) it writes  <bundle>/.databricks/bundle/<target>/variable-overrides.json  with ONLY the variables that bundle declares.
    The Databricks CLI reads that file on validate, deploy and run, so no --var is needed on each command. Precedence, from the docs
    (https://docs.databricks.com/aws/en/dev-tools/bundles/variables): --var, BUNDLE_VAR_*, variable-overrides.json, the `variables`
    of a target, the default. The file is generated and ignored by git (.databricks/ is in .gitignore). It holds names only.

Config key -> bundle variable (a bundle that does not declare the variable gets nothing):
  workspace.catalog                catalog
  workspace.env_prefix             env_prefix           (always empty for --target prod)
  governance.readers_group         reader_group, mNN_reader_group
  governance.owner                 governance_owner
  governance.tags                  governance_tags      (comma separated)
  schemas.landing|bronze|silver    schema_landing, schema_bronze, schema_silver
  schemas.gold[i]                  schema_<name>        (for example schema_gold_sales)

Usage:
  python scripts/academy_config.py --check                 validate and print the resolved values
  python scripts/academy_config.py --apply                 write the override files (target dev)
  python scripts/academy_config.py --apply --target prod
  python scripts/academy_config.py --config path/to/file.yml --apply
  python scripts/academy_config.py --selftest              tests with made-up bundles (no config file needed)

The profile is NOT written anywhere: it is printed so you can copy the commands. How to set a profile from a file instead of --profile
is still to be tested (docs/DESIGN_MODULAR_BUNDLES.md).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "academy.config.yml"
EXAMPLE_CONFIG = ROOT / "academy.config.example.yml"

TOP_KEYS = {"workspace", "schemas", "governance", "modules"}
WORKSPACE_KEYS = {"profile", "catalog", "env_prefix"}
SCHEMA_KEYS = {"landing", "bronze", "silver", "gold"}
GOVERNANCE_KEYS = {"tags", "owner", "readers_group"}

IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,62}$")
PREFIX = re.compile(r"^([a-z][a-z0-9]*_)?$")
SCHEMA = re.compile(r"^[a-z][a-z0-9_]{0,62}$")
TAG = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,62}$")
PLACEHOLDER = re.compile(r"<[^>]+>")
SECRET_LOOK = re.compile(r"(dapi[0-9a-f]{8,}|://|\bhttps?\b|@)", re.I)
STANDARD_SCHEMAS = re.compile(r"^(landing|bronze|silver|gold_[a-z]+|sandbox_m\d\d)$")


def load(path: Path) -> dict:
    if not path.exists():
        hint = f" Copy {EXAMPLE_CONFIG.name} to {path.name} and edit it." if EXAMPLE_CONFIG.exists() else ""
        raise SystemExit(f"config not found: {path}.{hint}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit(f"{path}: the file must hold a mapping at the top level")
    return data


def known_modules(root: Path) -> dict[str, Path]:
    out = {}
    for d in sorted((root / "modules").glob("[0-9][0-9]-*")):
        if (d / "lab" / "databricks.yml").exists():
            out[d.name[:2]] = d / "lab"
    return out


def validate(cfg: dict, modules: dict[str, Path], strict_placeholders: bool) -> tuple[list[str], list[str]]:
    """Returns (errors, warnings)."""
    errors: list[str] = []
    warns: list[str] = []

    def unknown(section: str, got, allowed: set[str]) -> None:
        for k in got:
            if k not in allowed:
                errors.append(f"{section}: unknown key `{k}` (allowed: {', '.join(sorted(allowed))})")

    unknown("top level", cfg.keys(), TOP_KEYS)
    ws = cfg.get("workspace") or {}
    if not isinstance(ws, dict):
        errors.append("workspace: must be a mapping")
        ws = {}
    unknown("workspace", ws.keys(), WORKSPACE_KEYS)
    for key in ("catalog", "env_prefix"):
        if key not in ws:
            errors.append(f"workspace.{key}: missing")
    cat = ws.get("catalog")
    if cat is not None and not (isinstance(cat, str) and IDENT.match(cat)):
        errors.append(f"workspace.catalog: `{cat}` is not a valid name (letters, digits, underscore)")
    pre = ws.get("env_prefix")
    if pre is not None and not (isinstance(pre, str) and PREFIX.match(pre)):
        errors.append(f"workspace.env_prefix: `{pre}` must be empty or like `dev_` (lowercase, ending in an underscore)")
    prof = ws.get("profile")
    if prof is not None:
        if not isinstance(prof, str) or not prof.strip():
            errors.append("workspace.profile: must be a non-empty name")
        elif SECRET_LOOK.search(prof):
            errors.append("workspace.profile: looks like a host, a token or an e-mail. Put only the NAME of your CLI profile")

    sc = cfg.get("schemas") or {}
    if not isinstance(sc, dict):
        errors.append("schemas: must be a mapping")
        sc = {}
    unknown("schemas", sc.keys(), SCHEMA_KEYS)
    names: list[str] = []
    for layer in ("landing", "bronze", "silver"):
        v = sc.get(layer)
        if v is not None:
            names.append(v)
    gold = sc.get("gold") or []
    if not isinstance(gold, list):
        errors.append("schemas.gold: must be a list of schema names")
        gold = []
    names += gold
    for n in names:
        if not (isinstance(n, str) and SCHEMA.match(n)):
            errors.append(f"schemas: `{n}` is not a valid schema name (lowercase letters, digits, underscore)")
        elif not STANDARD_SCHEMAS.match(n):
            warns.append(f"schemas: `{n}` is outside docs/NAMING_STANDARD.md; the generator lint will refuse it until the standard is changed")
    if len(set(names)) != len(names):
        errors.append("schemas: two layers have the same name")

    gv = cfg.get("governance") or {}
    if not isinstance(gv, dict):
        errors.append("governance: must be a mapping")
        gv = {}
    unknown("governance", gv.keys(), GOVERNANCE_KEYS)
    tags = gv.get("tags") or []
    if not isinstance(tags, list) or not all(isinstance(t, str) and TAG.match(t) for t in tags):
        errors.append("governance.tags: must be a list of tag names (letters, digits, underscore)")
    for key in ("owner", "readers_group"):
        v = gv.get(key)
        if v is not None and not (isinstance(v, str) and v.strip()):
            errors.append(f"governance.{key}: must be a non-empty text")

    mods = cfg.get("modules")
    if not isinstance(mods, list) or not mods:
        errors.append("modules: must be a non-empty list of module numbers, for example [\"00\", \"01\"] (quote them)")
        mods = []
    for m in mods:
        m = str(m).zfill(2) if isinstance(m, int) else m
        if m not in modules:
            errors.append(f"modules: `{m}` is not a module with a lab (known: {', '.join(modules)})")
    if len(set(map(str, mods))) != len(mods):
        errors.append("modules: a module is listed twice")

    # placeholders
    flat: list[tuple[str, str]] = []
    for sect, d in (("workspace", ws), ("governance", gv)):
        for k, v in d.items():
            if isinstance(v, str) and PLACEHOLDER.search(v):
                flat.append((f"{sect}.{k}", v))
    for where, v in flat:
        msg = f"{where}: still the placeholder `{v}`"
        (errors if strict_placeholders else warns).append(msg)
    return errors, warns


def resolve(cfg: dict, target: str) -> dict[str, str]:
    """Config -> {bundle variable name: value}. Values are strings: that is what the CLI reads."""
    ws, sc, gv = cfg.get("workspace") or {}, cfg.get("schemas") or {}, cfg.get("governance") or {}
    out: dict[str, str] = {"catalog": ws["catalog"], "env_prefix": "" if target == "prod" else ws["env_prefix"]}
    if gv.get("readers_group"):
        out["reader_group"] = gv["readers_group"]
    if gv.get("owner"):
        out["governance_owner"] = gv["owner"]
    if gv.get("tags") is not None:
        out["governance_tags"] = ",".join(gv["tags"])
    for layer in ("landing", "bronze", "silver"):
        if sc.get(layer):
            out[f"schema_{layer}"] = sc[layer]
    for g in sc.get("gold") or []:
        out[f"schema_{g}"] = g
    return out


def variable_for(declared: set[str], name: str) -> list[str]:
    """Which declared variables receive the config value called `name`."""
    if name == "reader_group":
        return sorted(v for v in declared if v == "reader_group" or re.fullmatch(r"m\d\d_reader_group", v))
    return [name] if name in declared else []


def declared_variables(bundle_dir: Path) -> set[str]:
    f = bundle_dir / "databricks.yml"
    if not f.exists():
        return set()
    data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
    return set((data.get("variables") or {}).keys())


def bundle_dirs(root: Path, modules: dict[str, Path], chosen: list[str]) -> list[tuple[str, Path]]:
    dirs = [(f"module {m}", modules[m]) for m in sorted(str(x).zfill(2) for x in chosen) if m in modules]
    for label, rel in (("base", "base"), ("big bundle (generated)", "academy-bundle/build")):
        if (root / rel / "databricks.yml").exists():
            dirs.append((label, root / rel))
    return dirs


def plan(root: Path, cfg: dict, target: str) -> list[tuple[str, Path, dict[str, str]]]:
    modules = known_modules(root)
    values = resolve(cfg, target)
    out = []
    for label, d in bundle_dirs(root, modules, [str(m) for m in cfg["modules"]]):
        declared = declared_variables(d)
        picked: dict[str, str] = {}
        for name, val in values.items():
            for var in variable_for(declared, name):
                picked[var] = val
        out.append((label, d, picked))
    return out


def apply_plan(items: list[tuple[str, Path, dict[str, str]]], target: str) -> list[Path]:
    written = []
    for _label, d, picked in items:
        if not picked:
            continue
        f = d / ".databricks" / "bundle" / target / "variable-overrides.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(picked, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        written.append(f)
    return written


def selftest() -> int:
    ok = True

    def check(cond: bool, what: str) -> None:
        nonlocal ok
        print(("ok   " if cond else "FAIL ") + what)
        ok &= bool(cond)

    base_cfg = yaml.safe_load(EXAMPLE_CONFIG.read_text(encoding="utf-8")) if EXAMPLE_CONFIG.exists() else None
    check(base_cfg is not None, "the example config exists and parses")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for mid, slug, variables in (("04", "04-ingestion", ["catalog", "env_prefix", "batch"]),
                                     ("02", "02-unity-catalog", ["catalog", "reader_group", "schema_name"]),
                                     ("00", "00-welcome", ["catalog", "schema"])):
            lab = root / "modules" / slug / "lab"
            lab.mkdir(parents=True)
            (lab / "databricks.yml").write_text(yaml.safe_dump({"bundle": {"name": "x"}, "variables": {v: {"default": "d"} for v in variables}}), encoding="utf-8")
        modules = known_modules(root)
        check(sorted(modules) == ["00", "02", "04"], "known_modules finds the three made-up labs")

        cfg = json.loads(json.dumps(base_cfg))
        cfg["workspace"].update({"profile": "myprofile", "catalog": "workspace"})
        cfg["governance"]["owner"] = "Team"
        cfg["modules"] = ["00", "02", "04"]
        errors, warns = validate(cfg, modules, strict_placeholders=True)
        check(not errors, f"a filled config has no errors ({errors})")
        check(not any("placeholder" in w for w in warns), "no placeholder warning once filled")

        bad = json.loads(json.dumps(base_cfg))
        bad["modules"] = ["00"]   # only the made-up modules exist here
        errors, _ = validate(bad, modules, strict_placeholders=True)
        check(any("placeholder" in e for e in errors), "the example file is refused by --apply (placeholders)")
        errors, warns = validate(bad, modules, strict_placeholders=False)
        check(not errors and any("placeholder" in w for w in warns), "the example file only warns under --check")

        for mutate, needle in ((lambda c: c["workspace"].update(env_prefix="Dev"), "env_prefix"),
                               (lambda c: c["workspace"].update(catalog="a b"), "catalog"),
                               (lambda c: c["workspace"].update(profile="https://x.cloud.databricks.com"), "profile"),
                               (lambda c: c["schemas"].update(bronze="silver"), "same name"),
                               (lambda c: c.update(modules=["99"]), "not a module"),
                               (lambda c: c.update(oops=1), "unknown key"),
                               (lambda c: c["governance"].update(tags=["bad tag"]), "tags")):
            c = json.loads(json.dumps(cfg))
            mutate(c)
            errors, _ = validate(c, modules, strict_placeholders=True)
            check(any(needle in e for e in errors), f"refused: {needle}")

        items = plan(root, cfg, "dev")
        by = {label: picked for label, _d, picked in items}
        check(by["module 04"] == {"catalog": "workspace", "env_prefix": "dev_"}, "module 04 gets catalog and env_prefix, not batch")
        check(by["module 02"] == {"catalog": "workspace", "reader_group": "account users"}, "module 02 gets catalog and reader_group, not schema_name")
        check(by["module 00"] == {"catalog": "workspace"}, "module 00 gets only the catalog")
        prod = {label: picked for label, _d, picked in plan(root, cfg, "prod")}
        check(prod["module 04"]["env_prefix"] == "", "prod forces an empty env_prefix")

        written = apply_plan(items, "dev")
        check(len(written) == 3 and all(p.name == "variable-overrides.json" and p.parent.name == "dev" for p in written), "three override files written under .databricks/bundle/dev")
        data = json.loads(written[0].read_text(encoding="utf-8"))
        check(all(isinstance(v, str) for v in data.values()), "all values are strings")
        text = " ".join(p.read_text(encoding="utf-8") for p in written)
        check("myprofile" not in text and "Team" not in text, "profile and owner are not written (no bundle declares governance_owner)")
    print("selftest:", "passed" if ok else "FAILED")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Academy configuration: validate it and write the bundle variable overrides.")
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    ap.add_argument("--target", choices=["dev", "prod"], default="dev")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="validate and print (default)")
    mode.add_argument("--apply", action="store_true", help="write the variable-overrides.json files")
    mode.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()

    cfg = load(a.config)
    modules = known_modules(ROOT)
    errors, warns = validate(cfg, modules, strict_placeholders=a.apply)
    for w in warns:
        print("warning:", w)
    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1
    items = plan(ROOT, cfg, a.target)
    prof = (cfg.get("workspace") or {}).get("profile", "<your-profile>")
    print(f"target: {a.target}; profile for your commands: --profile {prof}")
    for label, d, picked in items:
        shown = ", ".join(f"{k}={v!r}" for k, v in picked.items()) or "(declares none of the config variables)"
        print(f"- {label}: {d.relative_to(ROOT)}: {shown}")
    if a.apply:
        for f in apply_plan(items, a.target):
            print("wrote", f.relative_to(ROOT))
    else:
        print("check only: nothing written. Use --apply to write the override files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
