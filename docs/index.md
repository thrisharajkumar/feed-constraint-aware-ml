# FEED

**Food-waste Evaluation via Explainable Destination-routing.** FEED looks at a photo of surplus food plus a few facts about it, decides which useful destinations are *safe* for it (people, animals, compost, biogas), and then picks the exact facility that should receive it, so the food never defaults to landfill, where it rots into methane.

!!! success "Accepted at NeurIPS 2026"
    *FEED: Constraint-Aware Machine Learning for Climate-Impact-Aware Surplus Food Diversion and Methane Mitigation*, Thrisha Rajkumar. Tackling Climate Change with Machine Learning workshop, NeurIPS 2026 (Sydney).

```mermaid
flowchart LR
    A["📷 Photo + metadata"] --> B["Stage 1<br/>constraint-aware<br/>classifier"]
    B --> G{"Safety gate<br/>at projected arrival"}
    G --> C["Valid destination set<br/>donation · feed · compost · biogas"]
    C --> D["Stage 2<br/>facility assignment"]
    D --> E1["NGO / shelter"]
    D --> E2["Livestock farm"]
    D --> E3["Compost → fertiliser"]
    D --> E4["Digester → bio-CNG"]
    D -. "transit time per facility" .-> G
    classDef gate fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    class G gate;
```

## Three ideas that make FEED new

<div class="grid cards" markdown>

-   :material-format-list-checks: **More than one right answer**

    Destination choice is *multi-label*: an item can be valid for several destinations at once, so when donation fails there is always a principled fallback before landfill.

-   :material-clock-alert-outline: **Safety checked at arrival, not pickup**

    The gate adds up time out of temperature control *until the food reaches that specific shelter*. In simulation, a pickup-only check sends 2.7% (up to 10%) of donated food past the 4-hour limit.

-   :material-map-marker-path: **Prediction connected to action**

    Every routed item ends at a real endpoint with an auditable emissions outcome, following the EPA Wasted Food Scale.

</div>

## What is in this repository

| Part | Status | Where |
|---|---|---|
| Arrival-time safety gate | Implemented, tested | `src/feed/gate.py` |
| Stage 2 exact solver (SCIP), CP-SAT and greedy baseline | Implemented, tested | `src/feed/assignment.py` |
| Synthetic pilot district + feasibility study | Reproduces the paper exactly | `src/feed/experiments.py`, `feed reproduce` |
| Stage 1 model (EfficientNet + cross-attention + concept bottleneck) | Architecture implemented; awaiting pilot data | `src/feed/models/` |
| Conformal prediction, safety-aware metrics | Implemented, tested | `src/feed/conformal.py`, `src/feed/metrics.py` |
| Streamlit demo, FastAPI backend, Expo phone app | Working prototypes | `apps/` |

!!! warning "Prototype"
    All data is synthetic, and the image model is not yet trained. Nothing here should be used for real food-safety decisions.

[Get started :material-arrow-right:](getting-started.md){ .md-button .md-button--primary } [Read the ML design](ml/index.md){ .md-button }
