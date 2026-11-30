# API

A small FastAPI service in front of `feed.pipeline`. Interactive docs at `/docs` once it is running.

```bash
pip install -e ".[api]"
uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000
```

| Method | Path | Body | Returns |
|---|---|---|---|
| GET | `/health` | – | status and version |
| GET | `/v1/facilities` | – | the demo district's facilities |
| POST | `/v1/route` | food, storage, hours_since_prep, kg, x, y, mold_detected, spoilage_visible | valid destinations, reasons, every facility's gate decision, chosen facility |
| POST | `/v1/simulate` | n_items, seed, recall, false_alarm | exact vs. greedy batch routing summary |

```bash
curl -s localhost:8000/v1/route -H 'content-type: application/json' -d '{
  "food": "cooked_meal", "storage": "ambient", "hours_since_prep": 2.5,
  "kg": 10, "x": 4, "y": 4, "mold_detected": 0, "spoilage_visible": 0
}'
```

```mermaid
flowchart LR
    R["RouteIn<br/>(pydantic validation)"] --> RI["route_item"]
    RI --> G["check_pair for every facility<br/>concept gate + arrival-time gate"]
    G --> C["highest-value allowed facility<br/>with capacity"]
    C --> O["RouteResult JSON"]
```

**Privacy.** The API never receives photos. Input validation rejects unknown food types and out-of-range values (HTTP 422). CORS is open for the prototype; restrict `allow_origins` before any real deployment.
