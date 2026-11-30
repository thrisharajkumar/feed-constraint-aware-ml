# ML system overview

FEED splits one hard decision into two easier ones: **which kinds of destination are valid?** (Stage 1, a classifier) and **which exact facility should take it?** (Stage 2, an optimiser). A safety gate sits between them and needs information from both.

| Question | Component | Type of problem | Runs on |
|---|---|---|---|
| Is the food visibly unsafe? | Concept head | Multi-label concept prediction | Phone |
| Which destinations are valid? | Gated multi-label head | Constrained multi-label classification | Phone |
| Is it safe *at arrival* at facility *j*? | Arrival-time gate | Rule (time-temperature) | Server |
| Which facility takes each item? | Stage 2 | Generalised assignment (integer program) | Server |

## Read in this order

1. [Architecture](architecture.md): the whole system on one diagram, and the data flow per request.
2. [Stage 1](stage1.md): EfficientNet encoder, cross-attention fusion, concept bottleneck, cost-sensitive loss, conformal prediction.
3. [Safety gate](safety-gate.md): the 2-hour/4-hour rule at projected arrival, with a worked example.
4. [Stage 2](stage2.md): the assignment problem, exact solving with SCIP, the greedy baseline, and the learned-routing roadmap.
5. [Metrics](metrics.md): why Hamming loss and macro-F1 are not enough here.

## Design principles

- **Safety is a rule, not a weight.** Unsafe concepts and time breaches *block* donation outright; no learned score can outvote them.
- **Interpretable by construction.** Every decision passes through named concepts a volunteer can read and correct.
- **Exact first, learned later.** At pilot scale Stage 2 is solved exactly; learning is the target only where exact solving becomes too slow (dynamic, city scale).
- **Honest uncertainty.** Conformal prediction gives coverage guarantees rather than overconfident softmax scores.
