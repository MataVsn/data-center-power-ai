# AI Power Forecasting and Model Lifecycle Management

QAIRU AI+X coursework. The shared research theme is power-demand prediction for computing and data-center infrastructure and the reliable development, deployment and governance of forecasting models.

The project is intentionally open-ended: its initial scope is a forecast service with a documented interface, evaluation and model lifecycle. The assignments use a concrete academic scenario for measurable design comparison, not a fixed commercial product. Possible later directions include energy-demand planning, monitoring, capacity management, workload scheduling support, cooling optimization or independent model assurance. Further requirements and evidence will determine which direction to pursue.

## Assignment 1

| Course | Working material |
|---|---|
| AI Systems Architecture and MLOps | [Service design and ADR review](docs/architecture/assignment-01/Service_Design_Review.md) |
| Advanced MLOps and AI Lifecycle Management | [Power case brief](docs/lifecycle/assignment-01/Power_Case_Brief_Review.docx) |
| AI assistance | [Declaration](docs/ai-declaration/AI-Use-Declaration.md), [additional review record](docs/ai-declaration/AI_Assistance_Review.md) |

The architecture case uses real public GPU-node telemetry as a research example. The Advanced MLOps case uses the supplied synthetic household-power records for the teaching exercise; those rows are not measurements from a data center. Keep restricted datasets outside the repository.

On 27 December 2026, Temirlan reported team agreement on scheduled batch inference as primary, with online recomputation as fallback. Before submission the team verifies its assumptions, creates its own diagrams and analysis, and confirms the official roster and syllabus declaration. The repository currently contains design-stage material, not a trained or deployed prediction service.

Earlier working material: [architecture worksheet](docs/architecture/assignment-01/service-design.md), [dataset and calculation research notes](docs/architecture/assignment-01/design-review-notes.md), [lifecycle evidence notes](docs/lifecycle/assignment-01/review-notes.md).