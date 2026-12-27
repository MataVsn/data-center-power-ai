# Week 1 Power case — evidence and review notes

Use the instructor-supplied synthetic dataset exactly as given. It forecasts **mean household load in kW**, not data-center GPU power. The shared concept is power forecasting and model governance. The records allow cohort exercise only; no raw CSV has been uploaded.

| Task | Evidence / suggested interpretation | Why it matters |
|---|---|---|
| Select a case | power; demand planning; MAE (kW) | Evaluation matches numerical electricity-load forecasts. |
| Identify intended and excluded use | demand planning permitted; customer billing excluded | Approval for planning is not authorization for billing. |
| Confirm scope | evening is designated priority, daytime comparison | A missed high-demand period may affect demand planning; the team should explain the priority with its own reasoning, without asserting it is measured to be a peak. |
| Inspect v1 | active, owner power operations lead, reviewer power reviewer, power-snapshot-1 verified | Current record confirms registration and verified source for the permitted use. |
| Inspect v2 | under_review, owner power operations lead; blank reviewer; power-snapshot-2 pending_review | Missing evidence prevents a new use from being authorised merely because v2 exists. |
| Identify who can resolve the gap | power data steward reviews snapshot provenance; operations lead assigns reviewer; reviewer evaluates the permitted use | Suggested question: who will verify snapshot-2 and assign an independent reviewer before deciding whether v2 can be approved for demand planning? |
| Confirm data and timing | 1,440 events across 24 batches; 600 events in first ten batches, of which 579 outcomes known by batch 11 | Delay matters in later evaluation and update-policy tasks; no future labels used for a past decision. |
| Allocate five responsibilities | Neil: data provenance; Altynay Kassymova: statistical evaluation; Temirlan Abdykarimov: policy coding; Dias Y: update costs; Azat Yessen: governance | Five-person team is allowed as reported by the user; confirm full names and independent second reviewer for every decision. |

The source counts were checked by joining the original CSVs by event_id. Model records were copied from inventory.csv and source_records.csv; scope and metric from case_guide.csv. The original Week 1 brief remains in this folder. Confirm the priority rationale and reviewer question as a team. The current submission does not require performing the later v1/v2 statistical comparison, coding approval policy, simulating updates or retiring a model.
