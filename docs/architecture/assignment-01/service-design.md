# Data Center Power Forecasting and AI Lifecycle Management
## Assignment 1 — AI Systems Architecture and MLOps

**Team working draft — 27 December 2026.** The instructor has agreed, as reported by the team, to the data-center theme and a five-person team. Confirm the official spelling of all names before submission. The course requires the team to produce its own diagrams, analysis and architecture decision. Yellow-flag items marked **TEAM DECISION** must be completed by members; the options and examples below are discussion material, not experimental findings.

### Team responsibilities (proposed)
| Name | Lead | First deliverable |
|---|---|---|
| Temirlan Abdykarimov | Service architecture and interface design | Compare the two inference paths; define service boundary |
| Altynay Kassymova | Modelling and evaluation | Define label, chronological split, baseline and quality target |
| Azat Yessen | Governance and design review | Review assumptions, access rights, risks and ADR |
| Dias Y [confirm full name] | Deployment and operational costs | Estimate compute and latency; compare operating costs |
| Neil [confirm full name] | Monitoring and data provenance | Validate records, timestamps and freshness; define failure alerts |

Each design assumption and decision must have a second team reviewer. Appoint one reviewer per deliverable and record their agreement.

## A. Decision and measurable constraints

**Proposed scope.** An operator responsible for compute capacity would like advance warning of high electrical load. The service forecasts future power demand and helps the operator decide whether to start or defer an additional non-critical batch workload. It is a decision-support service, not a controller of electrical equipment or an automatic shutdown system.

### A1–A3. Decision, target and errors

- Decision maker: data-center operations engineer (proposed).
- Action: approve, defer or manually investigate a flexible compute job. The operator remains responsible for the decision.
- Target candidate: mean electrical power in the next 15-minute interval for a defined power domain. Use the unit actually supplied by the selected dataset (for example a normalized power-utilization fraction if absolute kW is not available). Do not convert normalized values to kW without known capacity.
- Underprediction can allow extra flexible workloads when actual demand is high. Overprediction may unnecessarily defer useful work and waste operational capacity.
- **TEAM DECISION:** define the exact decision deadline, prediction horizon, unit and what a high-risk forecast means. If the source contains only utilization, limit the conclusion to relative load; do not claim measured financial savings.

### A4–A5. Workload and model quality

Both paths must use the same snapshot cutoff, zone list, prediction horizon, model artefact, validation rules and workload. Agree on these before comparing the designs.

| Parameter | Candidate / entry to complete |
|---|---|
| Number of zones per decision (N) | **TEAM DECISION** [select a defensible workload; justify why] |
| Input snapshot time | **TEAM DECISION** [e.g. completed interval ending at t] |
| Action deadline | **TEAM DECISION** [seconds after snapshot becomes available] |
| Prediction target | **TEAM DECISION** [finish A1–A3] |
| Baseline | Persistence, using last available observation; team to confirm |
| Quality measure | MAE, in the selected target's units |
| Quality target | **TEAM DECISION** [choose and justify a numeric relative improvement over baseline] |

For example, a quality requirement expressed as relative improvement r is MAE_model <= (1 − r) × MAE_baseline. Calculate errors on chronologically held-out data with no future information. No model has been trained or timed in Week 2; mark proposed numbers as estimates.

## B. Data flow and interface

### B1–B2. Dataset and feature availability

Potential primary source: Google, [PowerData 2019 traces](https://github.com/google/cluster-data/blob/master/PowerData2019.md). The publisher describes 57 power domains in Google data centers, alongside its May 2019 cluster trace, and specifies a CC-BY license. Its [documentation](https://github.com/google/cluster-data/blob/master/power_trace_documentation.pdf) and [example notebook](https://github.com/google/cluster-data/blob/master/power_trace_analysis_colab.ipynb) describe access and querying. Inspect a permitted sample before declaring exact field names, units, time granularity or successful access.

Alternative: Borghesi et al., [M100 dataset: time-aggregated data for anomaly detection](https://zenodo.org/records/7541722), Zenodo, 2023, DOI 10.5281/zenodo.7541722. Its source describes 15-minute node-level aggregates, including power and other sensor metrics. Select a manageable subset (one node or rack); verify access, licence, metric definitions and coverage. Node power is not total facility power.

**TEAM DECISION:** select one accessible source; provide an actual field list, sample row, licence, time range and unit. Record exact source and retrieval date. Define what one row represents. Choose past readings, a timestamp and domain identifier available by cutoff; any derived lag/rolling feature must use only completed intervals. A future target-interval reading or feature computed from it is a leakage risk; name the exact source field to exclude.

The supplied QAIRU lifecycle case `power` concerns **mean household load in kW**, not actual data-center measurements. Its source record permits cohort exercise only. It provides a separate, offline model-governance fixture for Advanced MLOps. Do not publish or relabel those synthetic rows as measured data-center data.

### B3–B5. Architecture paths and boundaries

Design alternatives to compare:
- Scheduled batch: after an agreed cutoff, a scheduler requests a snapshot for the fixed zone list, performs validation and inference, and publishes a results table for the operator.
- Online: the operator's decision request identifies the same zone list and data cutoff. The API retrieves/validates inputs, infers and returns the matching forecast before the action deadline.

**TEAM DIAGRAM 1 — batch:** insert your own diagram. Identify the scheduler, input source, validation, inference, output, operator action and service boundary. Show external telemetry, operator and scheduler responsibilities.

**TEAM DIAGRAM 2 — online:** insert your own diagram. Identify the request trigger, same snapshot and cutoff, validation, inference, response, operator action and service boundary.

Both paths should make model version and data freshness visible. The operator acts outside the prediction service; do not present forecasts as commands to electrical infrastructure.

### B6–B7. Data contract (illustrative API example, not a source row)

Candidate normalized utilization contract, if the chosen data source supports that unit:

```json
{
  "domain_id": "example-zone",
  "data_cutoff_utc": "2019-05-15T12:00:00Z",
  "history": [
    {"period_end_utc": "2019-05-15T11:45:00Z", "utilization_fraction": 0.64},
    {"period_end_utc": "2019-05-15T12:00:00Z", "utilization_fraction": 0.70}
  ],
  "horizon_minutes": 15
}
```

```json
{
  "domain_id": "example-zone",
  "data_cutoff_utc": "2019-05-15T12:00:00Z",
  "target_period_end_utc": "2019-05-15T12:15:00Z",
  "predicted_utilization_fraction": 0.73,
  "model_version": "v1",
  "status": "ok"
}
```

These fictional values illustrate matching IDs, cutoff and time horizon, not measured model quality. Candidate types: domain ID (string), timestamps (ISO 8601 UTC string), utilization (number, dimensionless ratio), horizon (integer, minutes), version and status (strings). Define prediction as the mean across the target interval. Use kW fields instead if verified measurements are in kW. Batch publishes one result per domain in a timestamped output table; online returns corresponding results via API.

**TEAM DECISION:** adapt the contract to verified fields and chosen workload. Define the published record or endpoint name and how the operator obtains the result.

### B8. Validation and handoff

Options to evaluate: reject missing readings, unknown domains, timestamps after the cutoff or records beyond a configured freshness threshold. If the input is invalid, return a named invalid/stale status without an invented prediction; make the operator aware that a manual review is needed. **TEAM DECISION:** specify the precise validation rule (including threshold), failure response and human responsible.

## C. Architecture decision record (ADR-001)

Status: **Proposed; not yet decided by the team**

### C1–C2. Timing calculation worksheet

Use identical N zones, snapshot availability time and deadline D. Include any time waiting for the trigger, data, validation, queue and publication.

| Component (seconds) | Batch | Online |
|---|---|---|
| Waiting from common request/decision trigger to execution | [estimate] | [estimate] |
| Snapshot fetch and validation | [estimate] | [estimate] |
| Inference | [estimate full batch] | [N, per-zone time, effective concurrency] |
| Publishing / returning usable results | [estimate] | [estimate] |
| Total | [sum] | [sum] |
| Meets common deadline D? | [yes/no] | [yes/no] |

Batch total = waiting + common data preparation + batch inference + publication. For online inference with k independent equally fast parallel calls, a simple estimate is ceil(N/k) × per-call time plus non-overlapping overhead; if work shares a bottleneck, model queueing rather than assuming ideal parallelism. Clarify whether request preparation is per call or shared, and avoid counting it twice.

**TEAM CALCULATION:** choose justified estimates, fill in the table and calculate both totals. Compare both after including the real waiting time. Mark all unmeasured times as estimates; no performance test is claimed. Use the same source cutoff for both.

### C3–C4. Freshness and operational comparison

Define freshness at the operator action as action timestamp minus the latest input timestamp. Compute both values based on your chosen timing assumptions. Consider one concrete issue (e.g. scheduler failure and stale batch output, API outage or burst costs). Explain how the operator experiences it, not just an implementation trade-off.

### C5–C7. Decision and review trigger

**TEAM DECISION:** select batch or online (or explain why the selected design uses one as its primary path). Justify your choice from the completed workload, deadline, quality and freshness calculation. Identify one drawback and mitigation. State a measurable event that would trigger a new ADR, such as a defined increase in end-to-end latency, a stricter freshness requirement, a workload threshold, or a reliability target. Do not treat either option as chosen until the team has reviewed the comparison.

## Submission checklist (20 points)

- A: decision maker, action, deadline; target, unit, horizon; consequences of both errors; workload and deadline; numerical metric/baseline/target.
- B: source and record, available features/leakage risk, both team diagrams, boundaries, contract fields/types/units/timestamps, matching example and delivery, validation/fallback.
- C: both elapsed-time calculations including waiting, freshness, operational issue, justified decision, drawback and mitigation, measurable reconsideration trigger.
- Confirm all team names and leads; attach the syllabus AI declaration with each student's actual use and verification.
- Commit final documents and diagrams to the shared Git repository; verify access for the instructor. Submit the repository URL, exact commit hash and relative path in the LMS before 21:59 Astana time on 27 December 2026. No training, API implementation or deployment is required for this assignment.
