"""All tunable assumptions in one place.

Every default here matches the feasibility study in the paper's appendix, so the
package reproduces the published numbers unless you change a value on purpose.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Value per kg, ordered by the US EPA 2023 Wasted Food Scale.
# Compost and anaerobic digestion ("biogas") are co-equal tiers.
DEFAULT_VALUE_PER_KG: dict[str, float] = {
    "donation": 4.0,
    "feed": 3.0,
    "biogas": 2.0,
    "compost": 2.0,
    "landfill": 0.0,
}

# food type -> (probability, base rate of visible spoilage, plant-based?)
DEFAULT_FOOD_TYPES: dict[str, tuple[float, float, bool]] = {
    "cooked_meal": (0.50, 0.03, False),
    "bakery": (0.15, 0.05, True),
    "produce": (0.25, 0.08, True),
    "meat_dairy": (0.10, 0.04, False),
}

# source -> (probability, mean kg of a log-normal quantity)
DEFAULT_SOURCES: dict[str, tuple[float, float]] = {
    "restaurant": (0.5, 10.0),
    "hotel": (0.2, 20.0),
    "household": (0.3, 1.5),
}


@dataclass(frozen=True)
class SimConfig:
    """Assumptions for the synthetic pilot district and the safety gate."""

    city_km: float = 10.0
    """Side of the square pilot district (km)."""
    speed_kmh: float = 20.0
    """Urban collection-vehicle speed."""
    detour: float = 1.3
    """Road-network detour factor over straight-line distance."""
    pickup_h: float = 0.25
    """Time to dispatch and collect after a request."""
    serve_buffer_h: float = 0.5
    """The receiving NGO must serve within this time of arrival."""
    danger_limit_h: float = 4.0
    """2-hour/4-hour rule: at most 4 h total out of temperature control, then use immediately."""
    transport_penalty: float = 0.02
    """Value units lost per kg-km of transport."""
    donation_capacity_share: float = 0.35
    """Total shelter capacity as a share of surplus kg. 0.35 binds; 1.0 is 'ample'."""
    value_per_kg: dict[str, float] = field(default_factory=lambda: dict(DEFAULT_VALUE_PER_KG))
    food_types: dict[str, tuple[float, float, bool]] = field(
        default_factory=lambda: dict(DEFAULT_FOOD_TYPES)
    )
    sources: dict[str, tuple[float, float]] = field(default_factory=lambda: dict(DEFAULT_SOURCES))
    feed_allowed: bool = True
    """Set False where catering waste as animal feed is banned (e.g. the EU)."""

    def is_plant_based(self, food: str) -> bool:
        return self.food_types[food][2]


DEFAULT_CONFIG = SimConfig()
