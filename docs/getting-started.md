# Getting started

FEED installs as a normal Python package. The core (gate, solvers, simulation) needs only NumPy and OR-Tools; the neural model, apps and docs are optional extras.

## Install

```bash
git clone https://github.com/thrisharajkumar/feed-constraint-aware-ml.git
cd feed-constraint-aware-ml
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"            # core + tests
pip install -e ".[all]"            # everything: ml, api, app, docs, dev
```

| Extra | Adds | Needed for |
|---|---|---|
| `ml` | PyTorch, torchvision | `feed.models` (Stage 1 network) |
| `api` | FastAPI, Uvicorn | `apps/api` |
| `app` | Streamlit, Plotly, pandas | `apps/streamlit` |
| `docs` | MkDocs Material, mkdocstrings | this site |
| `dev` | pytest, ruff, pre-commit | development |

## Five-minute tour

=== "Route one item"

    ```bash
    feed route --food cooked_meal --storage ambient --hours 2.5 --kg 10
    ```

=== "Reproduce the paper"

    ```bash
    feed reproduce --quick     # about a minute
    feed reproduce             # full paper settings, about 10 minutes
    ```

=== "Python"

    ```python
    from feed import make_instance, predict_concepts, valid_pairs, solve_mip, evaluate

    items, facilities = make_instance(n=50, seed=0)          # synthetic district
    predict_concepts(items, recall=0.95, false_alarm_rate=0.05, seed=0)
    pairs = valid_pairs(items, facilities)                   # safety gate, per pair
    solution = solve_mip(items, facilities, pairs)           # Stage 2, exact
    print(solution.status, evaluate(items, facilities, pairs, solution.assign))
    ```

=== "Apps"

    ```bash
    streamlit run apps/streamlit/app.py                      # demo in the browser
    uvicorn apps.api.main:app --reload --host 0.0.0.0        # API for the phone app
    cd apps/mobile && npm install && npx expo start          # phone app (Expo Go)
    ```

## Common tasks

```bash
make test        # fast tests
make test-all    # includes the paper-regression tests (slower)
make lint        # ruff
make docs        # serve this site at http://127.0.0.1:8000
```
