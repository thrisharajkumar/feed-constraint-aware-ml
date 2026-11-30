"""The refactored package must match the original paper scripts exactly."""

import importlib.util
import sys
from pathlib import Path

import pytest

from feed import make_instance, predict_concepts, valid_pairs

ORIGINAL = Path(__file__).resolve().parents[1] / "experiments" / "original" / "feed_sim.py"


@pytest.fixture(scope="module")
def original():
    spec = importlib.util.spec_from_file_location("feed_sim_original", ORIGINAL)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["feed_sim_original"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("n,seed", [(10, 0), (50, 3), (200, 7)])
def test_same_instances_and_gate(original, n, seed):
    a_items, a_fac = make_instance(n, seed)
    b_items, b_fac = original.make_instance(n, seed)
    for a, b in zip(a_items, b_items, strict=True):
        assert (a.x, a.y, a.kg, a.food, a.storage, a.elapsed_h, a.spoiled_true) == (
            b.x,
            b.y,
            b.kg,
            b.food,
            b.storage,
            b.elapsed_h,
            b.spoiled_true,
        )
    assert [(f.kind, f.x, f.y, f.cap_kg) for f in a_fac] == [
        (f.kind, f.x, f.y, f.cap_kg) for f in b_fac
    ]
    predict_concepts(a_items, 0.95, 0.05, seed)
    original.predict_concepts(b_items, 0.95, 0.05, seed)
    assert valid_pairs(a_items, a_fac) == original.valid_pairs(b_items, b_fac)
