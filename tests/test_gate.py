from dataclasses import replace

import pytest

from feed import (
    DEFAULT_CONFIG,
    Facility,
    Item,
    check_pair,
    danger_hours_at_arrival,
    travel,
    valid_pairs,
)


def test_worked_example_near_allowed_far_blocked(ambient_rice, near_and_far_shelters):
    near, far = near_and_far_shelters
    # 6 km x 1.3 / 20 km/h = 0.39 h; 2.5 + 0.25 + 0.39 + 0.5 = 3.64 h
    assert danger_hours_at_arrival(ambient_rice, travel(ambient_rice, near)[0]) == pytest.approx(
        3.64
    )
    assert check_pair(ambient_rice, near).allowed
    far_decision = check_pair(ambient_rice, far)
    assert not far_decision.allowed
    assert far_decision.danger_hours == pytest.approx(4.225)
    assert "exceeds" in far_decision.reasons[0]


def test_pickup_mode_misses_the_time_breach(ambient_rice, near_and_far_shelters):
    _, far = near_and_far_shelters
    assert check_pair(ambient_rice, far, mode="pickup").allowed


def test_visible_spoilage_blocks_donation_and_feed_only():
    bread = Item(0, 0, 0, "hotel", 3, "bakery", "chilled", 1.0, spoiled_pred=True)
    kinds = ["donation", "feed", "compost", "biogas"]
    decisions = {
        k: check_pair(bread, Facility(i, k, 1, 1, 100)).allowed for i, k in enumerate(kinds)
    }
    assert decisions == {"donation": False, "feed": False, "compost": True, "biogas": True}


def test_feed_is_plant_based_only_and_configurable():
    chicken = Item(0, 0, 0, "restaurant", 5, "meat_dairy", "chilled", 1.0)
    bread = Item(1, 0, 0, "hotel", 3, "bakery", "chilled", 1.0)
    farm = Facility(0, "feed", 1, 1, 100)
    assert not check_pair(chicken, farm).allowed
    assert check_pair(bread, farm).allowed
    eu = replace(DEFAULT_CONFIG, feed_allowed=False)
    assert not check_pair(bread, farm, eu).allowed


def test_chilled_food_starts_with_zero_hours_out():
    chilled = Item(0, 0, 0, "hotel", 3, "cooked_meal", "chilled", 20.0)
    assert chilled.hours_out_of_control() == 0.0


def test_valid_pairs_contains_only_allowed(ambient_rice, near_and_far_shelters):
    pairs = valid_pairs([ambient_rice], near_and_far_shelters)
    assert set(pairs) == {(0, 0)}
    assert pairs[(0, 0)] == pytest.approx(7.8)
