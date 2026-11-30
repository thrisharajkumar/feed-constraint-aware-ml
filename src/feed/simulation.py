"""Synthetic pilot district and a simulated concept detector.

No images are used here. Stage 1 is replaced by a detector whose recall and false-alarm rate
we control, so the gate and Stage 2 can be studied before real data exists.

The random-number calls are in exactly the same order as the original feasibility script
(``experiments/original/feed_sim.py``), so a given seed produces the same instance.
"""

from __future__ import annotations

import math
import random

from feed.config import DEFAULT_CONFIG, SimConfig
from feed.domain import Facility, Item

_NAMES = {
    "donation": "Shelter",
    "feed": "Farm",
    "compost": "Compost site",
    "biogas": "Biogas plant",
}


def make_instance(
    n: int, seed: int, cfg: SimConfig = DEFAULT_CONFIG
) -> tuple[list[Item], list[Facility]]:
    """Generate ``n`` surplus items and a facility network for one random district."""
    rng = random.Random(seed)
    items: list[Item] = []
    for i in range(n):
        src = rng.choices(list(cfg.sources), [v[0] for v in cfg.sources.values()])[0]
        kg = round(rng.lognormvariate(math.log(cfg.sources[src][1]), 0.5), 1)
        food = rng.choices(list(cfg.food_types), [v[0] for v in cfg.food_types.values()])[0]
        if food == "cooked_meal":
            storage = rng.choices(["hot_held", "chilled", "ambient"], [0.3, 0.4, 0.3])[0]
        else:
            storage = rng.choices(["chilled", "ambient"], [0.5, 0.5])[0]
        elapsed = rng.uniform(0, 3.5) if storage == "ambient" else rng.uniform(0, 24)
        base = cfg.food_types[food][1]
        p_spoil = base + (0.05 * elapsed if storage == "ambient" else 0.005 * elapsed)
        items.append(
            Item(
                i,
                rng.uniform(0, cfg.city_km),
                rng.uniform(0, cfg.city_km),
                src,
                kg,
                food,
                storage,
                elapsed,
                rng.random() < p_spoil,
            )
        )
    total = sum(it.kg for it in items)
    facilities: list[Facility] = []
    fid = 0
    # Facility counts scale with the network; capacities are sized so donation capacity binds.
    plan = [
        ("donation", max(2, n // 25), cfg.donation_capacity_share),
        ("feed", max(1, n // 100), 0.15),
        ("compost", max(1, n // 80), 0.40),
        ("biogas", max(1, n // 150), 0.60),
    ]
    for kind, count, share in plan:
        for k in range(count):
            facilities.append(
                Facility(
                    fid,
                    kind,  # type: ignore[arg-type]
                    rng.uniform(0, cfg.city_km),
                    rng.uniform(0, cfg.city_km),
                    round(share * total / count, 1),
                    f"{_NAMES[kind]} {k + 1}",
                )
            )
            fid += 1
    return items, facilities


def predict_concepts(items: list[Item], recall: float, false_alarm_rate: float, seed: int) -> None:
    """Simulated concept detector for ``spoilage_visible``.

    Flags a truly spoiled item with probability ``recall`` and a good item with probability
    ``false_alarm_rate``. Writes ``item.spoiled_pred`` in place.
    """
    rng = random.Random(seed + 999)
    for it in items:
        it.spoiled_pred = (
            (rng.random() < recall) if it.spoiled_true else (rng.random() < false_alarm_rate)
        )
