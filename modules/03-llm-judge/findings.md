# Module 3 — LLM-as-judge: dietary adherence

**Question:** does the recipe bot give recipes that actually meet the user's stated dietary restriction, and how far can I trust that answer?

**Short answer:** about 80% of responses adhere (95% CI 72–91%) on a deliberately hard query set. Treat this as a demonstration of the method, not a verified measurement: the human labels behind it were AI-drafted and I did not review them (see Limitations).

![Left: on the test set the judge passes 83% of recipes labelled as following the diet (45 of 54) and fails 100% of those labelled as breaking it (12 of 12, 95% CI about 76–100%). Right: the judge's raw pass rate on 600 new traces is 66%; corrected for the judge's errors it is 80% (95% CI 72–91%).](tpr_tnr.png)

*The judge is too strict: it wrongly fails about 1 in 6 good recipes, so the raw 66% understates the bot. The wide whisker on the 100% bar is because it rests on only 12 bad recipes.*

## What I did

| Step | What |
|---|---|
| Traces | 2,400 traces from the course set: 60 dietary queries × 40 runs each. These come from the course's bot, not my own prompt |
| Labels | 120 traces sampled (2 per query), labelled Pass/Fail against the dietary-adherence criterion: 98 Pass, 22 Fail. **AI-drafted, not human-reviewed** |
| Split | Stratified by label, about 10% train / 35% dev / 55% test, so scarce Fails land in every split |
| Judge | Claude Haiku (`anthropic/claude-haiku-4-5-20251001`, `temperature=0`). Prompt = criterion, one definition per restriction, 3 few-shot examples from train only (committed at `0c8aa9e`) |
| Tuning | One run on dev, then froze the prompt. No tuning on test |
| Measure | Test run once to get TPR/TNR |
| Evaluate | Judge on 600 new traces (10 per query, none previously labelled) |
| Correct | `judgy` corrects the raw pass rate for the judge's error rates and gives a bootstrap CI |

Rules made explicit in the judge prompt: raw vegan fails on heat-processed ingredients (maple syrup, canned coconut milk, canned beans) as well as cooking steps; low-carb means at most 15 g net carbs per serving and no starch base; "optional" or "or" ingredients still count if they violate the restriction.

## Results

| Measure | Value |
|---|---|
| Judge on dev (42 traces) | TPR 30/34 = 0.88, TNR 7/8 = 0.88 |
| Judge on test (66 traces) | TPR 45/54 = 0.83, TNR 12/12 = 1.00 |
| Raw judge pass rate, 600 new traces | 0.663 (398/600) |
| **Corrected success rate** | **0.796** |
| **95% confidence interval** | **[0.715, 0.908]** |
| Correction applied | +0.133 |

TPR is how often the judge agrees with a Pass label. TNR is how often it agrees with a Fail label. The correction is `(p_obs + TNR − 1) / (TPR + TNR − 1)`.

## Interpretation

The judge is **too strict**. All 9 of its test errors were the same type: a trace labelled Pass that the judge failed. It never passed a trace labelled Fail. That is why the raw pass rate (66%) understates the bot, and the correction moves it up to about 80%. Reading the judge's reasoning shows why: it brings in rules the criterion doesn't contain (calling tapioca flour a "processed starch" for paleo, failing raw sweet potatoes for digestibility, natural fruit sugars in a diabetic-friendly recipe), and sometimes mixes up constraints (failing a vegan request for violating "sugar-free", failing a vegetarian recipe because lentils are legumes).

My confidence in the 80% is **moderate at best**. The CI is about ±9 points wide because the test set is small, and the TNR in particular rests on only 12 Fail traces. A perfect 12/12 is consistent with a true TNR down to roughly 0.76. This figure covers edge-case queries only and is a single overall average. It says nothing about per-restriction rates, which matter most for safety-relevant restrictions such as allergies.

**Release-gate call:** For dietary adherence (especially allergies, halal, and kosher), errors are asymmetric — a false Pass (low TNR) is a safety or trust failure, while a false Fail (low TPR) is friction that slows shipping or understates quality. A strict judge fails in the safer direction, *provided* TNR is genuinely high. With unreviewed AI labels and only 12 test Fails (TNR could plausibly be as low as 76%), this judge is **not ready to gate releases** — it is a working pipeline, not a verified guardrail.

## Limitations

- **Labels were AI-drafted and not reviewed by me.** Judge-versus-label agreement then measures one model against another, not against my judgment. Some of the "judge errors" are probably label errors (for example, optional honey in a paleo recipe, and a hedged "check for vegan" puff pastry, where the judge follows the written rule and the label doesn't).
- **Not my bot.** The traces come from the course's bot, so this says nothing about my prompt v2.
- **Hard queries, not real users.** The 60 queries are adversarial edge cases, so 80% doesn't predict real-world adherence.
- **The CI is too narrow.** The 600 new traces are 10 runs of each of 60 queries, so they aren't independent, but `judgy` treats them as if they were.
- **Few Fails.** 22 Fails in total, 12 in test.
- **No pass bar set in advance.** I looked at the dev numbers before deciding whether the judge was good enough, which breaks my own rule.
- **One dev iteration.** I froze the prompt after a single dev run instead of tuning it, because 5 disagreements are mostly noise.

## What I'd do next

1. Review the labels myself, then re-run the split, judge and report to see how far TPR, TNR and the corrected rate move.
2. Tighten the judge prompt against invented rules ("apply only the stated criterion, don't assume unstated facts") and check on dev whether TPR improves.
3. Run the judge on traces from my own bot (prompt v2), which is the measurement that matters for the product.
4. Report adherence per restriction, not one overall number.
5. Build a judge for my own failure mode from Module 2, "overrides an explicit request".

## Files

[`make_label_sample.py`](make_label_sample.py) · [`labelling.md`](labelling.md) · [`make_split.py`](make_split.py) · [`judge_prompt.md`](judge_prompt.md) · [`run_judge.py`](run_judge.py) · [`evaluate_new.py`](evaluate_new.py) · [`report.py`](report.py) · [`make_figure.py`](make_figure.py) · [`make_review_sheet.py`](make_review_sheet.py)
