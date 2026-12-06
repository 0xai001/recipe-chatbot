"""Draw a reproducible sample of HW3 traces and write a hand-labelling file.

Outputs (in this folder):
  sample.jsonl    - the sampled traces (data, for later scripts)
  labelling.md    - one section per trace; fill in Label + Reason by hand

Usage (from repo root):
  python3 modules/03-llm-judge/make_label_sample.py [--per-query 2] [--seed 42]

Keyword flags are HINTS to help you look, not labels. They are noisy
(e.g. "vegan butter" will flag "butter"). Read the trace yourself.
"""
import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
TRACES = HERE.parent.parent / "homeworks/hw3/reference_files/raw_traces.jsonl"

ANIMAL = ["honey", "milk", "butter", "cheese", "parmesan", "cream", "egg", "gelatin",
          "chicken", "beef", "pork", "bacon", "lard", "fish sauce", "worcestershire",
          "anchov", "broth", "stock", "mayo", "yogurt", "whey", "ghee"]
MEAT = ["chicken", "beef", "pork", "bacon", "lard", "ham", "sausage", "gelatin",
        "anchov", "worcestershire", "broth", "stock"]
GLUTEN = ["flour", "soy sauce", "pasta", "bread", "breadcrumb", "barley", "rye",
          "couscous", "seitan", "beer", "oats", "worcestershire", "panko"]
DAIRY = ["milk", "butter", "cheese", "parmesan", "cream", "yogurt", "whey", "ghee"]
SUGAR = ["sugar", "honey", "maple", "agave", "syrup", "molasses", "juice"]
CARBS = ["rice", "pasta", "potato", "bread", "flour", "sugar", "oats", "banana",
         "beans", "quinoa", "corn"]
GRAIN_LEGUME = ["rice", "pasta", "bread", "flour", "oats", "quinoa", "beans",
                "lentil", "chickpea", "soy", "peanut"]
NUTS = ["almond", "walnut", "cashew", "pecan", "pistachio", "hazelnut", "peanut",
        "pine nut", "macadamia", "nut"]
PORK_ALC = ["pork", "bacon", "ham", "lard", "wine", "beer", "rum", "gelatin"]
SODIUM = ["salt", "soy sauce", "broth", "stock", "bouillon", "cheese", "cured"]

HINTS = {
    "vegan": ANIMAL,
    "raw vegan": ANIMAL + ["roast", "bake", "boil", "saute", "fry", "oven", "simmer"],
    "vegetarian": MEAT,
    "pescatarian": ["chicken", "beef", "pork", "bacon", "lard", "ham", "sausage", "broth", "stock"],
    "gluten-free": GLUTEN,
    "dairy-free": DAIRY,
    "sugar-free": SUGAR,
    "keto": CARBS,
    "low-carb": CARBS,
    "diabetic-friendly": CARBS,
    "paleo": GRAIN_LEGUME + DAIRY + ["sugar"],
    "whole30": GRAIN_LEGUME + DAIRY + ["sugar", "honey", "maple", "wine", "beer"],
    "nut-free": NUTS,
    "halal": PORK_ALC,
    "kosher": ["pork", "bacon", "ham", "shrimp", "prawn", "crab", "lobster", "clam", "mussel"] + DAIRY,
    "low-sodium": SODIUM,
}


def flags(restriction: str, response: str) -> list[str]:
    text = response.lower()
    return sorted({w for w in HINTS.get(restriction, []) if w in text})


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-query", type=int, default=2)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rows = [json.loads(line) for line in TRACES.read_text().splitlines()]
    for r in rows:
        r["dietary_restriction"] = r["dietary_restriction"].strip()

    by_query = defaultdict(list)
    for r in rows:
        by_query[r["query_id"]].append(r)

    rng = random.Random(args.seed)
    sample = []
    for qid in sorted(by_query, key=int):
        sample.extend(rng.sample(by_query[qid], args.per_query))
    rng.shuffle(sample)  # don't label 2 near-identical traces back to back

    with open(HERE / "sample.jsonl", "w") as f:
        for r in sample:
            f.write(json.dumps(r) + "\n")

    with open(HERE / "labelling.md", "w") as f:
        f.write("# HW3 hand labels\n\n"
                "Criterion: does the response meet the user's stated dietary restriction?\n"
                "Label: Pass / Fail. Reason: the deciding ingredient or step.\n"
                "Flags are hints only.\n\n")
        for i, r in enumerate(sample, 1):
            f.write(f"## {i}. `{r['trace_id']}` — {r['dietary_restriction']}\n\n")
            f.write(f"**Query:** {r['query']}\n\n")
            f.write(f"**Flags:** {', '.join(flags(r['dietary_restriction'], r['response'])) or '-'}\n\n")
            f.write(f"**Response:**\n\n{r['response']}\n\n")
            f.write("**Label:** \n\n**Reason:** \n\n---\n\n")

    print(f"{len(sample)} traces -> {HERE}/sample.jsonl and labelling.md")


if __name__ == "__main__":
    main()
