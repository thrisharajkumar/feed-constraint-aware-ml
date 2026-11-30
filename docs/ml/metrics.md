# Evaluation metrics

Standard multi-label metrics treat every error equally. In FEED, sending spoiled food to a shelter is a **safety failure**, while sending good food to compost is only an **efficiency loss**. Implementation: `feed.metrics`.

```mermaid
flowchart TD
    E["A Stage 1 error"] --> Q{"Which direction?"}
    Q -- "unsafe food marked donatable" --> S["Safety failure<br/>weight ≫ 1"]
    Q -- "good food not donated" --> F["Efficiency loss<br/>weight 1"]
    S --> M1["Cost-weighted Hamming"]
    F --> M1
    S --> M2["Precision at fixed recall"]
    F --> M3["Hierarchy distance (EPA tiers)"]
    M1 & M2 & M3 --> R["Stage-1-attributable routing gap"]
```

| Metric | Function | What it answers |
|---|---|---|
| Cost-weighted Hamming loss | `cost_weighted_hamming` | Label errors weighted by direction; a false "donatable" costs 10× by default |
| Precision at fixed recall | `precision_at_recall` | Fix recall on unsafe items at e.g. 99%: how much good food do we wrongly block? |
| Hierarchy-aware distance | `hierarchy_distance` | How many EPA tiers away is the predicted best destination? Compost vs biogas = 0; donation vs landfill = 3 |
| Stage-1-attributable gap | `stage1_attributable_gap` | Value lost in Stage 2 *because of* Stage 1 errors, with both solved exactly |

## Precision vs recall in one line each

- **Recall:** of all unsafe items, how many did we catch?
- **Precision:** of all items we flagged, how many were really unsafe?

Safety systems fix recall very high, then keep precision as high as possible.

## Why the operating point depends on capacity

From the feasibility study: with ample shelter capacity, recall 0.99 at 10% false alarms forgoes 9.8% of surplus as donations; when shelter capacity binds, false alarms cost ≤ 0.1% of value, because other safe items fill the space. See [Feasibility study](../experiments/feasibility.md).
