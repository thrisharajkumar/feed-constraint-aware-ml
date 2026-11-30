"""Stage 2: facility assignment as a generalised assignment problem (GAP).

Variables ``x[i, j] = 1`` if item ``i`` goes to facility ``j``. Maximise::

    sum_ij  kg_i * (value[kind_j] - transport_penalty * road_km_ij) * x_ij

subject to: each item goes to at most one facility (unassigned means landfill), each facility
stays within capacity, and ``x_ij`` exists only for pairs the safety gate allows.

Three solvers share one interface:

* :func:`solve_mip` - exact integer program with SCIP through OR-Tools (used in the paper).
* :func:`solve_cpsat` - exact CP-SAT alternative (integer-scaled), from the first experiments.
* :func:`solve_greedy` - the capacity-and-distance rule used as a baseline.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from feed.config import DEFAULT_CONFIG, SimConfig
from feed.domain import Facility, Item, travel
from feed.gate import danger_hours_at_arrival

Pairs = dict[tuple[int, int], float]


@dataclass
class Solution:
    """An assignment ``{item_id: facility_id}`` plus solver diagnostics."""

    assign: dict[int, int]
    runtime_s: float
    status: str = "HEURISTIC"
    bound: float | None = None


@dataclass
class Evaluation:
    """Outcome of an assignment, scored against ground truth."""

    value: float
    kg_by_destination: dict[str, float] = field(default_factory=dict)
    unsafe_kg: float = 0.0
    """Donated kg that is truly spoiled or breaches the time limit at serving."""

    @property
    def total_kg(self) -> float:
        return sum(self.kg_by_destination.values())


def pair_value(
    item: Item, facility: Facility, road_km: float, cfg: SimConfig = DEFAULT_CONFIG
) -> float:
    return item.kg * (cfg.value_per_kg[facility.kind] - cfg.transport_penalty * road_km)


def _index(
    items: list[Item], facilities: list[Facility]
) -> tuple[dict[int, Item], dict[int, Facility]]:
    return {it.id: it for it in items}, {f.id: f for f in facilities}


def solve_mip(
    items: list[Item],
    facilities: list[Facility],
    pairs: Pairs,
    cfg: SimConfig = DEFAULT_CONFIG,
    time_limit_s: float = 60.0,
) -> Solution:
    """Solve the GAP exactly with SCIP (branch-and-bound on the LP relaxation)."""
    from ortools.linear_solver import pywraplp

    items_by_id, F = _index(items, facilities)
    s = pywraplp.Solver.CreateSolver("SCIP")
    s.SetTimeLimit(int(time_limit_s * 1000))
    x = {k: s.BoolVar("") for k in pairs}
    by_item: dict[int, list] = {}
    by_fac: dict[int, list] = {}
    for i, fid in pairs:
        by_item.setdefault(i, []).append(x[(i, fid)])
        by_fac.setdefault(fid, []).append((i, x[(i, fid)]))
    for it in items:
        s.Add(sum(by_item.get(it.id, [])) <= 1)  # unassigned = landfill
    for f in facilities:
        s.Add(sum(items_by_id[i].kg * v for i, v in by_fac.get(f.id, [])) <= f.cap_kg)
    s.Maximize(
        sum(
            pair_value(items_by_id[i], F[fid], d, cfg) * x[(i, fid)]
            for (i, fid), d in pairs.items()
        )
    )
    t0 = time.perf_counter()
    st = s.Solve()
    rt = time.perf_counter() - t0
    assign = {i: fid for (i, fid) in x if x[(i, fid)].solution_value() > 0.5}
    status = {pywraplp.Solver.OPTIMAL: "OPTIMAL", pywraplp.Solver.FEASIBLE: "FEASIBLE"}.get(
        st, "OTHER"
    )
    return Solution(assign, rt, status, s.Objective().BestBound())


def solve_cpsat(
    items: list[Item],
    facilities: list[Facility],
    pairs: Pairs,
    cfg: SimConfig = DEFAULT_CONFIG,
    time_limit_s: float = 60.0,
    workers: int = 1,
) -> Solution:
    """Solve the GAP with CP-SAT on an integer-scaled model (0.1 kg resolution)."""
    from ortools.sat.python import cp_model

    items_by_id, F = _index(items, facilities)
    S = 10
    m = cp_model.CpModel()
    x = {k: m.NewBoolVar(f"x{k}") for k in pairs}
    land = {it.id: m.NewBoolVar(f"l{it.id}") for it in items}
    for it in items:
        m.Add(sum(x[(it.id, f.id)] for f in facilities if (it.id, f.id) in x) + land[it.id] == 1)
    for f in facilities:
        m.Add(
            sum(int(items_by_id[i].kg * S) * x[(i, fid)] for (i, fid) in x if fid == f.id)
            <= int(f.cap_kg * S)
        )
    m.Maximize(
        sum(
            int(round(pair_value(items_by_id[i], F[fid], d, cfg) * S)) * x[(i, fid)]
            for (i, fid), d in pairs.items()
        )
    )
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit_s
    solver.parameters.num_workers = workers
    t0 = time.perf_counter()
    st = solver.Solve(m)
    rt = time.perf_counter() - t0
    assign = {i: fid for (i, fid) in x if solver.Value(x[(i, fid)])}
    return Solution(assign, rt, solver.StatusName(st), solver.BestObjectiveBound() / S)


def solve_greedy(
    items: list[Item],
    facilities: list[Facility],
    pairs: Pairs,
    cfg: SimConfig = DEFAULT_CONFIG,
) -> Solution:
    """Capacity-and-distance rule: most time-critical items first; take the highest-value valid
    destination, then the nearest facility of that kind with spare capacity."""
    _, F = _index(items, facilities)
    t0 = time.perf_counter()
    remaining = {f.id: f.cap_kg for f in facilities}
    order = sorted(items, key=lambda it: -it.hours_out_of_control())
    by_item: dict[int, list[tuple[int, float]]] = {}
    for (i, fid), d in pairs.items():
        by_item.setdefault(i, []).append((fid, d))
    assign: dict[int, int] = {}
    for it in order:
        cands = [
            (cfg.value_per_kg[F[fid].kind], -d, fid)
            for fid, d in by_item.get(it.id, [])
            if remaining[fid] >= it.kg
        ]
        if cands:
            _, _, best = max(cands)
            assign[it.id] = best
            remaining[best] -= it.kg
    return Solution(assign, time.perf_counter() - t0)


def evaluate(
    items: list[Item],
    facilities: list[Facility],
    pairs: Pairs,
    assign: dict[int, int],
    cfg: SimConfig = DEFAULT_CONFIG,
) -> Evaluation:
    """Score an assignment. Safety is judged with *ground-truth* spoilage."""
    _, F = _index(items, facilities)
    by = {k: 0.0 for k in cfg.value_per_kg}
    val = unsafe = 0.0
    for it in items:
        if it.id in assign:
            f = F[assign[it.id]]
            by[f.kind] += it.kg
            val += pair_value(it, f, pairs[(it.id, f.id)], cfg)
            t, _ = travel(it, f, cfg)
            if f.kind == "donation" and (
                it.spoiled_true or danger_hours_at_arrival(it, t, cfg) > cfg.danger_limit_h
            ):
                unsafe += it.kg
        else:
            by["landfill"] += it.kg
    return Evaluation(val, by, unsafe)
