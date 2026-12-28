"""Offline evaluation gate on synthetic data. No workspace, no network, no model call.
Exit code 0 = quality gate passed, 1 = failed. CI runs this on every pull request (see ci/pr-validate.yml).

With a real agent you would score with MLflow instead. The call shape in the docs is
    mlflow.genai.evaluate(data=eval_dataset, predict_fn=my_agent, scorers=[...])
(https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/evaluate-app). The docs page on CI evaluation shows how to log one run per
CI job and link it to the pull request; it does not define a pass/fail threshold. The threshold below is OUR practice."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent import route  # noqa: E402

HERE = Path(__file__).resolve().parent


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def accuracy(rows: list[dict]) -> float:
    if not rows:
        raise ValueError("empty evaluation set: a gate with no data must fail, not pass")
    return sum(route(r["ticket"]) == r["expected"] for r in rows) / len(rows)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--data", default=str(HERE / "eval_dataset.jsonl"))
    p.add_argument("--min-accuracy", type=float, default=0.9)
    a = p.parse_args()
    acc = accuracy(load(Path(a.data)))
    print(f"accuracy={acc:.2f} threshold={a.min_accuracy:.2f}")
    if acc < a.min_accuracy:
        print("GATE FAILED: do not promote this version")
        return 1
    print("GATE PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
