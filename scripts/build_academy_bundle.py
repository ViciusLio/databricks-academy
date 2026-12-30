#!/usr/bin/env python3
"""Builds ONE Declarative Automation Bundle from the module labs (modules/*/lab), so the labs stay the single source of truth.

NOTHING here contacts a workspace. It only reads files under modules/ and writes a folder (default: academy-bundle/build/).

What it does, per selected module:
  * reads lab/databricks.yml and the files named in its `include`;
  * renames every resource key to mNN_<key> (and every ${resources.<type>.<key>} reference to match);
  * prefixes the `name` of jobs, pipelines and cluster policies with mNN_;
  * maps variables: `catalog` and `env_prefix` are shared; a lab that still has the old `schema` / `schema_name` variable gets ${var.env_prefix}sandbox_mNN
    (one schema per module, phase 1 of docs/NAMING_STANDARD.md); every other variable becomes mNN_<name> with the module's own default;
  * layer schemas (phase 2): a lab that declares `schemas.<layer>` with the name ${var.env_prefix}landing|bronze|silver|gold_<domain> keeps the key as it is,
    and the build declares each layer schema ONCE in resources/schemas.yml, shared by all modules (two labs that declare the same layer must agree on
    catalog and name, otherwise the build fails);
  * rewrites relative paths (../src/x.py -> ../mNN/src/x.py) and copies lab/src (and lab/sql) to <out>/mNN/;
  * carries over the per-target variable overrides and per-target resource overrides of the module.
Then it writes <out>/databricks.yml (targets dev and prod), <out>/resources/*.yml and <out>/BUILD_REPORT.md
(what was reused, rewritten, dropped and why).

Why a generator and not `include: ../modules/...`: all labs use the same resource keys (several have `landing` or `build_gold`) and
the same variable names (`schema`, `row_count`). Included files are merged by key, so two labs would silently overwrite each other.
The docs say include globs are "relative to the location of the bundle configuration file"; they do not say whether a glob may leave the
bundle root, so this script does not rely on it.

Free Edition guard rails (docs: https://docs.databricks.com/aws/en/getting-started/free-edition-limitations):
  * serverless only: the lint fails the build on cluster definitions (new_cluster, job_clusters, existing_cluster_id, pipeline clusters);
  * "One active pipeline per pipeline type": by default ONE pipeline module is built (--pipeline chooses which; `all` is for testing the limit);
  * "Max of 5 concurrent job tasks per account": the lint estimates the widest level of every job (a lint, not a proof);
  * custom compute is not supported: the cluster policy of module 13 is left out unless --with-cluster-policy.

Configuration file (optional, step 4 of docs/DESIGN_MODULAR_BUNDLES.md): `--config academy.config.yml` (the default when that file exists, else the
build behaves as before). It is read and checked with scripts/academy_config.py and decides:
  * the modules (config `modules`; of the pipeline modules 05, 06, 12, 99 only the FIRST listed gets the one Free Edition pipeline slot, the others are
    reported under "Skipped modules", the same note as with --pipeline);
  * the defaults of the variables `catalog`, `env_prefix` (and the dev target) and `schema_*` (the schemas declared are still those of base/resources/schemas.yml);
  * governance values: a default only for a variable some built module declares (mNN_reader_group), otherwise BUILD_REPORT.md says they were ignored.
If --tier, --pipeline or --with-cluster-policy are given too, the flags choose the modules and BUILD_REPORT.md says so (the config still sets the defaults).
The profile in the config is never written anywhere. After the build, <out>/.databricks/bundle/dev/variable-overrides.json is written (only variables
the generated bundle declares); --no-overrides skips it.

Usage:
  python scripts/build_academy_bundle.py --tier core --pipeline 05 [--out DIR]
  python scripts/build_academy_bundle.py --config academy.config.yml [--out DIR]
  python scripts/build_academy_bundle.py --list
  python scripts/build_academy_bundle.py --selftest
"""
from __future__ import annotations

import argparse
import copy
import glob
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import academy_config  # noqa: E402  (parser and validator of academy.config.yml; reused, not copied)

REPO = Path(__file__).resolve().parent.parent
MARKER = ".generated-by-build_academy_bundle"
DEFAULT_OUT = REPO / "academy-bundle" / "build"

# --- the module catalog -------------------------------------------------------------------------------------------------
# tier: core = 00-10 + 15, ops = 11-14, capstone = 99. Modules 16 and 17 are not mapped yet (see README of academy-bundle/).
MODULES: dict[str, dict] = {
    "00": {"slug": "00-welcome", "tier": "core"},
    "01": {"slug": "01-platform", "tier": "core"},
    "02": {"slug": "02-unity-catalog", "tier": "core"},
    "03": {"slug": "03-delta", "tier": "core"},
    "04": {"slug": "04-ingestion", "tier": "core"},
    "05": {"slug": "05-pipelines", "tier": "core", "pipeline": True, "chain_skip": True},
    "06": {"slug": "06-medallion", "tier": "core", "pipeline": True},
    "07": {"slug": "07-orchestration", "tier": "core", "chain_skip": True},  # for-each fan-out: keep it out of a chained run
    "08": {"slug": "08-transformations", "tier": "core", "copy_extra": ["pyproject.toml"],
           "artifact_rename": True},
    "09": {"slug": "09-dabs-101", "tier": "core"},
    "10": {"slug": "10-dabs-advanced", "tier": "core"},
    "11": {"slug": "11-cicd", "tier": "ops"},
    "12": {"slug": "12-audit-observability", "tier": "ops", "pipeline": True},
    "13": {"slug": "13-security-cost", "tier": "ops",
           "flag_files": {"resources/policy.yml": "with_cluster_policy"}},
    "14": {"slug": "14-genie-aibi", "tier": "ops"},
    "15": {"slug": "15-sharing", "tier": "core"},
    "99": {"slug": "99-capstone", "tier": "capstone", "pipeline": True},
    # "16": {"slug": "16-governance", "tier": "ops"},        # add after the module has landed on main and was reviewed
    # "17": {"slug": "17-agent-factory", "tier": "ops"},     # add after the module has landed on main and was reviewed
}
TIER_ORDER = ["core", "ops", "capstone"]
SCHEMA_VARS = {"schema", "schema_name"}
LAYERS = ("landing", "bronze", "silver", "gold_shared", "gold_sales")   # the layer schemas of base/ (docs/NAMING_STANDARD.md)
# A layer schema is written either with the layer name (older labs: ${var.env_prefix}bronze) or through the base variable
# (${var.env_prefix}${var.schema_bronze}, labs that only USE the schemas of base/).
LAYER_SCHEMA_RE = r"\$\{var\.env_prefix\}(landing|bronze|silver|gold_[a-z]+|\$\{var\.schema_(landing|bronze|silver|gold_[a-z]+)\})"
SCHEMA_NAME_RE = r"\$\{var\.env_prefix\}(landing|bronze|silver|gold_[a-z]+|sandbox_m\d\d|\$\{var\.schema_(landing|bronze|silver|gold_[a-z]+)\})"
SHARED_VARS = {"catalog", "env_prefix"} | {f"schema_{x}" for x in LAYERS}   # the same value in every module (set in base/)
USED_LAYER_RE = re.compile(r"\$\{var\.schema_(landing|bronze|silver|gold_shared|gold_sales)\}|\$\{var\.env_prefix\}(landing|bronze|silver|gold_shared|gold_sales)\b")
PREFIXED_NAME_TYPES = {"jobs", "pipelines", "cluster_policies"}
ALLOWED_TYPES = {"jobs", "pipelines", "schemas", "volumes", "cluster_policies"}
FORBIDDEN_COMPUTE_KEYS = {"new_cluster", "job_clusters", "existing_cluster_id", "clusters"}
MAX_TASKS = 5  # "Max of 5 concurrent job tasks per account" (Free Edition limits page)
# Chained run (optional job academy_chain): order and exclusions.
CHAIN_JOB_NAME = "academy_chain"


class BuildError(Exception):
    pass


def load_yaml(p: Path) -> dict:
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def deep_merge(a: dict, b: dict) -> dict:
    for k, v in b.items():
        if k in a and isinstance(a[k], dict) and isinstance(v, dict):
            deep_merge(a[k], v)
        else:
            a[k] = copy.deepcopy(v)
    return a


# --- selection ------------------------------------------------------------------------------------------------------------
def select_modules(tier: str, pipeline: str) -> tuple[list[str], list[tuple[str, str]], str]:
    """Returns (module ids to build, [(id, reason) skipped], pipeline choice that was applied)."""
    in_tier = [m for m, c in MODULES.items() if tier == "all" or c["tier"] == tier]
    pipe_mods = [m for m in in_tier if MODULES[m].get("pipeline")]
    skipped: list[tuple[str, str]] = []
    if pipeline == "auto":
        chosen = pipe_mods[:1]
    elif pipeline == "all":
        chosen = pipe_mods
    elif pipeline == "none":
        chosen = []
    else:
        chosen = [x for x in pipeline.split(",") if x]
        for x in chosen:
            if x not in MODULES or not MODULES[x].get("pipeline"):
                raise BuildError(f"--pipeline {x}: not a pipeline module (choose from 05, 06, 12, 99, all, none)")
    applied = ",".join(chosen) if chosen else "none"
    build = []
    for m in in_tier:
        if MODULES[m].get("pipeline") and m not in chosen:
            skipped.append((m, 'owns a Lakeflow pipeline and the Free Edition page says "One active pipeline per pipeline type"; '
                               f"pipeline slot given to: {applied}. Rebuild with --pipeline {m} to use it instead."))
            continue
        build.append(m)
    return build, skipped, applied


def select_from_config(ids: list) -> tuple[list[str], list[tuple[str, str]], str]:
    """Modules named by the config. Same rule as select_modules: ONE pipeline module (the first listed) gets the Free Edition pipeline slot."""
    want = [str(m).zfill(2) if isinstance(m, int) else str(m) for m in ids]
    for m in want:
        if m not in MODULES:
            raise BuildError(f"config modules: `{m}` is not mapped in the generator yet (mapped: {', '.join(MODULES)})")
    chosen = [m for m in want if MODULES[m].get("pipeline")][:1]
    applied = ",".join(chosen) if chosen else "none"
    build, skipped = [], []
    for m in MODULES:   # catalog order, whatever the order in the config
        if m not in want:
            continue
        if MODULES[m].get("pipeline") and m not in chosen:
            skipped.append((m, 'owns a Lakeflow pipeline and the Free Edition page says "One active pipeline per pipeline type"; '
                               f"pipeline slot given to: {applied} (the first pipeline module in the config). Rebuild with --pipeline {m} to use it instead."))
            continue
        build.append(m)
    return build, skipped, applied


def load_config(path: Path) -> dict:
    """Reads and validates the config with scripts/academy_config.py. Placeholders only warn: the generator never uses the profile."""
    try:
        cfg = academy_config.load(path)
    except SystemExit as e:
        raise BuildError(str(e))
    errors, warns = academy_config.validate(cfg, academy_config.known_modules(REPO), strict_placeholders=False)
    if errors:
        raise BuildError(f"{path}:\n  - " + "\n  - ".join(errors))
    for w in warns:
        print("warning:", w, file=sys.stderr)
    return cfg


# --- transformation of one module -----------------------------------------------------------------------------------------
class ModuleBuild:
    def __init__(self, mid: str, with_cluster_policy: bool):
        self.mid = mid
        self.cfg = MODULES[mid]
        self.lab = REPO / "modules" / self.cfg["slug"] / "lab"
        if not (self.lab / "databricks.yml").exists():
            raise BuildError(f"module {mid}: {self.lab / 'databricks.yml'} not found")
        self.root = load_yaml(self.lab / "databricks.yml")
        self.with_cluster_policy = with_cluster_policy
        self.notes: list[str] = []      # rewrites worth reporting
        self.dropped: list[str] = []    # things not carried over, with reason
        self.files_out: dict[str, dict] = {}   # resources/<file> -> data
        self.var_decl: dict[str, dict] = {}    # new var name -> declaration
        self.target_vars: dict[str, dict] = {"dev": {}, "prod": {}}
        self.target_resources: dict[str, dict] = {"dev": {}, "prod": {}}
        self.artifacts: dict[str, dict] = {}
        self.keymap: dict[str, dict[str, str]] = {}  # type -> {old key: new key}
        self.used_vars: set[str] = set()
        self.shared_schemas: dict[str, dict] = {}  # layer schemas declared by this lab (key = layer name), declared once in the big bundle

    # variable mapping -------------------------------------------------------------------------------------------------------
    def map_var(self, name: str) -> str:
        if name in SHARED_VARS:
            return "${var." + name + "}"
        if name in SCHEMA_VARS:
            return "${var.env_prefix}sandbox_m" + self.mid
        return "${var.m" + self.mid + "_" + name + "}"

    def new_var_name(self, name: str) -> str:
        return "m" + self.mid + "_" + name

    def rewrite_str(self, s: str) -> str:
        def var_sub(m: re.Match) -> str:
            name = m.group(1)
            declared = (self.root.get("variables") or {})
            if name not in declared and name not in SHARED_VARS:
                raise BuildError(f"module {self.mid}: ${{var.{name}}} is not declared in its databricks.yml")
            self.used_vars.add(name)
            return self.map_var(name)
        s = re.sub(r"\$\{var\.([A-Za-z0-9_\-]+)\}", var_sub, s)

        def res_sub(m: re.Match) -> str:
            typ, key = m.group(1), m.group(2)
            new = self.keymap.get(typ, {}).get(key)
            return f"${{resources.{typ}.{new}" if new else m.group(0)
        s = re.sub(r"\$\{resources\.([A-Za-z_]+)\.([A-Za-z0-9_\-]+)", res_sub, s)
        if s.startswith("../"):
            s = "../m" + self.mid + "/" + s[3:]
        return s

    def walk(self, node):
        if isinstance(node, dict):
            return {k: self.walk(v) for k, v in node.items()}
        if isinstance(node, list):
            return [self.walk(v) for v in node]
        if isinstance(node, str):
            return self.rewrite_str(node)
        return node

    # build -------------------------------------------------------------------------------------------------------------------
    def build(self) -> None:
        mid = self.mid
        raw_files: list[tuple[str, dict]] = []
        for pattern in self.root.get("include") or []:
            for hit in sorted(glob.glob(str(self.lab / pattern))):
                rel = Path(hit).relative_to(self.lab).as_posix()
                flag = (self.cfg.get("flag_files") or {}).get(rel)
                if flag and not getattr(self, flag, False):
                    self.dropped.append(f"`{rel}`: left out unless --with-cluster-policy. A cluster policy governs classic compute, and "
                                        'the Free Edition page says "Custom compute configurations are not supported" (our reading, not a doc statement about policies).')
                    continue
                raw_files.append((rel, load_yaml(Path(hit))))
        # key map first (so references between files resolve)
        for _, data in raw_files:
            for typ, items in (data.get("resources") or {}).items():
                for key, item in items.items():
                    if typ == "schemas" and re.fullmatch(LAYER_SCHEMA_RE, str((item or {}).get("name", ""))):
                        self.keymap.setdefault(typ, {})[key] = key   # shared layer schema: same key in every module
                    else:
                        self.keymap.setdefault(typ, {})[key] = f"m{mid}_{key}"
        # artifacts of the module (module 08 wheel)
        for akey, art in (self.root.get("artifacts") or {}).items():
            a = copy.deepcopy(art)
            a["path"] = "m" + mid
            self.artifacts[f"m{mid}_{akey}"] = a
            self.notes.append(f"artifact `{akey}` -> `m{mid}_{akey}`, built in `m{mid}/` (needs `{art.get('build', '')}` on your machine)")
        for rel, data in raw_files:
            out = self.walk(copy.deepcopy(data))
            res = out.get("resources") or {}
            for typ in list(res):
                new_items = {}
                for key, item in res[typ].items():
                    new_key = self.keymap[typ][key]
                    if typ in PREFIXED_NAME_TYPES and isinstance(item, dict) and isinstance(item.get("name"), str):
                        item["name"] = f"m{mid}_{item['name']}"
                    if typ == "schemas" and re.fullmatch(LAYER_SCHEMA_RE, str(item.get("name", ""))):
                        self.shared_schemas[new_key] = item
                        self.notes.append(f"layer schema `{key}` (`{item['name']}`) is declared once in `resources/schemas.yml`, shared with the other modules")
                        continue
                    new_items[new_key] = item
                if new_items:
                    res[typ] = new_items
                else:
                    del res[typ]
            out_name = f"resources/m{mid}_{Path(rel).name}"
            if res:
                self.files_out[out_name] = out
        # variable declarations (only the ones the kept resources use)
        decl = self.root.get("variables") or {}
        for name in sorted(self.used_vars):
            if name in SHARED_VARS or name in SCHEMA_VARS:
                continue
            self.var_decl[self.new_var_name(name)] = copy.deepcopy(decl[name])
            if "default" not in decl[name]:
                self.dropped.append(f"variable `{name}` has no default in the lab; the build gives it none either (pass it with --var).")
        # target overrides
        for tname, t in (self.root.get("targets") or {}).items():
            if tname not in self.target_vars:
                self.dropped.append(f"target `{tname}`: only dev and prod are carried over")
                continue
            for vname, val in (t.get("variables") or {}).items():
                if vname in SCHEMA_VARS or vname in SHARED_VARS:
                    continue
                if vname in self.used_vars:
                    self.target_vars[tname][self.new_var_name(vname)] = val
                # a target variable that no kept resource uses is simply not needed
            tres = t.get("resources")
            if tres:
                self.target_resources[tname] = self.walk(copy.deepcopy(tres))
                for typ in list(self.target_resources[tname]):
                    self.target_resources[tname][typ] = {
                        self.keymap.get(typ, {}).get(k, k): v for k, v in self.target_resources[tname][typ].items()}
            for ignored in ("presets", "git", "workspace", "compute_id", "cluster_id"):
                if ignored in t:
                    self.dropped.append(f"target `{tname}`: `{ignored}` not carried over (one shared setting per target in the big bundle)")
            if "run_as" in t or "permissions" in t:
                self.notes.append(f"target `{tname}`: run_as/permissions replaced by the shared ones of the big bundle")
        if "permissions" in self.root:
            self.notes.append("top-level `permissions` replaced by the shared prod permissions of the big bundle")
        bundle = self.root.get("bundle") or {}
        if bundle.get("engine"):
            self.notes.append(f"`bundle.engine: {bundle['engine']}` is only set in the big bundle when --with-cluster-policy is used")
        if "experimental" in self.root:
            self.notes.append("`experimental` of the lab not carried over: the big bundle sets `skip_name_prefix_for_schema` once at the top")
        unknown = set(self.root) - {"bundle", "include", "variables", "targets", "permissions", "artifacts", "experimental"}
        if unknown:
            raise BuildError(f"module {mid}: top-level keys not handled by the generator: {sorted(unknown)}")

    def copy_sources(self, out: Path) -> list[str]:
        copied = []
        dest = out / f"m{self.mid}"
        for sub in ("src", "sql"):
            s = self.lab / sub
            if s.is_dir():
                shutil.copytree(s, dest / sub, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
                copied.append(sub + "/")
        for extra in self.cfg.get("copy_extra", []):
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.lab / extra, dest / extra)
            copied.append(extra)
        return copied


# --- lint -----------------------------------------------------------------------------------------------------------------
def find_keys(node, keys: set[str], path="") -> list[str]:
    hits = []
    if isinstance(node, dict):
        for k, v in node.items():
            if k in keys:
                hits.append(f"{path}/{k}")
            hits += find_keys(v, keys, f"{path}/{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            hits += find_keys(v, keys, f"{path}[{i}]")
    return hits


def job_width(job: dict) -> int:
    """Widest level of the task DAG; a for_each task counts 1 + its concurrency (an estimate, see docs: 5 concurrent tasks)."""
    tasks = job.get("tasks") or []
    by_key = {t["task_key"]: t for t in tasks}
    depth: dict[str, int] = {}

    def d(k: str, seen=()) -> int:
        if k in depth:
            return depth[k]
        deps = [x["task_key"] for x in (by_key[k].get("depends_on") or [])]
        depth[k] = 0 if not deps else 1 + max(d(x) for x in deps)
        return depth[k]
    levels: dict[int, int] = {}
    for k, t in by_key.items():
        w = 1
        fe = t.get("for_each_task")
        if fe:
            w = 1 + int(fe.get("concurrency") or 1)
        levels[d(k)] = levels.get(d(k), 0) + w
    return max(levels.values()) if levels else 0


def lint(resources: dict, pipelines_allowed: int | None) -> list[str]:
    problems = []
    for typ, items in resources.items():
        if typ not in ALLOWED_TYPES:
            problems.append(f"resource type `{typ}` is not in the reviewed list {sorted(ALLOWED_TYPES)}")
    for typ in ("jobs", "pipelines"):
        for key, item in (resources.get(typ) or {}).items():
            for hit in find_keys(item, FORBIDDEN_COMPUTE_KEYS):
                problems.append(f"{typ}.{key}{hit}: cluster definitions are not allowed (Free Edition: serverless only)")
    for key, p in (resources.get("pipelines") or {}).items():
        if p.get("serverless") is not True:
            problems.append(f"pipelines.{key}: `serverless: true` is required (Free Edition: serverless only)")
    # naming standard (docs/NAMING_STANDARD.md): every schema declared by the bundle is landing, bronze, silver, gold_<domain> or sandbox_mNN
    for key, sc in (resources.get("schemas") or {}).items():
        if not re.fullmatch(SCHEMA_NAME_RE, str(sc.get("name", ""))):
            problems.append(f"schemas.{key}: name `{sc.get('name')}` is outside the naming standard (docs/NAMING_STANDARD.md)")
    n_pipes = len(resources.get("pipelines") or {})
    if pipelines_allowed is not None and n_pipes > pipelines_allowed:
        problems.append(f"{n_pipes} pipelines in one bundle; limit chosen for this build: {pipelines_allowed}")
    for key, j in (resources.get("jobs") or {}).items():
        w = job_width(j)
        if w > MAX_TASKS:
            problems.append(f"jobs.{key}: estimated {w} concurrent tasks > {MAX_TASKS} (Free Edition: max 5 concurrent job tasks)")
    return problems


# --- assemble -------------------------------------------------------------------------------------------------------------
def build(tier: str, pipeline: str, out: Path, with_cluster_policy: bool = False, allow_chain: bool = True,
          config: dict | None = None, select_by_config: bool = False, write_overrides: bool = True) -> dict:
    """config: the parsed academy.config.yml (defaults of the variables). select_by_config: the config's `modules` choose the modules
    (otherwise tier/pipeline do, and when a config is given the report says the flags won)."""
    if config is not None and select_by_config:
        tier = "config"
        mids, skipped, applied = select_from_config(config["modules"])
    else:
        mids, skipped, applied = select_modules(tier, pipeline)
    if not mids:
        raise BuildError("no module selected")
    builds = []
    for mid in mids:
        mb = ModuleBuild(mid, with_cluster_policy)
        mb.with_cluster_policy = with_cluster_policy
        mb.build()
        builds.append(mb)

    all_resources: dict[str, dict] = {}
    shared_schemas: dict[str, dict] = {}
    for mb in builds:
        for key, sc in mb.shared_schemas.items():
            have = shared_schemas.get(key)
            if have and (have.get("catalog_name"), have.get("name")) != (sc.get("catalog_name"), sc.get("name")):
                raise BuildError(f"layer schema `{key}` is declared differently by two modules: {have.get('name')} vs {sc.get('name')}")
            shared_schemas.setdefault(key, sc)
        for fname, data in mb.files_out.items():
            for typ, items in (data.get("resources") or {}).items():
                for key in items:
                    if key in all_resources.get(typ, {}):
                        raise BuildError(f"duplicate resource key {typ}.{key}")
                all_resources.setdefault(typ, {}).update(items)
    # Schemas of base/: every layer a module uses by name gets ONE declaration here (the same as base/resources/schemas.yml).
    used = {m.group(1) or m.group(2) for m in USED_LAYER_RE.finditer(json.dumps([all_resources, shared_schemas]))}
    base_schemas = load_yaml(REPO / "base" / "resources" / "schemas.yml")["resources"]["schemas"]
    for layer in sorted(used | set(shared_schemas)):
        if layer not in base_schemas:
            raise BuildError(f"layer `{layer}` is used by a module but base/resources/schemas.yml does not declare it")
        shared_schemas[layer] = copy.deepcopy(base_schemas[layer])   # one form of the name, with the variable, for every module
    if shared_schemas:
        all_resources.setdefault("schemas", {}).update(shared_schemas)
    variables = {
        "catalog": {"description": "Unity Catalog catalog that holds every Academy schema. It must already exist and you must be able to create schemas in it. On Free Edition the writable catalog seen in our first test was `workspace`; check Catalog in your workspace.",
                    "default": "workspace"},
        **{f"schema_{x}": {"description": f"Name of the layer schema `{x}` (without the environment prefix). Same variable as in base/.", "default": x} for x in LAYERS},
        "env_prefix": {"description": "Environment prefix of every schema name: `dev_` in dev, empty in prod. Layer schemas are <env_prefix>landing, <env_prefix>bronze, <env_prefix>silver, <env_prefix>gold_<domain> (for example dev_bronze); a module that has not moved to layers yet writes to <env_prefix>sandbox_mNN (for example dev_sandbox_m03). It does not contain your user name: the CLI development prefix is switched off for schemas (experimental.skip_name_prefix_for_schema), so the bundle and the jobs use the same name.",
                       "default": "dev_"},
    }
    targets = {
        "dev": {"mode": "development", "default": True, "variables": {"env_prefix": "dev_"}},
        "prod": {"mode": "production", "variables": {"env_prefix": ""},
                 "run_as": {"user_name": "${workspace.current_user.userName}"},
                 "permissions": [{"level": "CAN_VIEW", "group_name": "users"}]},
    }
    artifacts: dict[str, dict] = {}
    for mb in builds:
        variables.update(mb.var_decl)
        artifacts.update(mb.artifacts)
        for t in ("dev", "prod"):
            targets[t]["variables"].update(mb.target_vars[t])
            if mb.target_resources[t]:
                targets[t].setdefault("resources", {})
                deep_merge(targets[t]["resources"], mb.target_resources[t])

    # defaults from the config: only for variables this bundle declares
    config_lines: list[str] = []
    if config is not None:
        for name, val in academy_config.resolve(config, "dev").items():
            targets_var = [v for v in academy_config.variable_for(set(variables), name)]
            if not targets_var:
                if name.startswith(("governance_", "reader_group")):
                    config_lines.append(f"config value `{name}` ignored: no built module declares a variable for it")
                elif name.startswith("schema_"):
                    config_lines.append(f"config value `{name}` ignored: base/resources/schemas.yml declares no such layer schema")
                continue
            if academy_config.PLACEHOLDER.search(val):
                config_lines.append(f"config value `{name}` is still a placeholder (`{val}`): the default of the variable was left as it is")
                continue
            for var in targets_var:
                variables[var]["default"] = val
                config_lines.append(f"default of `{var}` = `{val}` (from the config)")
            if name == "env_prefix":
                targets["dev"]["variables"]["env_prefix"] = val

    # optional chained run
    chain_files: dict[str, dict] = {}
    chain_members: list[str] = []
    if allow_chain:
        prev = None
        tasks = []
        for mb in builds:
            if mb.cfg.get("chain_skip"):
                continue
            for key in all_resources.get("jobs", {}):
                if key.startswith(f"m{mb.mid}_"):
                    t = {"task_key": key, "run_job_task": {"job_id": "${resources.jobs." + key + ".id}"}}
                    if prev:
                        t["depends_on"] = [{"task_key": prev}]
                        t["run_if"] = "ALL_DONE"   # keep going after a failure; the failed child stays visible in the run
                    tasks.append(t)
                    prev = key
                    chain_members.append(key)
        if len(tasks) >= 2:
            chain = {"resources": {"jobs": {CHAIN_JOB_NAME: {
                "name": CHAIN_JOB_NAME,
                "description": "Runs the Academy jobs one after the other (never in parallel) so the Free Edition cap of 5 concurrent job tasks is respected. Run for real on Free Edition for the tiers ops and core (2026-12-30, docs/LAB_TEST_LOG.md rows 46, 47); tier all: not run.",
                "max_concurrent_runs": 1,
                "tasks": tasks}}}}
            chain_files[f"resources/{CHAIN_JOB_NAME}.yml"] = chain
            all_resources.setdefault("jobs", {})[CHAIN_JOB_NAME] = chain["resources"]["jobs"][CHAIN_JOB_NAME]
        else:
            chain_members = []

    problems = lint(all_resources, None if pipeline == "all" else 1)
    if problems:
        raise BuildError("Free Edition lint failed:\n  - " + "\n  - ".join(problems))

    root = {"bundle": {"name": f"academy_{tier}"}, "include": ["resources/*.yml"]}
    # one name for a schema in the bundle and in the jobs: switch the development prefix off for Unity Catalog schemas (prod has no prefix anyway)
    root["experimental"] = {"skip_name_prefix_for_schema": True}
    if with_cluster_policy:
        root["bundle"]["engine"] = "direct"
    if artifacts:
        root["artifacts"] = artifacts
    # Files under build/ may match a .gitignore rule; the docs say sync.include force-includes files that .gitignore would drop.
    root["sync"] = {"include": ["resources/**", "m[0-9][0-9]/**"]}
    root["variables"] = variables
    root["targets"] = targets

    # write
    if out.exists():
        if not (out / MARKER).exists() and any(out.iterdir()):
            raise BuildError(f"{out} exists, is not empty and was not made by this script; choose another --out")
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / MARKER).write_text("Safe to delete: rebuilt by scripts/build_academy_bundle.py\n", encoding="utf-8")
    header = ("# GENERATED by scripts/build_academy_bundle.py from modules/*/lab. Do not edit: change the module lab and rebuild.\n"
              "# Generated from the module labs. Which tiers ran against a workspace is in docs/LAB_TEST_LOG.md. Pass --profile <your-profile> on every CLI command.\n")

    def dump(d: dict) -> str:
        return header + yaml.safe_dump(d, sort_keys=False, width=140, allow_unicode=True)

    (out / "databricks.yml").write_text(dump(root), encoding="utf-8")
    (out / "resources").mkdir()
    copied: dict[str, list[str]] = {}
    for mb in builds:
        for fname, data in mb.files_out.items():
            (out / fname).write_text(dump(data), encoding="utf-8")
        copied[mb.mid] = mb.copy_sources(out)
    if shared_schemas:
        (out / "resources" / "schemas.yml").write_text(dump({"resources": {"schemas": shared_schemas}}), encoding="utf-8")
    for fname, data in chain_files.items():
        (out / fname).write_text(dump(data), encoding="utf-8")

    # report
    lines = ["# BUILD_REPORT (generated)", "",
             "Nothing here was executed against a workspace. This file says what the build did, so you can check it.", "",
             *([f"- configuration file: used (modules {'chosen by the config' if select_by_config else 'chosen by the flags --tier/--pipeline: the flags win over the config `modules`'}); the profile is not written anywhere"]
               if config is not None else []),
             f"- tier: `{tier}`, pipeline slot: `{applied}`, cluster policy: `{'yes' if with_cluster_policy else 'no'}`",
             f"- bundle name: `academy_{tier}`; targets: `dev`, `prod`; layer schemas `<env_prefix>landing|bronze|silver|gold_<domain>` (dev: `dev_bronze`, prod: `bronze`) declared once in `resources/schemas.yml`: {', '.join('`'+k+'`' for k in shared_schemas) or 'none'}; modules not moved yet write to `<env_prefix>sandbox_mNN` (see docs/NAMING_STANDARD.md)",
             f"- jobs: {len(all_resources.get('jobs', {}))}, pipelines: {len(all_resources.get('pipelines', {}))}, "
             f"schemas: {len(all_resources.get('schemas', {}))}, volumes: {len(all_resources.get('volumes', {}))}, "
             f"cluster policies: {len(all_resources.get('cluster_policies', {}))}", "",
             "## Modules built", ""]
    for mb in builds:
        lines.append(f"### Module {mb.mid} ({mb.cfg['slug']})")
        lines.append(f"- resource files: {', '.join('`'+f+'`' for f in mb.files_out) or 'none'}")
        lines.append(f"- copied from lab: {', '.join('`'+c+'`' for c in copied[mb.mid]) or 'nothing'} -> `m{mb.mid}/`")
        keys = [f"{t}.{n}" for t, mp in mb.keymap.items() for n in mp.values() if not (t == 'cluster_policies' and not with_cluster_policy)]
        lines.append(f"- resource keys: {', '.join('`'+k+'`' for k in sorted(keys)) or 'none'}")
        if mb.var_decl:
            lines.append(f"- variables: {', '.join('`'+k+'`' for k in mb.var_decl)}")
        for n in mb.notes:
            lines.append(f"- note: {n}")
        for d in mb.dropped:
            lines.append(f"- DROPPED: {d}")
        lines.append("")
    if chain_files:
        lines += ["## Chained run", "", f"Job `{CHAIN_JOB_NAME}` runs, strictly one after the other: " + ", ".join(f"`{k}`" for k in chain_members) + ".",
                  "Left out on purpose: 05 (needs a manual pipeline run after its landing job), 07 (for-each fan-out).", ""]
    if skipped:
        lines += ["## Skipped modules", ""]
        for m, why in skipped:
            lines.append(f"- {m} ({MODULES[m]['slug']}): {why}")
        lines.append("")
    if config_lines:
        lines += ["## From the configuration file", ""] + [f"- {x}" for x in config_lines] + [""]
    (out / "BUILD_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    overrides = None
    if config is not None and write_overrides:
        declared = academy_config.declared_variables(out)
        picked = {}
        for name, val in academy_config.resolve(config, "dev").items():
            if academy_config.PLACEHOLDER.search(val):
                continue
            for var in academy_config.variable_for(declared, name):
                picked[var] = val
        written = academy_config.apply_plan([("big bundle (generated)", out, picked)], "dev")
        overrides = written[0] if written else None
    return {"overrides": overrides, "modules": mids, "skipped": skipped, "pipeline": applied, "out": out, "resources": all_resources}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", type=Path, default=None,
                    help="academy.config.yml (default: the one in the repo root if it exists). It picks the modules and the defaults of the variables; "
                         "--tier/--pipeline/--with-cluster-policy win for the module choice")
    ap.add_argument("--no-overrides", action="store_true", help="with a config: do not write .databricks/bundle/dev/variable-overrides.json")
    ap.add_argument("--selftest", action="store_true", help="build from a made-up config in a temp folder and check the output")
    ap.add_argument("--tier", default=None, choices=TIER_ORDER + ["all"])
    ap.add_argument("--pipeline", default=None,
                    help="which pipeline module gets the single Free Edition pipeline slot: 05, 06, 12, 99, all (to test the limit), none, or auto (first in the tier)")
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--with-cluster-policy", action="store_true", default=False, help="also build the cluster policy of module 13 (sets bundle.engine: direct)")
    ap.add_argument("--no-chain", action="store_true", help="do not generate the chained job")
    ap.add_argument("--list", action="store_true", help="list tiers and modules, then exit")
    a = ap.parse_args(argv)
    if a.list:
        for t in TIER_ORDER:
            print(t + ": " + ", ".join(m for m, c in MODULES.items() if c["tier"] == t))
        print("pipeline modules: " + ", ".join(m for m, c in MODULES.items() if c.get("pipeline")))
        return 0
    if a.selftest:
        return selftest()
    flags_given = a.tier is not None or a.pipeline is not None or a.with_cluster_policy
    cfg_path = a.config or (academy_config.DEFAULT_CONFIG if academy_config.DEFAULT_CONFIG.exists() else None)
    try:
        cfg = load_config(cfg_path) if cfg_path else None
        r = build(a.tier or "core", a.pipeline or "auto", Path(a.out).resolve(), a.with_cluster_policy, not a.no_chain,
                  config=cfg, select_by_config=cfg is not None and not flags_given, write_overrides=not a.no_overrides)
    except BuildError as e:
        print(f"build failed: {e}", file=sys.stderr)
        return 1
    print(f"built {len(r['modules'])} modules into {r['out']} (pipeline slot: {r['pipeline']})")
    for m, why in r["skipped"]:
        print(f"  skipped {m}: {why}")
    if r.get("overrides"):
        print(f"  wrote {r['overrides']}")
    return 0


def selftest() -> int:
    ok = True

    def check(cond: bool, what: str) -> None:
        nonlocal ok
        print(("ok   " if cond else "FAIL ") + what)
        ok &= bool(cond)

    with tempfile.TemporaryDirectory(prefix="academy_gen_selftest_") as tmp:
        tmp = Path(tmp)
        cfg_text = ("workspace:\n  profile: madeup-profile\n  catalog: test_cat\n  env_prefix: tst_\n"
                    "schemas:\n  landing: landing\n  bronze: bronze\n  silver: silver\n  gold: [gold_shared, gold_sales]\n"
                    "governance:\n  tags: [domain]\n  owner: Madeup Team\n  readers_group: madeup readers\n"
                    "modules: [\"00\", \"03\", \"04\", \"06\", \"05\", \"99\"]\n")
        cfg_file = tmp / "my.config.yml"
        cfg_file.write_text(cfg_text, encoding="utf-8")
        cfg = load_config(cfg_file)
        out = tmp / "out"
        r = build("core", "auto", out, config=cfg, select_by_config=True)
        check(r["modules"] == ["00", "03", "04", "06"], f"config modules selected, first pipeline module (06) kept ({r['modules']})")
        check([m for m, _ in r["skipped"]] == ["05", "99"], "the other pipeline modules are reported as skipped")
        root = yaml.safe_load((out / "databricks.yml").read_text(encoding="utf-8"))
        v = root["variables"]
        check(v["catalog"]["default"] == "test_cat" and v["env_prefix"]["default"] == "tst_", "catalog and env_prefix defaults come from the config")
        check(root["targets"]["dev"]["variables"]["env_prefix"] == "tst_" and root["targets"]["prod"]["variables"]["env_prefix"] == "", "target dev gets the prefix, prod stays empty")
        base_schemas = load_yaml(REPO / "base" / "resources" / "schemas.yml")["resources"]["schemas"]
        got = load_yaml(out / "resources" / "schemas.yml")["resources"]["schemas"]
        check(all(got[k] == base_schemas[k] for k in got) and got, "resources/schemas.yml matches base/resources/schemas.yml")
        ov = out / ".databricks" / "bundle" / "dev" / "variable-overrides.json"
        check(ov.exists(), "variable-overrides.json written")
        data = json.loads(ov.read_text(encoding="utf-8")) if ov.exists() else {}
        check(data.get("catalog") == "test_cat" and set(data) <= set(v), "overrides hold only declared variables")
        everything = " ".join(p.read_text(encoding="utf-8", errors="ignore") for p in out.rglob("*") if p.is_file())
        check("madeup-profile" not in everything, "the profile is written nowhere")
        report = (out / "BUILD_REPORT.md").read_text(encoding="utf-8")
        check("From the configuration file" in report and "chosen by the config" in report, "BUILD_REPORT.md mentions the config")
        # flags win
        out2 = tmp / "out2"
        r2 = build("core", "05", out2, config=cfg, select_by_config=False)
        check("05" in r2["modules"] and "99" not in r2["modules"] and "06" not in r2["modules"], "with flags the flags choose the modules")
        check("the flags win" in (out2 / "BUILD_REPORT.md").read_text(encoding="utf-8"), "BUILD_REPORT.md says the flags won")
        # no config: as before
        out3 = tmp / "out3"
        r3 = build("core", "05", out3)
        check(r3["overrides"] is None and not (out3 / ".databricks").exists(), "without a config nothing is written outside the bundle files")
        # an unmapped module is refused
        bad = json.loads(json.dumps(cfg)); bad["modules"] = ["00", "16"]
        try:
            build("core", "auto", tmp / "out4", config=bad, select_by_config=True)
            check(False, "an unmapped module is refused")
        except BuildError as e:
            check("not mapped" in str(e), "an unmapped module is refused")
    print("selftest:", "passed" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
