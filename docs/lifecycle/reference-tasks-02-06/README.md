# Power forecasting — lifecycle study pack

**Status:** AI-assisted exploratory calculations and example procedures, for team review. This is not a validated student submission or an adopted release policy. The detailed assignment sheets and syllabus instructions for Tasks 2–6 were not supplied. Check them before submitting; validate the calculations, independently choose and justify the policy, record each member's actual contribution and disclose AI assistance as required.

## Scope

This pack keeps the term project broad: AI power forecasting and model lifecycle management. It does not commit the team to power-aware job scheduling, cooling control or a specific commercial product. The lifecycle course uses the teacher's fictional **power** case (mean household load in kW). The architecture course uses independently sourced GPU telemetry. They are intentionally different datasets; neither the numbers below nor synthetic credits establish real data-center savings.

Source: QAIRU_Lifecycle_Cases.zip, supplied by the instructor. The original ZIP and all records remain unchanged. The original archive is required to rerun the example and is not included here.

## Reproduce

Python 3.9+; no packages or network required.

```sh
python inspect_power.py /path/to/QAIRU_Lifecycle_Cases.zip --out example_results
```

Use `py` instead on Windows if necessary. Inputs are joined by event ID (not row order); one-to-one IDs, 24 batches × 60 events and outcome availability are checked. The original example policy is in `example_policy.json`, written before inspecting the candidate results. It is a worked example, not the team's final thresholds.

## Tasks 2–3: candidate review

Initial evaluation uses only batches 1–8 at the start of batch 10 (480 outcomes). Lower mean absolute error (MAE) is better. Evening is the priority segment defined by the case guide.

| Segment | Events | v1 MAE, kW | v2 MAE, kW | Relative change | Paired 95% interval, kW (v2−v1) |
|---|---:|---:|---:|---:|---|
| Overall | 480 | 0.152610 | 0.139415 | −8.65% | [−0.023268, −0.003221] |
| Evening | 120 | 0.153242 | 0.234923 | +53.30% | [+0.065334, +0.096052] |
| Daytime | 360 | 0.152400 | 0.107579 | −29.41% | [−0.054549, −0.034218] |

Whole-batch paired bootstrap: 10,000 draws, seed 20261227, sample 8 batches with replacement; use the same batch draws for each segment. Percentile intervals describe uncertainty under the empirical batch distribution, not a guaranteed population effect. Eight batches is a small sample; temporal dependence or shift makes intervals optimistic. No future batches influence this initial comparison.

Example acceptance policy: at least 5% overall MAE improvement; no more than 5% evening harm; both 95% relative-change intervals must lie on the acceptable side. With approved evidence, an interval clearly outside either acceptable range is grounds to reject; otherwise uncertain results are held. In actual source data v2 has no reviewer, no review date, and a pending source review. The example gate holds it on evidence first. A separate hypothetical completion of evidence would still reject the candidate due to evening harm. Customer billing is excluded and rejected independent of quality. Artificial interval fixtures test APPROVE, HOLD and REJECT; those fixtures are not results from the power dataset.

An optional asymmetric error-cost illustration treats underestimate as twice the cost of a same-sized overestimate. Weighted scores are 0.22394 and 0.20712 kW-equivalent loss units, respectively, not currency. This assumption is a teaching example: the case does not quantify actual financial impact. The team must independently choose/justify its preferred thresholds and cost interpretation.

## Tasks 4–5: update-policy simulation

The exercise uses v1 independently of v2 approval. At the start of each batch b=11…24, only prior outcomes with available_batch <= b can influence the calibration. The source's additive update uses the three most recent complete batches (b−4…b−2, 180 events). Start with a zero correction; clip numeric forecasts at zero. Save predictions before scoring; all 840 test predictions are scored at batch 26. Each refit costs 4 fictional credits.

The example fixed schedule is 11, 15, 19, 23. The example evidence trigger checks the absolute difference between the proposed correction and currently applied offset (>=0.15 kW), a 2-batch cooldown, and >=80% evening label coverage in the previous four batches. Coverage uses known labels divided by events from **the same window** at the current cutoff. Unlabelled outcomes do not count as known. The two policies have identical data/credit constraints.

| Example | Refit batches | Credits | Overall MAE kW | Evening MAE kW | Daytime MAE kW |
|---|---|---:|---:|---:|---:|
| Unadjusted v1 | none | 0 | 0.281880 | 0.288532 | 0.279663 |
| Fixed, budget 16 | 11,15,19,23 | 16 | 0.206717 | 0.218251 | 0.202873 |
| Trigger, budget 16 | none | 0 | 0.281880 | 0.288532 | 0.279663 |
| Fixed, budget 8 (changed assumption) | 11,15 | 8 | 0.277912 | 0.284963 | 0.275562 |
| Trigger, budget 8 | none | 0 | 0.281880 | 0.288532 | 0.279663 |

The example evidence policy does not update because evening coverage is 75% in every four-batch window; the most recent evening labels arrive late. This is an important finding about the example policy, not a reason to conceal its failure. Record skips. For an **explicitly post-hoc sensitivity analysis**, lowering only the coverage threshold to 75% yields updates at batches 18 and 21, cost 8 credits, overall MAE 0.204333, evening MAE 0.220099, daytime MAE 0.199077. That sensitivity is *not a preregistered test*, cannot fairly establish superiority, and would need fresh held-out data before claiming improvement. The team should decide whether to adjust the coverage denominator/window or threshold and explain why, before its own evaluation.

Files contain the per-batch log and saved predictions for the primary and changed-budget examples, as well as a separate sensitivity log. The script scores only after predictions have been recorded and tests the retirement selector. No cloud resources or real training costs were used.

## Task 6: model retirement example

Use a separate copy of the inventory. The scenario in the README is hypothetical: the owner withdraws permission for v1. The example uses effective batch 26. The original current register selects active v1 for demand planning, whereas the retirement copy excludes v1. v2 has not been approved, so there is no active eligible version. Route pending and new unreviewed requests to a human reviewer; retain prior decisions and provenance. No actual model or record has been retired.

## What to verify and complete as a team

- Check the upcoming formal assignment requirements and AI-use rules; this zip's README is only the course overview.
- Re-run the supplied data and confirm independently that the summary matches.
- Agree the mistake costs, confidence and thresholds before the team's evaluation. Explain the small-sample limitation in your own words.
- Assign the actual evidence steward, statistical evaluator, policy coder, cost analyst and governance owner, and an independent second reviewer for each decision. Rotate after Week 5 per Week 1 instructions.
- Complete model card limitations and real approval/retirement decisions; record contributing members and an actual review date. Do not sign the hypothetical example or present AI-generated analysis as independently produced.
- Retain the supplied original files and keep new outputs separate. The dataset's use limit is cohort exercise only; do not distribute publicly.
- For the final defense, prepare a register, data and analysis, decision rules, policy log, model card, retirement evidence, and one actual contribution per member. The separate live individual assessments use separate scenarios.

## Pack contents

- `inspect_power.py` — runnable example calculation/evidence checker
- `example_policy.json` — example parameters
- `results/summary.json` — full numerical results and source archive SHA-256
- `results/policy_log.csv`, `saved_predictions.csv` — primary simulation and changed-budget logs/predictions
- `results/posthoc_coverage_sensitivity_log.csv` — exploratory sensitivity trace
- `results/retirement_example.json`, `example_decision_log.csv` — hypothetical retirement demonstration and decisions
- `model_card_review.md` — factual model-card inputs and questions for the team's review

AI assistance: ChatGPT/Vector, 27 December 2026, inspected supplied synthetic records, coded and ran illustrative offline analysis, prepared reference documentation. The actual team must independently verify and complete its declared contributions. No actual release or deployment occurred.

Repository note: the event-level saved_predictions.csv is generated locally by running the script against the instructor archive; it is deliberately not committed. The existing Assignment 1 files are unchanged. Only share this case within the authorized course cohort.

## Supplemental reference chart

AI-assisted plot of the computed synthetic case metrics. The team must verify and interpret these results independently.

![Candidate MAE by segment](candidate_mae_reference.svg)
