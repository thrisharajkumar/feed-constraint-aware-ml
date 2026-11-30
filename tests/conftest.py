import pytest

from feed import Facility, Item


@pytest.fixture
def ambient_rice() -> Item:
    """Cooked meal, ambient, 2.5 h since prep (the docs' worked example)."""
    return Item(0, 0.0, 0.0, "restaurant", 10.0, "cooked_meal", "ambient", 2.5)


@pytest.fixture
def near_and_far_shelters() -> list[Facility]:
    return [
        Facility(0, "donation", 6.0, 0.0, 100.0, "near"),  # 6 km straight line
        Facility(1, "donation", 15.0, 0.0, 100.0, "far"),  # 15 km straight line
    ]
