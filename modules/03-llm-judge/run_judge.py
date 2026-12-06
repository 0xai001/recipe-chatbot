"""Steps 3-4 runner: run the LLM judge over one split and report TPR / TNR.

Few-shot examples are fixed trace_ids from the TRAIN split only.
Judge model comes from MODEL_NAME_JUDGE in .env.

Usage (from repo root):
  uv run python modules/03-llm-judge/run_judge.py --split dev
  uv run python modules/03-llm-judge/run_judge.py --split test   # once, at the very end

Writes judge_<split>.jsonl (per-trace judge output) next to this file.
"""
import argparse
import json
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import litellm
from dotenv import load_dotenv

load_dotenv()
HERE = Path(__file__).parent
FEWSHOT_IDS = ["37_39", "58_17", "51_32"]  # train only: Fail, Pass, Fail


def render_example(r: dict) -> str:
    out = {"reasoning": r["reason"], "label": r["label"]}
    return (f"Dietary restriction: {r['dietary_restriction']}\n"
            f"User query: {r['query']}\n\nBot response:\n{r['response']}\n\n"
            f"Answer: {json.dumps(out)}")


def build_prompt(template: str, fewshot: str, r: dict) -> str:
    # str.replace (not .format) because the template contains literal JSON braces
    return (template.replace("{{FEWSHOT}}", fewshot)
            .replace("{{RESTRICTION}}", r["dietary_restriction"])
            .replace("{{QUERY}}", r["query"])
            .replace("{{RESPONSE}}", r["response"]))


def judge_one(args: tuple) -> dict:
    template, fewshot, r = args
    prompt = build_prompt(template, fewshot, r)
    resp = litellm.completion(model=os.environ["MODEL_NAME_JUDGE"],
                              messages=[{"role": "user", "content": prompt}],
                              temperature=0)
    text = resp["choices"][0]["message"]["content"]
    m = re.search(r"\{.*\}", text, re.S)
    try:
        parsed = json.loads(m.group(0))
        label = parsed["label"].strip().capitalize()
        reasoning = parsed.get("reasoning", "")
    except Exception:  # noqa: BLE001 - keep going, record the parse failure
        label, reasoning = "ParseError", text[:300]
    return {"trace_id": r["trace_id"], "human": r["label"], "judge": label,
            "judge_reasoning": reasoning}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", required=True, choices=["dev", "test"])
    args = ap.parse_args()

    rows = [json.loads(line) for line in (HERE / "labeled.jsonl").read_text().splitlines()]
    by_id = {r["trace_id"]: r for r in rows}
    assert all(by_id[i]["split"] == "train" for i in FEWSHOT_IDS), "few-shot must come from train"
    fewshot = "\n\n---\n\n".join(render_example(by_id[i]) for i in FEWSHOT_IDS)
    template = (HERE / "judge_prompt.md").read_text()
    todo = [r for r in rows if r["split"] == args.split]

    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(judge_one, [(template, fewshot, r) for r in todo]))

    out = HERE / f"judge_{args.split}.jsonl"
    out.write_text("".join(json.dumps(x) + "\n" for x in results))

    tp = sum(x["human"] == "Pass" and x["judge"] == "Pass" for x in results)
    fn = sum(x["human"] == "Pass" and x["judge"] != "Pass" for x in results)
    tn = sum(x["human"] == "Fail" and x["judge"] == "Fail" for x in results)
    fp = sum(x["human"] == "Fail" and x["judge"] != "Fail" for x in results)
    errs = sum(x["judge"] == "ParseError" for x in results)
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    print(f"split={args.split} n={len(results)} commit={commit} parse_errors={errs}")
    print(f"TPR (judge Pass | human Pass) = {tp}/{tp + fn} = {tp / max(tp + fn, 1):.2f}")
    print(f"TNR (judge Fail | human Fail) = {tn}/{tn + fp} = {tn / max(tn + fp, 1):.2f}")
    print("Disagreements:")
    for x in results:
        if x["human"] != x["judge"]:
            print(f"  {x['trace_id']}: human={x['human']} judge={x['judge']} | {x['judge_reasoning'][:140]}")


if __name__ == "__main__":
    main()
