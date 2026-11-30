# Feasibility study

A synthetic pilot district that follows the architecture end to end, with a simulated concept detector in place of images. **These results establish feasibility, not field impact.**

Reproduce everything below with `feed reproduce` (about 3 minutes on a laptop). Raw rows: `results/results.jsonl`.

## Setup

| Element | Assumption | `SimConfig` field |
|---|---|---|
| District | 10 km × 10 km | `city_km` |
| Sources | Restaurants 50%, hotels 20%, households 30% | `sources` |
| Quantities | Log-normal (σ = 0.5), means 10, 20 and 1.5 kg | `sources` |
| Food types | Cooked meals 50%, produce 25%, bakery 15%, meat/dairy 10% | `food_types` |
| Storage | Cooked meals: hot-held 30%, chilled 40%, ambient 30%; others: chilled or ambient 50/50 | – |
| Time since prep | Up to 3.5 h (ambient) or 24 h (otherwise) | – |
| Visible spoilage | Type base rate + 0.05/h ambient or 0.005/h controlled | `food_types` |
| Travel | 20 km/h, detour 1.3, 0.25 h pickup, 0.5 h serving buffer | `speed_kmh`, `detour`, `pickup_h`, `serve_buffer_h` |
| Donation | ≤ 4 h out of control at serving; transport counted as uncontrolled | `danger_limit_h` |
| Feed | Unspoiled, plant-based items only | `feed_allowed` |
| Compost / biogas | Accept all organics | – |
| Value per kg | Donation 4, feed 3, compost 2, biogas 2, landfill 0; minus 0.02 per kg-km | `value_per_kg`, `transport_penalty` |
| Shelter capacity | 35% of surplus mass (binds); 100% for "ample" | `donation_capacity_share` |
| Facilities | Shelters max(2, n/25), farms max(1, n/100), compost max(1, n/80), biogas max(1, n/150) | – |

```mermaid
flowchart TB
    subgraph One instance
        A["n items, seed"] --> B["make_instance"]
        B --> C["predict_concepts<br/>recall, false alarms"]
        C --> D["valid_pairs<br/>(arrival or pickup gate)"]
        D --> E["solve_mip (SCIP)"]
        D --> F["solve_greedy"]
        E --> G["evaluate vs ground truth"]
        F --> G
    end
    G --> H["Table 1 · gate ablation · sensitivity"]
```

## Result 1: Stage 2 is solvable today

Detector at recall 0.95 / false alarms 0.05; one CPU core; 5 seeds (3 at 1,000 items).

| Items | Facilities | Solver time (mean) | Proven optimal | Gap to proven bound (max) | Rule shortfall (mean) |
|---|---|---|---|---|---|
| 10 | 5 | 0.0 s | 5/5 | 0.00% | 1.6% |
| 25 | 5 | 0.3 s | 5/5 | 0.01% | 2.8% |
| 50 | 5 | 1.1 s | 5/5 | 0.01% | 1.5% |
| 100 | 7 | 12.5 s | 4/5 | 0.03% | 1.2% |
| 1,000 | 68 | 30 s (limit) | 0/3 | 0.37% | 0.4% |

!!! note "The 1,000-item row depends on hardware"
    At 1,000 items the solver stops at its 30-second limit, so how close it gets depends on CPU speed and OR-Tools version. The paper's run reported ≤ 0.10% (Table 1). This re-run on a different machine reached 0.22–0.37% in 30 s, and **0.095% with a 120 s limit** (seed 0). Every row that finishes within its time limit reproduces exactly.

**Takeaway:** the exact solver proves optimal assignments at pilot scale in seconds, and the simple rule is only 1–3% behind, so static assignment is not the hard part. The case for learned routing is the dynamic setting.

## Result 2: the arrival-time gate matters

Perfect detector; 50 items; 10 seeds; shelter capacity binds.

| Gate | Unsafe share of donated kg (mean) | Worst instance |
|---|---|---|
| Pickup-time visual check | **2.7%** | **10.2%** |
| Full arrival-time gate | 0.0% | 0.0% |

The full gate's zero holds by construction, because the simulation scores safety with the same rule the gate enforces. The meaningful number is what a pickup-time check misses.

## Result 3: safety trades against value

Ample shelter capacity (100% of surplus); 50 items; 10 seeds; compared with a perfect detector.

| Recall / false alarm | Unsafe donated mass | Donations forgone (% of surplus) | Value loss |
|---|---|---|---|
| 1.00 / 0.00 | 0.00% | 0.0% | 0.00% |
| 0.99 / 0.10 | 0.37% | 9.8% | 5.43% |
| 0.95 / 0.05 | 1.16% | 5.0% | 2.73% |
| 0.90 / 0.02 | 2.21% | 0.1% | 0.02% |

Raising recall from 0.95 to 0.99 cuts unsafe donated mass from 1.16% to 0.37%, but doubles forgone donations. When shelter capacity binds instead, false alarms cost ≤ 0.1% of value, because other safe items fill the space. The best operating point depends on which resource is scarce, which motivates **precision at fixed recall** and a **human check at handover**.

## Caveats

- Synthetic data: speeds, capacities, spoilage rates and values are illustrative.
- The concept detector is simulated with independent errors; a real model's errors will be correlated with food type and lighting.
- Static batches only: no continuous arrivals, multi-stop routes or uncertain travel times.
