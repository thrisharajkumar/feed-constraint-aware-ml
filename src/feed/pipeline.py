"""End-to-end routing for one request: the layer the apps call.

Prototype note: no trained image model exists yet, so concepts (``mold_detected``,
``spoilage_visible``) come from the person at handover, or from any detector that implements
:class:`ConceptDetector`. The gate, multi-label output and facility choice are real.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Protocol

from feed.assignment import evaluate, pair_value, solve_greedy, solve_mip
from feed.config import DEFAULT_CONFIG, SimConfig
from feed.domain import DESTINATIONS, Facility, Item, travel
from feed.gate import check_pair, valid_pairs

UNSAFE_CONCEPTS = ("mold_detected", "spoilage_visible")


class ConceptDetector(Protocol):
    """Anything that maps a photo to concept probabilities (e.g. a trained FEEDNet)."""

    def __call__(self, image_bytes: bytes | None, item: Item) -> dict[str, float]: ...


def demo_network() -> list[Facility]:
    """A small, fixed pilot district (10 km x 10 km) used by the apps and docs."""
    return [
        Facility(0, "donation", 2.0, 3.0, 60.0, "Shelter A (community kitchen)"),
        Facility(1, "donation", 7.0, 8.0, 40.0, "Shelter B (night shelter)"),
        Facility(2, "donation", 5.5, 1.0, 30.0, "Shelter C (food bank)"),
        Facility(3, "feed", 9.0, 2.0, 80.0, "Farm (livestock)"),
        Facility(4, "compost", 1.0, 9.0, 300.0, "Compost site"),
        Facility(5, "biogas", 8.0, 5.0, 500.0, "Biogas plant (bio-CNG)"),
    ]


@dataclass
class RouteRequest:
    food: str
    storage: str
    hours_since_prep: float
    kg: float
    x: float
    y: float
    concepts: dict[str, float] = field(default_factory=dict)
    """Concept probabilities in [0, 1]; a person's yes/no is 1.0/0.0."""
    concept_threshold: float = 0.5


@dataclass
class FacilityOption:
    facility_id: int
    name: str
    kind: str
    road_km: float
    transit_h: float
    allowed: bool
    reasons: list[str]
    danger_hours: float | None
    value: float
    spare_kg: float


@dataclass
class RouteResult:
    destinations: dict[str, bool]
    """Multi-label output: is each destination type valid at one or more facilities?"""
    blocked_reasons: dict[str, list[str]]
    options: list[FacilityOption]
    chosen: FacilityOption | None
    """``None`` means landfill (no valid facility with capacity)."""
    hours_out_at_pickup: float
    flagged_concepts: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


def route_item(
    req: RouteRequest,
    facilities: list[Facility] | None = None,
    cfg: SimConfig = DEFAULT_CONFIG,
    remaining_kg: dict[int, float] | None = None,
) -> RouteResult:
    """Gate every facility for this item, then pick the highest-value one with capacity.

    For a single item the greedy choice is optimal; batches go through :func:`route_batch`.
    """
    facilities = facilities or demo_network()
    remaining_kg = remaining_kg or {f.id: f.cap_kg for f in facilities}
    flagged = [c for c in UNSAFE_CONCEPTS if req.concepts.get(c, 0.0) >= req.concept_threshold]
    item = Item(
        0,
        req.x,
        req.y,
        "app",
        req.kg,
        req.food,
        req.storage,
        req.hours_since_prep,
        spoiled_pred=bool(flagged),
    )
    options: list[FacilityOption] = []
    for f in facilities:
        t, d = travel(item, f, cfg)
        g = check_pair(item, f, cfg)
        spare = remaining_kg.get(f.id, f.cap_kg)
        reasons = list(g.reasons)
        if g.allowed and spare < item.kg:
            reasons.append(f"only {spare:.0f} kg capacity left")
        options.append(
            FacilityOption(
                f.id,
                f.name or f"{f.kind} {f.id}",
                f.kind,
                round(d, 2),
                round(t, 2),
                g.allowed,
                reasons,
                None if g.danger_hours is None else round(g.danger_hours, 2),
                round(pair_value(item, f, d, cfg), 2),
                spare,
            )
        )
    usable = [o for o in options if o.allowed and o.spare_kg >= item.kg]
    chosen = max(usable, key=lambda o: o.value) if usable else None
    dests = {k: any(o.allowed for o in options if o.kind == k) for k in DESTINATIONS}
    blocked = {
        k: sorted({r for o in options if o.kind == k for r in o.reasons})
        for k in DESTINATIONS
        if not dests[k]
    }
    return RouteResult(
        dests, blocked, options, chosen, round(item.hours_out_of_control(), 2), flagged
    )


def route_batch(
    items: list[Item],
    facilities: list[Facility],
    cfg: SimConfig = DEFAULT_CONFIG,
    time_limit_s: float = 10.0,
) -> dict:
    """Route many items at once with the exact solver and compare with the greedy rule."""
    pairs = valid_pairs(items, facilities, cfg)
    ex = solve_mip(items, facilities, pairs, cfg, time_limit_s)
    gr = solve_greedy(items, facilities, pairs, cfg)
    e = evaluate(items, facilities, pairs, ex.assign, cfg)
    g = evaluate(items, facilities, pairs, gr.assign, cfg)
    return {
        "assign": ex.assign,
        "status": ex.status,
        "runtime_s": ex.runtime_s,
        "value": e.value,
        "greedy_value": g.value,
        "kg_by_destination": e.kg_by_destination,
        "greedy_kg_by_destination": g.kg_by_destination,
        "unsafe_kg": e.unsafe_kg,
    }
