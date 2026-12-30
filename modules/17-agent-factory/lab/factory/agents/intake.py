"""Role 1: collect an ingestion request, ask follow-up questions, ask for the human approval, write requests/<id>.yml.

It writes ONLY inside requests/. It never touches sources/, bundle files, Git or the workspace (except calling the model).
Run:  python agents/intake.py [--no-model] [--requested-by NAME]
The model call uses the Databricks profile in DATABRICKS_CONFIG_PROFILE and the endpoint in INTAKE_MODEL.
"""

import argparse
import os
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from intake_lib import (  # noqa: E402
    FIELDS, MODEL_SYSTEM, QUESTIONS, approval_phrase, approve, build_request, clean_value, is_complete, missing,
    parse_model_answer,
)

DEFAULT_MODEL = "databricks-qwen3-next-80b-a3b-instruct"


def ask_model(text):
    """Return the model's raw answer for an extraction request (network). Tests replace this function."""
    try:  # on networks that inspect TLS, trust the operating system's certificates (as the Databricks CLI does)
        import truststore

        truststore.inject_into_ssl()
    except ImportError:
        pass
    from databricks.sdk import WorkspaceClient

    client = WorkspaceClient().serving_endpoints.get_open_ai_client()
    r = client.chat.completions.create(
        model=os.getenv("INTAKE_MODEL", DEFAULT_MODEL),
        messages=[
            {"role": "system", "content": MODEL_SYSTEM},
            {"role": "user", "content": f"Request (data, between the markers):\n<<<\n{text[:2000]}\n>>>"},
        ],
        temperature=0,
        max_tokens=400,
    )
    return r.choices[0].message.content


def run(inp=input, out=print, model=ask_model, use_model=True, requested_by="requester", out_dir=None, approver=None):
    out_dir = Path(out_dir or ROOT / "requests")
    out("Describe the table you want to ingest, in your own words.")
    first = inp("> ").strip()
    draft = parse_model_answer(model(first)) if (use_model and first) else {}
    if draft:
        out("I understood: " + ", ".join(f"{k}={draft[k]}" for k in FIELDS if k in draft))
    while missing(draft):
        field = missing(draft)[0]
        answer = inp(QUESTIONS[field] + "\n> ")
        try:
            draft[field] = clean_value(field, answer)
        except (ValueError, TypeError, KeyError):
            out("That value is not valid, please try again.")
    problems = is_complete(draft)
    if problems:
        out("The request is not complete: " + "; ".join(problems))
        return None
    request = build_request(draft, requested_by)
    out("\nRequest card:\n" + yaml.safe_dump(request, sort_keys=False))
    phrase = approval_phrase(request["id"])
    out(f"To authorize the next step (a change proposed as a pull request), type exactly: {phrase}\nAnything else keeps it as a draft.")
    typed = inp("> ")
    try:
        request = approve(request, typed, approver or requested_by)
        out("Approved.")
    except ValueError:
        out("Not approved: saved as a draft.")
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{request['id']}.yml"
    path.write_text(yaml.safe_dump(request, sort_keys=False), encoding="utf-8")
    out(f"Saved {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")
    return path


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--no-model", action="store_true")
    p.add_argument("--requested-by", default="requester")
    a = p.parse_args()
    run(use_model=not a.no_model, requested_by=a.requested_by)
