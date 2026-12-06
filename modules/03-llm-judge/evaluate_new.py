"""Step 5: run the frozen judge on NEW, unlabelled traces and get the raw pass rate.

Draws N traces per query from raw_traces.jsonl, excluding every trace that was
labelled (labeled.jsonl). Uses the same judge prompt + few-shot as run_judge.py.

Usage (from repo root):
  uv run python modules/03-llm-judge/evaluate_new.py [--per-query 10] [--seed 42]

Writes judge_new.jsonl and prints p_obs (observed pass rate).
"""
import argparse
import json
import random
import subprocess
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from run_judge import FEWSHOT_IDS, judge_one, render_example  # same dir, same prompt

HERE = Path(__file__).parent
RAW = HERE.parent.parent / "homeworks/hw3/reference_files/raw_traces.jsonl"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-query", type=int, default=10)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    labeled = {json.loads(line)["trace_id"]: json.loads(line)
               for line in (HERE / "labeled.jsonl").read_text().splitlines()}
    raw = [json.loads(line) for line in RAW.read_text().splitlines()]
    by_query = defaultdict(list)
    for r in raw:
        if r["trace_id"] in labeled:
            continue  # never judge a trace we used to measure the judge
        r["dietary_restriction"] = r["dietary_restriction"].strip()
        r["label"] = "unlabeled"  # judge_one expects the field
        by_query[r["query_id"]].append(r)

    rng = random.Random(args.seed)
    todo = []
    for qid in sorted(by_query, key=int):
        todo.extend(rng.sample(by_query[qid], args.per_query))

    fewshot = "\n\n---\n\n".join(render_example(labeled[i]) for i in FEWSHOT_IDS)
    template = (HERE / "judge_prompt.md").read_text()
    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(judge_one, [(template, fewshot, r) for r in todo]))

    (HERE / "judge_new.jsonl").write_text("".join(json.dumps(x) + "\n" for x in results))

    parsed = [x for x in results if x["judge"] in ("Pass", "Fail")]
    passes = sum(x["judge"] == "Pass" for x in parsed)
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    print(f"n={len(results)} parsed={len(parsed)} parse_errors={len(results) - len(parsed)} commit={commit}")
    print(f"p_obs (judge Pass rate) = {passes}/{len(parsed)} = {passes / len(parsed):.3f}")


if __name__ == "__main__":
    main()
