# AI Power Forecasting and Model Lifecycle Management
## Assignment 1 — AI Systems Architecture and MLOps | Integrated working example, 27 December 2026

This is a worked design alternative prepared for discussion. The team must verify the figures, draw its own diagrams and make its own architecture decision as required by A2. The earlier 15-minute example is superseded if the team adopts the verified 15-minute-session dataset and 60-second forecast horizon. No model was trained, deployed or benchmarked.

### Proposed team responsibilities (five-person team, accepted by instructor as reported)
| Member | Role | Independent review focus |
|---|---|---|
| Temirlan Abdykarimov | Architecture and policy coding | Interface, service boundaries |
| Altynay Kassymova | Modelling and statistical evaluation | Data split, MAE and baseline |
| Azat Yessen | Governance, project coordination | ADR, evidence and approval |
| Dias Y (confirm official name) | Deployment and operational costs | Timing and cost assumptions |
| Neil (confirm official name) | Data provenance and monitoring | Source, licence, freshness and failure handling |

Assign an independent second reviewer for each team's final decision. Do not claim individual approval without it.

## Project scope

The project investigates time-series power forecasting for compute infrastructure and the lifecycle of predictive models. The one-minute GPU-node example is a controlled academic case used to compare inference architectures and establish measurable requirements. The final product direction is intentionally undecided. Potential later use cases include infrastructure monitoring, multi-horizon energy-demand planning, workload scheduling support, capacity management, cooling optimization, or independent model assurance. Each application would require suitable data, validation and an explicit new decision model; this assignment does not commit to implementing any of them.

## A. Decision and measurable constraints

**Task A1–A3.** Define who acts, what action is supported, the target and costs of mistakes.

**Candidate:** An infrastructure operations specialist reviews a forecast and decides whether to flag a potential demand excursion for capacity-planning review. Predict average GPU board power for one eight-GPU compute node during the next 60 seconds, in W (or kW after division by 1,000). The result should be available within 10 seconds of the telemetry cutoff. An illustrative planning threshold is 3,000 W for this node; it is a configurable review threshold, not a verified physical capacity limit. The service provides a forecast and evidence, not a command to workloads, cooling systems or power equipment. A one-minute mean cannot guarantee protection against instantaneous spikes.

**Why:** Kazakhstan's ministry describes plans for 300 MW of data-center capacity in 2027 in Data Center Valley, with later expansion towards 1 GW ([official infrastructure overview](https://www.gov.kz/org/maidd/activities/66796?lang=ru)). Better capacity planning is relevant, but those are plans, not operational measurements or evidence of the proposed system's effectiveness. Underestimating load can cause a missed demand excursion and an inaccurate capacity plan; overestimating load can generate unnecessary alerts and manual review. The model does not directly control electrical or cooling equipment.

**Task A4–A5.** Candidate workload consists of eight GPU forecasts and one aggregate per operator decision, every minute, with a common deadline of ten seconds from snapshot availability. Use the exact same eight GPU inputs, cutoff, model artefact and 60-second horizon for both architectures. Compare aggregate MAE in W to a persistence baseline which repeats each GPU's last completed one-minute mean. A candidate quality requirement is MAE <= 0.90 × baseline MAE (10% lower). This is an aspiration, not a measured result. Confirm N, deadline and quality target with the team. Split by complete experiment session, and use chronological validation windows within held-out sessions; never construct windows across the end of one session or randomly mix adjacent windows across training and evaluation.

## B. Dataset and service interfaces

**Task B1 — select evidence.** Recommended source: Elsayed, Al-Obaidi & Farag (2026), [Characterization of high-resolution AI data center training workloads on single and multiple GPU nodes](https://doi.org/10.1038/s41597-026-07496-6), published data descriptor; [data DOI](https://doi.org/10.6084/m9.figshare.31654879.v1) and [source repository](https://github.com/Ahmed-Elsayed95/High-resolution-AI-Data-Center-Training-Workloads-Dataset).

The publisher describes 32 high-performance node training sessions using H100/B200 (eight GPUs) and 40 single-machine RTX 3060 sessions. Each session is about 15 minutes; the node telemetry cadence is about 20 ms. Start with the node sessions and keep hardware types/session IDs separate. The dataset license listed by the source is CC BY-NC-ND 4.0; use for noncommercial coursework only, link to the original, and do not distribute modified data or use it in a commercial product without rights. Data-center sites in Kazakhstan do not supply these measurements.

**Direct access check on 27 December 2026:** the following public CSV was read via GitHub's API (blob SHA 1e2fc25845c4a5d8d76bbf541baf1f93e2a861eb). File name: [LLM_B200_8GPU_Node_Lamma8B_SeqLength2048_Deepspeedds_z3_BatchSize2.csv](https://github.com/Ahmed-Elsayed95/High-resolution-AI-Data-Center-Training-Workloads-Dataset/blob/main/Node_Dataset/Text%20Generation%20LLMs/B200/Batch_size/LLM_B200_8GPU_Node_Lamma8B_SeqLength2048_Deepspeedds_z3_BatchSize2.csv). Reported size 18,108,166 bytes. Read-only schema and coverage inspection found 45,000 rows, all 45,000 with eight finite nonnegative GPU power values; elapsed time 899.980 seconds (2025-09-22 02:05:42.531081 to 02:20:42.511236, source time zone unspecified). Sum of the eight board-power readings in the first row is 3,147.146 W. Sample aggregate instantaneous minimum 1,559.06 W, maximum 3,408.80 W and average 2,996.91 W. These are basic descriptive checks of one session, not model performance or whole-facility load. The sample also has blank CPU power and temperature in the first row; do not require those fields without separately checking availability. No raw data was copied to this repository. Validate additional sessions before training.

**Task B2 — proposed input and leakage check.** A row corresponds to one telemetry observation with source timestamp and measurements on one node. Available fields verified in the header: timestamp, gpu0_power_W … gpu7_power_W, gpu0_utilization_percent … gpu7_utilization_percent, gpuN_temp_C and gpuN_mem_used_MB. Use time-aligned past readings and causal rolling aggregates; create dataset identifiers from the session/file metadata. Use a normalized time axis where the source timezone is unknown, do not invent a UTC timezone for historical timestamps. Exclude any target-window reading such as gpu0_power_W measured after the cutoff from feature construction. Target y at cutoff t = mean over the next 60 seconds of sum(gpu0..gpu7 power_W). A 1-minute past window is proposed, not the only valid choice.

**Task B3–B5 — component alternatives for your own drawings.** The model is bottom-up: forecast each GPU and sum the eight predictions. Discuss a batch worker triggered by the agreed schedule, a request handler triggered by operator demand, and a common service (validation, feature transforms, approved forecast model, aggregation, metadata). Both paths share the same immutable cutoff snapshot, and both return the result before the operator takes action. Show telemetry source, scheduler or request, validation, inference, combination, output publication and action; draw the service boundary and separate external responsibilities, including human review, telemetry acquisition and external operational safeguards. The course explicitly assigns drawing to the team. The following two Mermaid examples are AI-assisted illustrations for the team to understand, redraw and adapt (not a representation of diagrams authored by students).

### Batch inference - reference diagram

```mermaid
flowchart LR
  TEL["Telemetry source (external)"] --> BUF["Immutable cutoff snapshot"]
  SCH["Minute scheduler (external)"] --> JOB
  subgraph S["Forecast service boundary (illustrative)"]
    JOB["Batch job"] --> VAL{"Validate: cutoff, 8 GPU IDs, freshness"}
    BUF --> VAL
    VAL -->|valid| FEAT["Past-only features"]
    FEAT --> MODEL["Approved model: 8 vectorized forecasts"]
    MODEL --> SUM["Sum GPU forecasts"]
    SUM --> STORE["Publish versioned result"]
    VAL -->|invalid| ERROR["Invalid/stale result; no forecast"]
  end
  STORE --> UI["Operator dashboard"]
  ERROR --> UI
  UI --> DEC["Human decision: flag / normal / manual review"]
```

### Online inference - reference diagram

```mermaid
flowchart LR
  OP["Operator / planning tool (external)"] --> REQ["On-demand request: node, snapshot, horizon"]
  SRC["Telemetry store (external)"] --> SNAP["Same immutable cutoff snapshot"]
  subgraph S["Forecast service boundary (illustrative)"]
    REQ --> API["Request handler"]
    API --> VAL{"Validate snapshot and freshness"}
    SNAP --> VAL
    VAL -->|valid| F["Identical past-only features"]
    F --> M["Run 8 per-GPU forecasts"]
    M --> A["Aggregate and add model/version metadata"]
    A --> RESP["Return matching result"]
    VAL -->|invalid| ERR["Explicit failure; no forecast"]
  end
  RESP --> OP
  ERR --> OP
  OP --> ACT["Human decision / manual review"]
```

Both visual examples keep operational intervention and electrical protection outside the service. The forecast supports a human planning review; it is not proof that a physical limit is safe.

**Task B6–B7 — example contract for discussion.** Example figures below are synthetic, not model measurements; the production-style UTC timestamps are fictional API timestamps, not a claim about the dataset's source timezone.

Input (illustrative):
- node_id: string, e.g. "b200-node-01"
- snapshot_id: string, e.g. "snapshot-42"
- cutoff_utc: ISO 8601 UTC string, e.g. "2026-12-27T10:00:00Z"
- gpu_ids: integer array [0,1,2,3,4,5,6,7]
- history: array of timestamped GPU telemetry or a reference to the immutable snapshot, using the preceding 60 seconds only
- horizon_seconds: integer, 60

Corresponding example output:
- node_id: "b200-node-01", snapshot_id: "snapshot-42"
- cutoff_utc: "2026-12-27T10:00:00Z", target_end_utc: "2026-12-27T10:01:00Z"
- predictions_W: [380,410,390,400,405,390,395,360], sum = 3,130 W
- predicted_total_gpu_power_W: 3130 (number; 3.13 kW)
- model_version: "candidate-v1" (string)
- status: "ok" (string)

Batch publishes an immutable result record keyed by node and cutoff; online returns that same schema on demand. The contract is an illustrative proposal and should be expressed in the team's actual interface specification, including timestamp, field types and units. 

**Task B8 — validation / fail closed.** Require exactly eight unique GPU IDs, finite nonnegative power readings, and an expected time range with no post-cutoff feature. For a candidate freshness gate, reject a missing GPU or the latest observation more than 2 seconds older than the agreed snapshot cutoff. Rejected requests return invalid_data or stale_data, no fabricated prediction, and a reason; operator reviews manually. Confirm that the gate is proportional to the source cadence and real availability conditions.

## C. Worked timing example and ADR discussion

**Task C1–C2.** Consider these unmeasured estimates for the same eight-GPU snapshot and 10-second time limit. Include a bounded wait until the scheduled execution, not an arbitrary comparison using different cutoffs.

| Component (s) | Scheduled batch | Online sequential |
|---|---:|---:|
| Trigger waiting / queue | 0.50 | 0.00 |
| Shared snapshot fetch and validation | 0.80 | 0.80 |
| Eight GPU predictions | 0.60 estimated vectorized inference | 8 × 0.35 = 2.80 |
| Publishing or returning usable result | 0.40 | 0.40 |
| Total | 2.30 | 4.00 |
| Deadline 10 s | Meets | Meets |

For simultaneous action requests at the same cutoff, input age at delivery is 2.3 s and 4.0 s respectively, ignoring upstream telemetry lag (which must be added equally if present). Between scheduled refreshes the cached result may become nearly one minute old; it must show cutoff/version and expire. With four ideal online workers, the inference stage becomes ceil(8/4) × 0.35 = 0.70 s, total 1.90 s; a single vectorized online request could also reduce overhead. These scenarios show why the workload and queueing assumptions matter. Confirm or replace the figures and calculate the final comparison from your own chosen assumptions.

**Task C3–C7.** Candidate ADR title: "Select periodic bottom-up power forecasting with on-demand recomputation as fallback." The batch option suits periodic operator monitoring, produces a complete dashboard prediction per cycle and avoids repeated requests for the same information. Its disadvantage is stale results or missed batch execution; show snapshot age, set a TTL and suppress forecast-based alerts on invalid data. Online is responsive to a fresh request but repeated requests can add overhead and queueing. Both meet the illustrative deadline. An example reconsideration condition is p95 delivery above 10 s or missed/stale results on more than 1% of minute cycles, measured in a fixed representative trial. If online achieves lower p95 under identical inputs while meeting the freshness and cost targets, reconsider using it as primary. These thresholds are discussion targets only. The team subsequently confirmed the working architecture choice (see ADR review record). The timing and reconsideration thresholds remain illustrative until independently validated. No performance measurement or power savings is claimed.

### Current research informing the alternatives (not copied ADRs)
- Dalland et al., [Minute-Scale Forecasting of AI Data-Center Power and Cooling Load Using GPU-Level Telemetry](https://arxiv.org/abs/2612.15332), 9 December 2026, preprint. Bottom-up GPU forecasting with quantile PatchTST and adaptive correction; consider this as a later model comparison. Do not import the paper's reported accuracy as our own; the paper uses MIT Supercloud data and a different experiment.
- [TAPAS: Thermal- and Power-Aware Scheduling for LLM Inference in Cloud Platforms](https://www.microsoft.com/en-us/research/publication/tapas-thermal-and-power-aware-scheduling-for-llm-inference-in-cloud-platforms/) (Microsoft Research). Historical power and temperature inform GPU workload placement and request routing. It illustrates a potential later application area, not a commitment to any specific operational product.
- Mughees et al., [Short-Term Load Forecasting for AI-Data Center](https://arxiv.org/abs/2503.07756), March 2025, accepted IEEE PES General Meeting. Learning-based time-series methods such as LSTM, GRU and 1D-CNN are candidate baselines.
- [Hardware Lifecycle-Aware Power Planning in Commercial Hyperscale Datacenters](https://www.usenix.org/conference/osdi26/presentation/li-ruihao), OSDI 2026. Hardware/workload heterogeneity matters; stratify evaluation by H100 vs B200 and job configuration.

Team deliverables before submission: confirm data/license and names; draw two diagrams; verify the timing assumptions independently and record the team's own decision, trade-off and reconsideration condition in the ADR. Submit a checked final commit with instructor access. This note is a reference, not a claim that these student-owned steps are complete.

## ADR review record

**Status: ACCEPTED as a working architecture choice, 27 December 2026.** Temirlan reported team confirmation of scheduled batch inference as the primary path, with on-demand online recomputation as fallback. This records the team's stated choice; independent verification of estimates, actual reviewer sign-off and the team's own diagrams/analysis have not been documented. No training, benchmark, deployment or physical power savings are claimed.

Review references: [batch path](#batch-inference---reference-diagram), [online path](#online-inference---reference-diagram), [estimated latency](estimated_latency_reference.svg). Both diagrams are the existing AI-assisted examples, not student-authored diagrams.


## Supplemental review figure

AI-assisted visualisation of the existing illustrative timing estimates (not measured performance, not a student-authored architecture diagram).

![Illustrative latency comparison](estimated_latency_reference.svg)
