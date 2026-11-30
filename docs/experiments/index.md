# Experiments

The feasibility study tests the system end to end on a synthetic pilot district, with a simulated concept detector in place of images. It answers three questions:

1. **Is Stage 2 solvable today?** Exact solver vs. the capacity-and-distance rule, from 10 to 1,000 items.
2. **Does the arrival-time gate matter?** A pickup-time visual check vs. the full gate, with a perfect detector.
3. **How does detector quality trade safety against value?** Four recall / false-alarm operating points.

```mermaid
flowchart LR
    G["make_instance(n, seed)<br/>synthetic district"] --> D["predict_concepts<br/>(recall, false alarms)"]
    D --> V["valid_pairs<br/>arrival or pickup gate"]
    V --> S["solve_mip · solve_greedy"]
    S --> E["evaluate<br/>vs ground truth"]
    E --> R["results/results.jsonl<br/>results/summary.md"]
```

```bash
feed reproduce --quick   # about a minute
feed reproduce           # paper settings, about 10 minutes
```

- [Feasibility study](feasibility.md): setup, every assumption, and the reproduced results.
- [Provenance](provenance.md): the original scripts behind the paper, and how the refactor is checked against them.
