<div align="center">

# 🌱 FEED

**Food-waste Evaluation via Explainable Destination-routing**

Constraint-aware machine learning that sends surplus food to the safest, most useful destination (people, animals, compost or biogas) instead of landfill, where it rots into methane.

[![CI](https://github.com/thrisharajkumar/feed-constraint-aware-ml/actions/workflows/ci.yml/badge.svg)](https://github.com/thrisharajkumar/feed-constraint-aware-ml/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/badge/docs-mkdocs-2e7d32)](https://thrisharajkumar.github.io/feed-constraint-aware-ml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![NeurIPS 2026](https://img.shields.io/badge/NeurIPS%202026-TCCML%20workshop-6a1b9a)

[Documentation](https://thrisharajkumar.github.io/feed-constraint-aware-ml) · [Paper results](results/summary.md) · [Apps](#apps)

</div>

> *FEED: Constraint-Aware Machine Learning for Climate-Impact-Aware Surplus Food Diversion and Methane Mitigation*. Thrisha Rajkumar. **Tackling Climate Change with Machine Learning workshop, NeurIPS 2026.**

---

## Why

Food loss and waste cause **8–10% of global greenhouse-gas emissions** while **783 million people face hunger**. Satellites have identified landfills such as Delhi's Ghazipur among the world's largest methane super-emitters. Surplus-food apps match donors to a single destination and default to landfill when that match fails; computer vision on food condition stops at estimating it, without choosing an action. FEED closes that gap.

## How it works

```mermaid
flowchart LR
    A["📷 Photo + metadata"] --> B["Stage 1<br/>EfficientNet · cross-attention<br/>concept bottleneck"]
    B --> G{"Safety gate<br/>at projected arrival"}
    G --> C["Valid destinations<br/>donation · feed · compost · biogas"]
    C --> D["Stage 2<br/>facility assignment<br/>(SCIP, exact)"]
    D --> E["NGO · farm · compost · bio-CNG"]
    D -. "transit time per facility" .-> G
```

1. **Multi-label destinations.** An item can be valid for several destinations at once, so there is always a fallback before landfill.
2. **Safety at arrival, not pickup.** Time out of temperature control is counted up to serving at *that specific* shelter (2-hour/4-hour rule). A pickup-only check would let 2.7% of donated food (up to 10%) breach the limit.
3. **Interpretable and correctable.** Decisions pass through named concepts (`mold_detected`, `spoilage_visible`) that a volunteer can override; unsafe concepts *hard-block* donation.
4. **Exact routing today.** Stage 2 is a generalised assignment problem, solved optimally at pilot scale in seconds.

## Quick start

```bash
git clone https://github.com/thrisharajkumar/feed-constraint-aware-ml.git
cd feed-constraint-aware-ml
pip install -e ".[all]"

feed route --food cooked_meal --storage ambient --hours 2.5 --kg 10   # route one item
feed reproduce --quick                                                 # re-run the paper's study
pytest -m "not slow"                                                   # tests
```

```python
from feed import make_instance, predict_concepts, valid_pairs, solve_mip, evaluate

items, facilities = make_instance(n=50, seed=0)
predict_concepts(items, recall=0.95, false_alarm_rate=0.05, seed=0)
pairs = valid_pairs(items, facilities)            # arrival-time safety gate, per (item, facility)
sol = solve_mip(items, facilities, pairs)         # exact Stage 2
print(sol.status, evaluate(items, facilities, pairs, sol.assign).kg_by_destination)
```

## Results (synthetic feasibility study)

Reproduced with `feed reproduce`; identical to the paper wherever the solver finishes within its time limit. Details: [`results/summary.md`](results/summary.md).

| Finding | Number |
|---|---|
| Stage 2 proven optimal at pilot scale | ≤ 50 items in ≤ 1.1 s; 100 items in ~12 s (4/5 proven) |
| Simple capacity-and-distance rule vs exact | 1.2–2.8% behind |
| Pickup-time check sends food past the 4 h limit | 2.7% of donated kg on average, up to 10.2% |
| Detector recall 0.95 → 0.99 (ample capacity) | unsafe 1.16% → 0.37%, forgone donations 5.0% → 9.8% |

## Apps

| Streamlit demo | Phone app (Expo) |
|---|---|
| <img src="docs/assets/streamlit_route.png" width="480"> | <img src="docs/assets/mobile_result.png" width="220"> |

```bash
streamlit run apps/streamlit/app.py                      # browser demo
uvicorn apps.api.main:app --reload --host 0.0.0.0        # API for the phone app
cd apps/mobile && npm install && npx expo start          # phone app via Expo Go
```

Photos never leave the phone; the API receives only metadata and concept answers. **Prototype: synthetic district, untrained image model. Not for real food-safety decisions.**

## Repository

```text
src/feed/              package: gate, simulation, Stage 2 solvers, experiments, metrics, conformal, pipeline, CLI
src/feed/models/       Stage 1 network (PyTorch): EfficientNet + cross-attention + concept bottleneck + hard gate
apps/                  streamlit/ · api/ (FastAPI) · mobile/ (Expo, TypeScript)
experiments/original/  frozen scripts that produced the paper's numbers
results/               reproduced results
tests/                 unit, provenance, paper-regression, API and model tests
docs/                  MkDocs site with Mermaid flowcharts
```

## Status

| Component | Status |
|---|---|
| Arrival-time safety gate | ✅ implemented, tested |
| Stage 2 exact solver + baseline | ✅ implemented, tested |
| Feasibility study | ✅ reproduces the paper |
| Stage 1 model | 🧪 architecture implemented; training awaits pilot images |
| Conformal prediction, safety-aware metrics | ✅ implemented, tested |
| Learned routing (NCO) | 🔭 research target for the dynamic, city-scale setting |
| Pilot | 🔭 single district, anchor partners |

## Citation

```bibtex
@inproceedings{rajkumar2026feed,
  title     = {{FEED}: Constraint-Aware Machine Learning for Climate-Impact-Aware Surplus Food Diversion and Methane Mitigation},
  author    = {Rajkumar, Thrisha},
  booktitle = {Tackling Climate Change with Machine Learning workshop at NeurIPS},
  year      = {2026}
}
```

## Licence

MIT, see [LICENSE](LICENSE). Contributions welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).
