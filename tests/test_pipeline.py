from feed.cli import main
from feed.pipeline import RouteRequest, demo_network, route_item


def test_fresh_food_is_donated():
    res = route_item(RouteRequest("cooked_meal", "chilled", 1.0, 10.0, 2.5, 3.5))
    assert res.destinations["donation"]
    assert res.chosen is not None and res.chosen.kind == "donation"


def test_mould_sends_food_to_compost_or_biogas():
    res = route_item(RouteRequest("bakery", "ambient", 1.0, 5.0, 5, 5, {"mold_detected": 1.0}))
    assert not res.destinations["donation"] and not res.destinations["feed"]
    assert res.chosen.kind in {"compost", "biogas"}
    assert "mold_detected" in res.flagged_concepts
    assert any("spoilage" in r for r in res.blocked_reasons["donation"])


def test_too_old_ambient_food_is_blocked_by_time():
    res = route_item(RouteRequest("cooked_meal", "ambient", 3.4, 10.0, 5, 5))
    assert not res.destinations["donation"]
    assert any("exceeds" in r for r in res.blocked_reasons["donation"])


def test_full_capacity_falls_back():
    net = demo_network()
    full = {f.id: (0.0 if f.kind == "donation" else f.cap_kg) for f in net}
    res = route_item(
        RouteRequest("cooked_meal", "chilled", 1.0, 10.0, 2, 3), net, remaining_kg=full
    )
    assert res.chosen.kind != "donation"


def test_cli_route_runs(capsys):
    main(["route", "--hours", "1", "--storage", "chilled"])
    assert '"destinations"' in capsys.readouterr().out
