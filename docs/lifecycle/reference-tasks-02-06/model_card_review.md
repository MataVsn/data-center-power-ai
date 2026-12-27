# Model card — Power case (review worksheet)

| Field | Source facts / open decisions |
|---|---|
| Target | Mean household load (kW); fictional study case |
| Intended use | Demand planning |
| Excluded use | Customer billing |
| Version currently active | v1 / power-run-01 |
| Owner | power operations lead (fictional) |
| Reviewer | power reviewer (fictional) |
| Source | power-snapshot-1 / synthetic / verified / cohort exercise only |
| Scheduled review | Batch 26 |
| Candidate | v2 / power-run-02; under_review, reviewer missing, review date missing |
| Candidate data source | power-snapshot-2 / synthetic / pending_review |
| Data steward | power data steward (fictional role) |
| Metric | MAE, kW |
| Priority segment | Evening; comparison daytime |
| Evaluation window | Batches 1–8, 480 labelled events at batch 10 |
| Evaluation details | See computed summary; review confidence, priority harm, and unresolved provenance separately |
| Training details | Not supplied; model types, hyperparameters, original training split and environment unknown |
| Limitations | Synthetic cohort data; delayed labels; eight evaluation batches; no validated generalization to other households, GPUs or facilities |
| Operational controls | Candidate not automatically activated; release selector and manual fallback illustrated separately |
| Actual team reviewers | To be assigned, independently verify |
| Approval decision | To be made by the team from documented evidence |
| Retirement scenario | Hypothetical batch 26; archived evidence retained, manual review if no eligible model |
