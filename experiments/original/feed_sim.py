"""
FEED synthetic feasibility study -- mirrors Figure 1 of the paper, box by box.

  [Food image + Metadata] -> [Concept prediction] -> [Safety gate @ projected arrival]
      -> [Multi-label valid destination set] -> [Stage 2: facility assignment]
      -> {Donation->NGO, Feed->livestock, Compost->fertiliser, Biogas->bio-CNG}

Everything here is SYNTHETIC. No images are used: Stage 1 is simulated by a
concept detector with a controllable miss rate, so that we can study the gate
and Stage 2 before any real data exists.

PROVENANCE: this is the original script that produced the numbers in the NeurIPS 2026
TCCML workshop paper (Oct 2026), kept unchanged for reproducibility. The maintained,
tested version lives in src/feed/ and reproduces the same numbers.
"""
import math, time, random
from dataclasses import dataclass
from ortools.sat.python import cp_model

# ---------------- assumptions (all stated in the paper/appendix) ----------------
CITY_KM = 10.0            # pilot district: 10 km x 10 km
SPEED_KMH = 20.0          # urban collection-vehicle speed
DETOUR = 1.3              # road-network detour factor over straight-line distance
PICKUP_H = 0.25           # time to dispatch + collect after the request
SERVE_BUFFER_H = 0.5      # NGO must serve within this time of arrival
DANGER_LIMIT_H = 4.0      # 2-hour/4-hour rule: <=4 h total in danger zone, used immediately
# Value per kg, ordered by the EPA Wasted Food Scale (compost and AD co-equal tier)
VALUE = {"donation": 4, "feed": 3, "biogas": 2, "compost": 2, "landfill": 0}
TRANSPORT_PENALTY = 0.02  # value units per kg-km (transport emissions tie-breaker)

FOOD_TYPES = {  # p(type), base prob. of visible spoilage, plant-based?
    "cooked_meal": (0.50, 0.03, False),
    "bakery":      (0.15, 0.05, True),
    "produce":     (0.25, 0.08, True),
    "meat_dairy":  (0.10, 0.04, False),
}
DON_SHARE = 0.35          # NGO capacity as share of total surplus kg
SOURCES = {"restaurant": (0.5, 10.0), "hotel": (0.2, 20.0), "household": (0.3, 1.5)}  # p, mean kg


@dataclass
class Item:
    id: int; x: float; y: float; source: str; kg: float; food: str
    storage: str; elapsed_h: float; spoiled_true: bool; spoiled_pred: bool = False


@dataclass
class Facility:
    id: int; kind: str; x: float; y: float; cap_kg: float


def travel_h(a, b):
    d = DETOUR * math.hypot(a.x - b.x, a.y - b.y)
    return d / SPEED_KMH, d


def make_instance(n, seed):
    rng = random.Random(seed)
    items = []
    for i in range(n):
        src = rng.choices(list(SOURCES), [v[0] for v in SOURCES.values()])[0]
        kg = round(rng.lognormvariate(math.log(SOURCES[src][1]), 0.5), 1)
        food = rng.choices(list(FOOD_TYPES), [v[0] for v in FOOD_TYPES.values()])[0]
        if food == "cooked_meal":
            storage = rng.choices(["hot_held", "chilled", "ambient"], [0.3, 0.4, 0.3])[0]
        else:
            storage = rng.choices(["chilled", "ambient"], [0.5, 0.5])[0]
        elapsed = rng.uniform(0, 3.5) if storage == "ambient" else rng.uniform(0, 24)
        p_spoil = FOOD_TYPES[food][1] + (0.05 * elapsed if storage == "ambient" else 0.005 * elapsed)
        items.append(Item(i, rng.uniform(0, CITY_KM), rng.uniform(0, CITY_KM), src, kg, food,
                          storage, elapsed, rng.random() < p_spoil))
    tot = sum(it.kg for it in items)
    fac, fid = [], 0
    # facility counts scale with the network; capacities sized so donation capacity binds
    for kind, count, share in [("donation", max(2, n // 25), DON_SHARE), ("feed", max(1, n // 100), 0.15),
                               ("compost", max(1, n // 80), 0.40), ("biogas", max(1, n // 150), 0.60)]:
        for _ in range(count):
            fac.append(Facility(fid, kind, rng.uniform(0, CITY_KM), rng.uniform(0, CITY_KM),
                                round(share * tot / count, 1)))
            fid += 1
    return items, fac


# ---------------- Stage 1b: concept prediction (simulated detector) ----------------
def predict_concepts(items, recall, fpr, seed):
    rng = random.Random(seed + 999)
    for it in items:
        it.spoiled_pred = (rng.random() < recall) if it.spoiled_true else (rng.random() < fpr)


# ---------------- Safety gate @ projected arrival + multi-label output ----------------
def danger_hours_at_arrival(it, transit_h):
    # Time-temperature check: hours in the danger zone when the food reaches the NGO.
    # Conservative: transport is treated as uncontrolled (ambient) for every storage mode.
    base = it.elapsed_h if it.storage == "ambient" else 0.0
    return base + PICKUP_H + transit_h + SERVE_BUFFER_H


def valid_pairs(items, fac, use_pred=True):
    """Multi-label valid destination set, resolved per (item, facility) because the
    arrival-time gate depends on WHICH facility Stage 2 picks (the Stage1-Stage2 coupling)."""
    pairs = {}
    for it in items:
        visibly_spoiled = it.spoiled_pred if use_pred else it.spoiled_true
        for f in fac:
            t, d = travel_h(it, f)
            if f.kind == "donation":
                ok = (not visibly_spoiled) and danger_hours_at_arrival(it, t) <= DANGER_LIMIT_H
            elif f.kind == "feed":   # plant-based, unspoiled only; jurisdiction-dependent rule
                ok = FOOD_TYPES[it.food][2] and not visibly_spoiled
            else:                    # compost and anaerobic digestion accept all organics
                ok = True
            if ok:
                pairs[(it.id, f.id)] = d
    return pairs


def pair_value(it, f, d):
    return it.kg * (VALUE[f.kind] - TRANSPORT_PENALTY * d)


# ---------------- Stage 2 (a): exact solver (CP-SAT, generalized assignment) ----------------
def solve_exact(items, fac, pairs, time_limit=60.0):
    m = cp_model.CpModel()
    S = 10  # integer scaling (0.1 kg resolution)
    x = {k: m.NewBoolVar(f"x{k}") for k in pairs}
    land = {it.id: m.NewBoolVar(f"l{it.id}") for it in items}
    for it in items:  # every item goes to exactly one endpoint (landfill = fallback)
        m.Add(sum(x[(it.id, f.id)] for f in fac if (it.id, f.id) in x) + land[it.id] == 1)
    for f in fac:     # facility capacity
        m.Add(sum(int(items[i].kg * S) * x[(i, fid)] for (i, fid) in x if fid == f.id) <= int(f.cap_kg * S))
    m.Maximize(sum(int(round(pair_value(items[i], fac[fid], d) * S)) * x[(i, fid)]
                   for (i, fid), d in pairs.items()))
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = time_limit
    s.parameters.num_workers = 1
    t0 = time.perf_counter(); st = s.Solve(m); rt = time.perf_counter() - t0
    assign = {i: fid for (i, fid) in x if s.Value(x[(i, fid)])}
    bound = s.BestObjectiveBound() / S
    return assign, rt, s.StatusName(st), bound


# ---------------- Stage 2 (b): the paper's placeholder baseline ----------------
def solve_greedy(items, fac, pairs):
    """Capacity-and-distance-weighted rule: most urgent items first; best destination tier,
    then nearest facility with spare capacity."""
    t0 = time.perf_counter()
    rem = {f.id: f.cap_kg for f in fac}
    order = sorted(items, key=lambda it: -(it.elapsed_h if it.storage == "ambient" else 0))
    by_item = {}
    for (i, fid), d in pairs.items():
        by_item.setdefault(i, []).append((fid, d))
    assign = {}
    for it in order:
        cands = [(VALUE[fac[fid].kind], -d, fid) for fid, d in by_item.get(it.id, [])
                 if rem[fid] >= it.kg]
        if cands:
            _, _, best = max(cands)
            assign[it.id] = best; rem[best] -= it.kg
    return assign, time.perf_counter() - t0


def evaluate(items, fac, pairs, assign):
    by = {k: 0.0 for k in VALUE}
    val, unsafe = 0.0, 0.0
    for it in items:
        if it.id in assign:
            f = fac[assign[it.id]]; by[f.kind] += it.kg
            val += pair_value(it, f, pairs[(it.id, f.id)])
            t, _ = travel_h(it, f)
            if f.kind == "donation" and (it.spoiled_true or danger_hours_at_arrival(it, t) > DANGER_LIMIT_H):
                unsafe += it.kg
        else:
            by["landfill"] += it.kg
    return val, by, unsafe


# ---------------- Stage 2 (a'): exact MIP solver (SCIP) ----------------
def solve_mip(items, fac, pairs, time_limit=60.0):
    from ortools.linear_solver import pywraplp
    s = pywraplp.Solver.CreateSolver("SCIP"); s.SetTimeLimit(int(time_limit * 1000))
    x = {k: s.BoolVar("") for k in pairs}
    by_item, by_fac = {}, {}
    for (i, fid) in pairs:
        by_item.setdefault(i, []).append(x[(i, fid)]); by_fac.setdefault(fid, []).append((i, x[(i, fid)]))
    for it in items:
        s.Add(sum(by_item.get(it.id, [])) <= 1)          # unassigned = landfill
    for f in fac:
        s.Add(sum(items[i].kg * v for i, v in by_fac.get(f.id, [])) <= f.cap_kg)
    s.Maximize(sum(pair_value(items[i], fac[fid], d) * x[(i, fid)] for (i, fid), d in pairs.items()))
    t0 = time.perf_counter(); st = s.Solve(); rt = time.perf_counter() - t0
    assign = {i: fid for (i, fid) in x if x[(i, fid)].solution_value() > 0.5}
    status = {pywraplp.Solver.OPTIMAL: "OPTIMAL", pywraplp.Solver.FEASIBLE: "FEASIBLE"}.get(st, "OTHER")
    return assign, rt, status, s.Objective().BestBound()
