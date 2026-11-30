# Original feasibility scripts (provenance)

These are the scripts that produced the feasibility numbers in the NeurIPS 2026 TCCML workshop paper. They are kept exactly as they were (Oct 2026), so anyone can check the published numbers against the code that made them.

| Script | Produces |
|---|---|
| `feed_sim.py` | Shared simulation: district generator, simulated detector, arrival-time gate, SCIP / CP-SAT / greedy solvers, evaluation |
| `mip.py` | Table 1 (Stage 2 scaling) |
| `run2.py C ...` | Gate ablation (2.7% mean, up to 10%) |
| `sens.py` | Detector sensitivity (0.37 / 1.16 / 2.21% unsafe) |

```bash
cd experiments/original
for n in 10 25 50 100; do python mip.py $n 0,1,2,3,4 20; done
python mip.py 1000 0,1,2 30
python run2.py C 50 0,1,2,3,4,5,6,7,8,9 10
python sens.py
```

**Use `src/feed/` for anything new.** It is the tested, documented refactor of this code. `tests/test_provenance.py` checks that both generate identical instances and identical gate decisions, and `feed reproduce` re-creates every table.
