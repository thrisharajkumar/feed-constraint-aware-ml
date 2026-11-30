# Repository layout

```text
feed-constraint-aware-ml/
├── src/feed/                  # the Python package (pip install -e .)
│   ├── config.py              # SimConfig: every assumption in one place
│   ├── domain.py              # Item, Facility, travel
│   ├── gate.py                # arrival-time safety gate + reasons
│   ├── simulation.py          # synthetic district + simulated concept detector
│   ├── assignment.py          # Stage 2: SCIP, CP-SAT, greedy, evaluate
│   ├── experiments.py         # Table 1, gate ablation, detector sensitivity
│   ├── metrics.py             # safety-aware metrics
│   ├── conformal.py           # multi-label split conformal prediction
│   ├── pipeline.py            # route one item / a batch (used by the apps)
│   ├── cli.py                 # `feed reproduce`, `feed route`
│   └── models/                # Stage 1 network (PyTorch, optional)
│       ├── feednet.py         # EfficientNet + cross-attention + concept bottleneck + hard gate
│       ├── losses.py          # cost-sensitive BCE, joint CBM loss
│       └── train.py           # training loop + synthetic smoke-test dataset
├── apps/
│   ├── streamlit/             # browser demo
│   ├── api/                   # FastAPI backend
│   └── mobile/                # Expo / React Native phone app
├── experiments/original/      # frozen scripts that produced the paper's numbers
├── results/                   # reproduced results (summary.md, results.jsonl)
├── tests/                     # pytest: unit, provenance, paper regression, API, model
├── docs/                      # this MkDocs site
├── .github/workflows/         # CI (lint, tests, docs build) and docs deploy
├── pyproject.toml · Makefile · mkdocs.yml · CITATION.cff · LICENSE
```

```mermaid
flowchart TB
    cfg[config] --> dom[domain]
    dom --> gate
    dom --> sim[simulation]
    gate --> asg[assignment]
    sim --> exp[experiments]
    asg --> exp
    gate --> pipe[pipeline]
    asg --> pipe
    pipe --> cli
    exp --> cli
    pipe --> apps["apps/api · apps/streamlit"]
    models["models (torch)"] -. "time_ok from gate" .-> gate
```

`feed` has no heavy dependencies at import time: PyTorch is only imported inside `feed.models`.
