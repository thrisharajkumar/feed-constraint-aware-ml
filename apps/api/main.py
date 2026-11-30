"""FEED prototype API (FastAPI).

Run:  uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000
Docs: http://localhost:8000/docs

Privacy: photos are never sent to this API. The phone keeps the image; only the metadata and
the concept answers (mould yes/no, spoilage yes/no) are sent.
"""

from __future__ import annotations

from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from feed import __version__, make_instance, predict_concepts
from feed.pipeline import RouteRequest, demo_network, route_batch, route_item

app = FastAPI(
    title="FEED API",
    version=__version__,
    description="Safety-gated destination routing for surplus food (prototype).",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class RouteIn(BaseModel):
    food: Literal["cooked_meal", "bakery", "produce", "meat_dairy"]
    storage: Literal["hot_held", "chilled", "ambient"]
    hours_since_prep: float = Field(ge=0, le=72)
    kg: float = Field(gt=0, le=1000)
    x: float = Field(5.0, ge=0, le=10, description="km east inside the demo district")
    y: float = Field(5.0, ge=0, le=10, description="km north inside the demo district")
    mold_detected: float = Field(0.0, ge=0, le=1)
    spoilage_visible: float = Field(0.0, ge=0, le=1)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "food": "cooked_meal",
                    "storage": "ambient",
                    "hours_since_prep": 2.5,
                    "kg": 10,
                    "x": 4,
                    "y": 4,
                    "mold_detected": 0,
                    "spoilage_visible": 0,
                }
            ]
        }
    }


class SimulateIn(BaseModel):
    n_items: int = Field(40, ge=1, le=500)
    seed: int = 0
    recall: float = Field(0.95, ge=0, le=1)
    false_alarm: float = Field(0.05, ge=0, le=1)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": __version__}


@app.get("/v1/facilities")
def facilities() -> list[dict]:
    return [f.__dict__ for f in demo_network()]


@app.post("/v1/route")
def route(body: RouteIn) -> dict:
    req = RouteRequest(
        body.food,
        body.storage,
        body.hours_since_prep,
        body.kg,
        body.x,
        body.y,
        {"mold_detected": body.mold_detected, "spoilage_visible": body.spoilage_visible},
    )
    return route_item(req).to_dict()


@app.post("/v1/simulate")
def simulate(body: SimulateIn) -> dict:
    items, fac = make_instance(body.n_items, body.seed)
    predict_concepts(items, body.recall, body.false_alarm, body.seed)
    out = route_batch(items, fac)
    if out["status"] == "OTHER":
        raise HTTPException(500, "solver failed")
    out["assign"] = {str(k): v for k, v in out["assign"].items()}
    return out
