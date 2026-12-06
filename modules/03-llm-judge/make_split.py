"""Step 2: split the hand/AI-labelled traces into train / dev / test.

Stratified by label so every split has some Fails (Fails are scarce).
Reads sample.jsonl + labelling.md; writes labeled.jsonl with a `split` field.

Usage (from repo root):
  uv run python modules/03-llm-judge/make_split.py [--seed 42]
"""
import argparse
import json
import random
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
FRACTIONS = {"train": 0.10, "dev": 0.35, "test": 0.55}


def read_labels() -> dict:
    out = {}
    for sec in re.split(r"\n## ", (HERE / "labelling.md").read_text())[1:]:
        tid = re.search(r"`([^`]+)`", sec.split("\n")[0]).group(1)
        lab = re.search(r"\*\*Label:\*\*[ \t]*(\w+)", sec).group(1)
        reason = re.search(r"\*\*Reason:\*\*[ \t]*(.*?)(?:\n\n---|\Z)", sec, re.S).group(1).strip()
        out[tid] = (lab, reason)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    labels = read_labels()
    rows = [json.loads(line) for line in (HERE / "sample.jsonl").read_text().splitlines()]
    for r in rows:
        r["label"], r["reason"] = labels[r["trace_id"]]

    rng = random.Random(args.seed)
    for lab in ("Pass", "Fail"):
        group = [r for r in rows if r["label"] == lab]
        rng.shuffle(group)
        n_train = max(1, round(len(group) * FRACTIONS["train"]))
        n_dev = round(len(group) * FRACTIONS["dev"])
        for i, r in enumerate(group):
            r["split"] = "train" if i < n_train else "dev" if i < n_train + n_dev else "test"

    with open(HERE / "labeled.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")

    counts = Counter((r["split"], r["label"]) for r in rows)
    for s in FRACTIONS:
        print(f"{s:5s} Pass={counts[(s, 'Pass')]:3d}  Fail={counts[(s, 'Fail')]:3d}")


if __name__ == "__main__":
    main()
