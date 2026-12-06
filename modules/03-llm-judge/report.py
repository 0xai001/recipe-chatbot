"""Step 6: correct the judge's raw pass rate with judgy and report a 95% CI.

Inputs:
  judge_test.jsonl  - human label + judge label on the labelled TEST split (gives TPR/TNR)
  judge_new.jsonl   - judge labels on ~600 unlabelled traces (gives raw pass rate)

Usage (from repo root):
  uv run python modules/03-llm-judge/report.py
"""
import json
from pathlib import Path

from judgy import estimate_success_rate

HERE = Path(__file__).parent


def load(name: str) -> list[dict]:
    return [json.loads(line) for line in (HERE / name).read_text().splitlines()]


def to01(label: str) -> int:
    return 1 if label == "Pass" else 0


def main() -> None:
    test = load("judge_test.jsonl")
    new = load("judge_new.jsonl")
    test_labels = [to01(x["human"]) for x in test]
    test_preds = [to01(x["judge"]) for x in test]
    new_preds = [to01(x["judge"]) for x in new if x["judge"] in ("Pass", "Fail")]

    tpr = sum(l == 1 and p == 1 for l, p in zip(test_labels, test_preds)) / sum(test_labels)
    tnr = sum(l == 0 and p == 0 for l, p in zip(test_labels, test_preds)) / (len(test_labels) - sum(test_labels))
    p_obs = sum(new_preds) / len(new_preds)

    theta, lo, hi = estimate_success_rate(test_labels, test_preds, new_preds)

    print(f"Test set:  n={len(test)}  TPR={tpr:.3f}  TNR={tnr:.3f}")
    print(f"New traces: n={len(new_preds)}")
    print(f"Raw observed pass rate (p_obs): {p_obs:.3f}")
    print(f"Corrected success rate (theta): {theta:.3f}")
    print(f"95% CI: [{lo:.3f}, {hi:.3f}]")
    print(f"Correction applied: {theta - p_obs:+.3f}")


if __name__ == "__main__":
    main()
