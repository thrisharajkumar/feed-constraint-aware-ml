import pytest

from feed import (
    Facility,
    Item,
    evaluate,
    make_instance,
    predict_concepts,
    solve_cpsat,
    solve_greedy,
    solve_mip,
    valid_pairs,
)


def _instance(n=30, seed=1):
    items, fac = make_instance(n, seed)
    predict_concepts(items, 0.95, 0.05, seed)
    return items, fac, valid_pairs(items, fac)


def test_capacity_is_respected():
    items, fac, pairs = _instance()
    sol = solve_mip(items, fac, pairs, time_limit_s=10)
    kg = {it.id: it.kg for it in items}
    for f in fac:
        assert sum(kg[i] for i, fid in sol.assign.items() if fid == f.id) <= f.cap_kg + 1e-6


def test_only_valid_pairs_are_used():
    items, fac, pairs = _instance()
    for solver in (solve_mip, solve_greedy):
        sol = solver(items, fac, pairs)
        assert all((i, fid) in pairs for i, fid in sol.assign.items())


def test_exact_beats_or_matches_greedy_and_cpsat_agrees():
    items, fac, pairs = _instance(25, 3)
    ex = evaluate(items, fac, pairs, solve_mip(items, fac, pairs, time_limit_s=10).assign)
    gr = evaluate(items, fac, pairs, solve_greedy(items, fac, pairs).assign)
    cp = evaluate(items, fac, pairs, solve_cpsat(items, fac, pairs, time_limit_s=10).assign)
    assert ex.value >= gr.value - 1e-6
    assert cp.value == pytest.approx(ex.value, rel=1e-2)


def test_small_instance_is_proven_optimal():
    items, fac, pairs = _instance(10, 0)
    assert solve_mip(items, fac, pairs, time_limit_s=10).status == "OPTIMAL"


def test_competition_for_capacity():
    """Two items, one small shelter: the solver donates the bigger one and composts the other."""
    items = [
        Item(0, 0, 0, "r", 8, "cooked_meal", "chilled", 1),
        Item(1, 0, 0, "r", 4, "cooked_meal", "chilled", 1),
    ]
    fac = [Facility(0, "donation", 1, 0, 8), Facility(1, "compost", 1, 0, 100)]
    pairs = valid_pairs(items, fac)
    sol = solve_mip(items, fac, pairs)
    assert sol.assign == {0: 0, 1: 1}


def test_evaluate_counts_landfill():
    items, fac, pairs = _instance(10, 0)
    e = evaluate(items, fac, pairs, {})
    assert e.kg_by_destination["landfill"] == pytest.approx(sum(i.kg for i in items))
    assert e.value == 0
