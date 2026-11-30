# Stage 2: facility assignment

Stage 2 is optimisation, not prediction: given every item's valid (item, facility) pairs and every facility's capacity, assign items to capture the most value. At pilot scale it is solved **exactly**; learned routing is the target for the dynamic, city-scale setting. Implementation: `feed.assignment`.

## Why it is hard

Items compete for nearby capacity. Giving the nearest shelter to the first three requests can be worse overall than a coordinated split.

```mermaid
flowchart LR
    I1["Item 1 · rice 8 kg"] --> A["Shelter A<br/>near · room for 2"]
    I2["Item 2 · curry 6 kg"] --> A
    I3["Item 3 · bread 3 kg"] --> B["Shelter B<br/>far · room for 2"]
    I5["Item 5 · salad 2 kg"] --> B
    I4["Item 4 · dal 5 kg"] -. "A full, B too far<br/>for its time budget" .-> C["Compost site"]
```

## Formulation: a generalised assignment problem

Let \(x_{ij} = 1\) if item \(i\) goes to facility \(j\). With \(q_i\) kg, value \(v_j\) per kg (donation 4, feed 3, compost 2, biogas 2), road distance \(d_{ij}\), and capacity \(C_j\):

\[
\max_{x}\; \sum_{i}\sum_{j} q_i\,\big(v_j - 0.02\,d_{ij}\big)\,x_{ij}
\]

\[
\text{s.t.}\quad \sum_j x_{ij} \le 1 \;\;\forall i, \qquad \sum_i q_i\,x_{ij} \le C_j \;\;\forall j, \qquad x_{ij} = 0 \text{ unless the gate allows } (i,j), \qquad x_{ij} \in \{0, 1\}
\]

Unassigned items go to landfill (value 0).

## Solvers

| Function | Method | Use |
|---|---|---|
| `solve_mip` | Integer program, **SCIP** via OR-Tools (branch-and-bound on the LP relaxation) | Default; used for the paper |
| `solve_cpsat` | CP-SAT on an integer-scaled model (0.1 kg) | Cross-check |
| `solve_greedy` | Most time-critical first → highest-value valid destination → nearest facility with spare capacity | Baseline |

```mermaid
flowchart LR
    P["valid pairs<br/>(from the gate)"] --> MIP["solve_mip"] --> SOL["Solution<br/>assign · status · bound"]
    P --> GR["solve_greedy"] --> SOL2["Solution"]
    SOL --> EV["evaluate<br/>value · kg by destination · unsafe kg"]
    SOL2 --> EV
```

**Optimality gap.** SCIP reports a proven upper bound. `gap = (bound − value) / bound`. A gap of 0.1% means the answer is within 0.1% of perfect.

## Results (synthetic, one CPU core)

| Items | Facilities | Solver time | Proven optimal | Gap to bound | Greedy shortfall |
|---|---|---|---|---|---|
| 10–50 | 5 | ≤ 2 s | all | ≤ 0.01% | 1.5–2.8% |
| 100 | 7 | 12 s | 4/5 | ≤ 0.03% | 1.2% |
| 1,000 | 68 | 30 s (limit) | – | ≤ 0.10% (≤ 0.2% quoted in text) | 0.6% |

**Takeaway:** static assignment is *not* the hard part. The case for learning lies in the dynamic setting.

## Roadmap: neural combinatorial optimisation

```mermaid
flowchart LR
    A["Static batch<br/>exact SCIP ✅"] --> B["Pilot logs<br/>arrivals · travel times"] --> C["Learned routing<br/>continuous arrivals,<br/>multi-stop, uncertain travel"]
    C --> D["Benchmark vs SCIP<br/>and greedy rule"]
```

| Work | Idea | Relevance |
|---|---|---|
| Bello et al. 2016 | Pointer networks + reinforcement learning | Founding NCO approach |
| Kool et al., ICLR 2019 | Attention model, autoregressive construction | Construction decoder baseline |
| RRNCO, ICLR 2026 | Asymmetric real-road distance and duration matrices | Real travel is not symmetric |
| Neural Deconstruction Search, TMLR 2025 | Iteratively destroy and rebuild solutions | Deconstruction decoder |
