"""FEED: Food-waste Evaluation via Explainable Destination-routing.

Stage 1 decides which destinations are *valid* for a surplus item (multi-label, safety-gated);
Stage 2 assigns each item to a specific facility. See https://thrisharajkumar.github.io/feed-constraint-aware-ml
"""

from feed.assignment import Evaluation, Solution, evaluate, solve_cpsat, solve_greedy, solve_mip
from feed.config import DEFAULT_CONFIG, SimConfig
from feed.domain import DESTINATIONS, Facility, Item, travel
from feed.gate import (
    GateDecision,
    check_pair,
    danger_hours_at_arrival,
    destination_set,
    valid_pairs,
)
from feed.simulation import make_instance, predict_concepts

__version__ = "0.1.0"

__all__ = [
    "DEFAULT_CONFIG",
    "DESTINATIONS",
    "Evaluation",
    "Facility",
    "GateDecision",
    "Item",
    "SimConfig",
    "Solution",
    "check_pair",
    "danger_hours_at_arrival",
    "destination_set",
    "evaluate",
    "make_instance",
    "predict_concepts",
    "solve_cpsat",
    "solve_greedy",
    "solve_mip",
    "travel",
    "valid_pairs",
]
