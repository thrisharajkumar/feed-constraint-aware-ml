# Provenance

The numbers in the paper came from four scripts written in October 2026. They are kept unchanged in `experiments/original/`, so anyone can check published numbers against the code that produced them.

| Original | Refactored into | Check |
|---|---|---|
| `feed_sim.make_instance`, `predict_concepts` | `feed.simulation` | Identical instances for the same seed (same random-call order) |
| `feed_sim.valid_pairs`, `danger_hours_at_arrival` | `feed.gate` | Identical valid pairs |
| `feed_sim.solve_mip`, `solve_exact`, `solve_greedy`, `evaluate` | `feed.assignment` | Same model, same objective |
| `mip.py`, `run2.py C`, `sens.py` | `feed.experiments`, `feed reproduce` | Same headline numbers |

```mermaid
flowchart LR
    O["experiments/original/<br/>paper scripts (frozen)"] -- "tests/test_provenance.py<br/>same instances + gate" --> P["src/feed/<br/>tested package"]
    P -- "tests/test_paper_results.py<br/>2.7% · 10% · 0.37% · 1.16%" --> N["Paper numbers"]
    O --> N
```

What changed in the refactor, without changing results:

- Constants moved into a frozen `SimConfig` dataclass, so assumptions can be varied without editing code.
- The gate returns **reasons** (`GateDecision`) as well as yes/no, which the apps display.
- The pickup-only ablation became a gate mode (`mode="pickup"`) instead of an inline loop.
- Shelter capacity for the "ample" experiment is a parameter, not a module global.
- Facilities are looked up by id, not by list position.
