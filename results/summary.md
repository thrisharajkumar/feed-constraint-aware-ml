# FEED feasibility study: reproduced results

Mode: full (paper settings); run time 184 s.

## Stage 2 scaling (Table 1)

| Items | Facilities | Solver time (mean) | Proven optimal | Gap to proven bound (max) | Rule shortfall (mean) |
|---|---|---|---|---|---|
| 10 | 5 | 0.0 s | 5/5 | 0.00% | 1.6% |
| 25 | 5 | 0.3 s | 5/5 | 0.01% | 2.8% |
| 50 | 5 | 1.1 s | 5/5 | 0.01% | 1.5% |
| 100 | 7 | 12.5 s | 4/5 | 0.03% | 1.2% |
| 1000 | 68 | 30.1 s | 0/3 | 0.37% | 0.4% |

## Arrival-time gate ablation (perfect detector, 50 items)

| Gate | Unsafe share of donated kg (mean) | Worst instance |
|---|---|---|
| Pickup-time visual check | 2.7% | 10.2% |
| Full arrival-time gate | 0.0% | 0.0% |

## Detector sensitivity (ample shelter capacity, 50 items)

| Recall / false alarm | Unsafe donated mass | Donations forgone (% of surplus) | Value loss |
|---|---|---|---|
| 1.00 / 0.00 | 0.00% | 0.0% | 0.00% |
| 0.99 / 0.10 | 0.37% | 9.8% | 5.43% |
| 0.95 / 0.05 | 1.16% | 5.0% | 2.73% |
| 0.90 / 0.02 | 2.21% | 0.1% | 0.02% |
