"""Core data types: surplus items, facilities, and travel between them."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

from feed.config import DEFAULT_CONFIG, SimConfig

Destination = Literal["donation", "feed", "compost", "biogas"]
DESTINATIONS: tuple[Destination, ...] = ("donation", "feed", "compost", "biogas")
Storage = Literal["hot_held", "chilled", "ambient"]


@dataclass
class Item:
    """One surplus food item, as captured in the app (photo + metadata).

    Coordinates are in km inside the pilot district.
    """

    id: int
    x: float
    y: float
    source: str
    kg: float
    food: str
    storage: str
    elapsed_h: float
    """Hours since preparation."""
    spoiled_true: bool = False
    """Ground truth for visible spoilage (known only in simulation)."""
    spoiled_pred: bool = False
    """Concept prediction: did the detector flag visible spoilage?"""

    def hours_out_of_control(self) -> float:
        """Hours already spent in the 5-60 C danger zone at pickup.

        Ambient food has been out of control since preparation. Chilled or hot-held food is
        under control until it is collected.
        """
        return self.elapsed_h if self.storage == "ambient" else 0.0


@dataclass
class Facility:
    """A real endpoint: NGO/shelter (donation), farm (feed), compost site or biogas plant."""

    id: int
    kind: Destination
    x: float
    y: float
    cap_kg: float
    name: str = ""


def travel(
    a: Item | Facility, b: Item | Facility, cfg: SimConfig = DEFAULT_CONFIG
) -> tuple[float, float]:
    """Return ``(hours, road_km)`` between two points, using a detour factor and fixed speed."""
    d = cfg.detour * math.hypot(a.x - b.x, a.y - b.y)
    return d / cfg.speed_kmh, d
