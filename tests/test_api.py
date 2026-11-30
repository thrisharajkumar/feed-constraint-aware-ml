import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from apps.api.main import app  # noqa: E402

client = TestClient(app)


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_facilities():
    assert len(client.get("/v1/facilities").json()) == 6


def test_route_ok_and_blocked():
    ok = client.post(
        "/v1/route",
        json={
            "food": "cooked_meal",
            "storage": "chilled",
            "hours_since_prep": 1,
            "kg": 8,
            "x": 2,
            "y": 3,
        },
    ).json()
    assert ok["destinations"]["donation"] and ok["chosen"]["kind"] == "donation"
    mould = client.post(
        "/v1/route",
        json={
            "food": "bakery",
            "storage": "ambient",
            "hours_since_prep": 1,
            "kg": 3,
            "mold_detected": 1,
        },
    ).json()
    assert not mould["destinations"]["donation"]


def test_validation_rejects_bad_input():
    assert (
        client.post(
            "/v1/route",
            json={"food": "pizza", "storage": "chilled", "hours_since_prep": 1, "kg": 1},
        ).status_code
        == 422
    )


def test_simulate():
    out = client.post("/v1/simulate", json={"n_items": 20, "seed": 1}).json()
    assert out["status"] == "OPTIMAL" and out["value"] >= out["greedy_value"] - 1e-6
