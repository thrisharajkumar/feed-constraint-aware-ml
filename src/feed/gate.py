"""The safety gate, evaluated at projected arrival time.

Donation is allowed for an (item, facility) pair only if both hold:

1. **Visual concept check:** no unsafe concept (e.g. ``mold_detected``) is flagged.
2. **Time-temperature check:** hours out of temperature control at serving, i.e.
   ``out_so_far + pickup + transit_to_this_facility + serving_buffer``, stay within the
   2-hour/4-hour rule's 4-hour limit. Transport is conservatively treated as uncontrolled.

Because transit depends on which facility Stage 2 picks, validity is resolved per
(item, facility) pair: a nearby shelter can be valid where a distant one is not.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Literal

from feed.config import DEFAULT_CONFIG, SimConfig
from feed.domain import Facility, Item, travel

GateMode = Literal["arrival", "pickup"]


def danger_hours_at_arrival(item: Item, transit_h: float, cfg: SimConfig = DEFAULT_CONFIG) -> float:
    """Projected hours out of temperature control when the food is served at the facility."""
    return item.hours_out_of_control() + cfg.pickup_h + transit_h + cfg.serve_buffer_h


@dataclass
class GateDecision:
    """Why a destination was allowed or blocked for one item at one facility."""

    allowed: bool
    reasons: list[str] = field(default_factory=list)
    danger_hours: float | None = None


def check_pair(
    item: Item,
    facility: Facility,
    cfg: SimConfig = DEFAULT_CONFIG,
    *,
    use_pred: bool = True,
    mode: GateMode = "arrival",
) -> GateDecision:
    """Decide whether ``item`` may go to ``facility``, with human-readable reasons.

    ``mode="pickup"`` reproduces the weaker baseline from the paper's ablation: a visual check
    only, with no time-temperature check, as if safety were judged at pickup time.
    """
    spoiled = item.spoiled_pred if use_pred else item.spoiled_true
    kind = facility.kind
    if kind == "donation":
        reasons: list[str] = []
        if spoiled:
            reasons.append("visible spoilage detected (concept gate)")
        if mode == "pickup":
            return GateDecision(not reasons, reasons)
        t, _ = travel(item, facility, cfg)
        hours = danger_hours_at_arrival(item, t, cfg)
        if hours > cfg.danger_limit_h:
            reasons.append(
                f"{hours:.2f} h out of temperature control at serving exceeds "
                f"the {cfg.danger_limit_h:g} h limit"
            )
        return GateDecision(not reasons, reasons, hours)
    if kind == "feed":
        reasons = []
        if not cfg.feed_allowed:
            reasons.append("animal feed from food waste is not permitted in this region")
        if not cfg.is_plant_based(item.food):
            reasons.append("feed accepts plant-based items only")
        if spoiled:
            reasons.append("visible spoilage detected (concept gate)")
        return GateDecision(not reasons, reasons)
    # compost and anaerobic digestion accept all organics
    return GateDecision(True, [])


def valid_pairs(
    items: Iterable[Item],
    facilities: list[Facility],
    cfg: SimConfig = DEFAULT_CONFIG,
    *,
    use_pred: bool = True,
    mode: GateMode = "arrival",
) -> dict[tuple[int, int], float]:
    """Multi-label output resolved per pair: ``{(item_id, facility_id): road_km}`` for every
    allowed pair. An item with no allowed pair goes to landfill."""
    pairs: dict[tuple[int, int], float] = {}
    for it in items:
        for f in facilities:
            if check_pair(it, f, cfg, use_pred=use_pred, mode=mode).allowed:
                pairs[(it.id, f.id)] = travel(it, f, cfg)[1]
    return pairs


def destination_set(
    item: Item,
    facilities: list[Facility],
    cfg: SimConfig = DEFAULT_CONFIG,
    *,
    use_pred: bool = True,
) -> set[str]:
    """Stage 1 output for one item: destination *types* valid at one or more facilities."""
    return {f.kind for f in facilities if check_pair(item, f, cfg, use_pred=use_pred).allowed}
