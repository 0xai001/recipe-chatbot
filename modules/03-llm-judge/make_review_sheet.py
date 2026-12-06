"""Build review.md: a human review of the AI-drafted labels in labelling.md.

Includes: every AI-labelled Fail, N random Passes, and every low-carb Pass
(its threshold rule was changed after drafting). Does NOT modify labelling.md,
which stays as the record of what the AI drafted.

Usage (from repo root):
  python3 modules/03-llm-judge/make_review_sheet.py [--passes 30] [--seed 42]
"""
import argparse
import json
import random
import re
from pathlib import Path

HERE = Path(__file__).parent


def parse_ai_labels() -> dict:
    """trace_id -> (label, reason) from labelling.md."""
    out = {}
    for sec in re.split(r"\n## ", (HERE / "labelling.md").read_text())[1:]:
        tid = re.search(r"`([^`]+)`", sec.split("\n")[0]).group(1)
        lab = re.search(r"\*\*Label:\*\*[ \t]*(.*)", sec)
        rea = re.search(r"\*\*Reason:\*\*[ \t]*(.*?)(?:\n\n---|\Z)", sec, re.S)
        out[tid] = (lab.group(1).strip() if lab else "", rea.group(1).strip() if rea else "")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--passes", type=int, default=30)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    traces = {}
    for line in (HERE / "sample.jsonl").read_text().splitlines():
        r = json.loads(line)
        traces[r["trace_id"]] = r
    ai = parse_ai_labels()

    fails = [t for t in traces if ai[t][0] == "Fail"]
    passes = [t for t in traces if ai[t][0] == "Pass"]
    lowcarb = [t for t in passes if traces[t]["dietary_restriction"] == "low-carb"]
    rng = random.Random(args.seed)
    rest = [t for t in passes if t not in lowcarb]
    picked = fails + lowcarb + rng.sample(rest, min(args.passes, len(rest)))
    rng.shuffle(picked)  # don't review all Fails in a row (anchoring)

    with open(HERE / "review.md", "w") as f:
        f.write("# Human review of AI-drafted labels\n\n"
                "For each trace: read the response, decide yourself, then write My label "
                "(Pass/Fail, or Pass?/Fail?) and a Reason in your own words.\n"
                "The AI label is shown for reference; disagree where you disagree.\n\n")
        for i, t in enumerate(picked, 1):
            r = traces[t]
            f.write(f"## {i}. `{t}` — {r['dietary_restriction']}\n\n")
            f.write(f"**Query:** {r['query']}\n\n")
            f.write(f"**Response:**\n\n{r['response']}\n\n")
            f.write(f"**AI label:** {ai[t][0]} — {ai[t][1]}\n\n")
            f.write("**My label:** \n\n**My reason:** \n\n---\n\n")
    print(f"{len(picked)} traces -> {HERE}/review.md "
          f"({len(fails)} Fails, {len(lowcarb)} low-carb Passes, "
          f"{len(picked) - len(fails) - len(lowcarb)} random Passes)")


if __name__ == "__main__":
    main()
