# Changelog

## 0.1.0 (2026-11-25)

First public release, accompanying the NeurIPS 2026 TCCML workshop paper.

- `feed` package: arrival-time safety gate with reasons, synthetic pilot district, SCIP / CP-SAT / greedy Stage 2 solvers, evaluation.
- Feasibility study as reusable functions and `feed reproduce`; reproduces the paper's numbers exactly.
- Original paper scripts preserved in `experiments/original/`, with provenance tests.
- Stage 1 model (`feed.models.FEEDNet`): EfficientNet encoder, cross-attention fusion, concept bottleneck, hard gate, cost-sensitive loss. Untrained.
- Multi-label split conformal prediction; safety-aware metrics.
- Apps: Streamlit demo, FastAPI backend, Expo phone app.
- MkDocs documentation with Mermaid flowcharts; CI for lint, tests, paper regression, mobile typecheck and docs.
