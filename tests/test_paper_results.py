"""Regression tests for the headline numbers published in the paper."""

import statistics as st

import pytest

from feed.experiments import run_detector_sensitivity, run_gate_ablation


@pytest.mark.slow
def test_gate_ablation_matches_paper():
    rows = run_gate_ablation()
    naive = [r["unsafe_naive"] for r in rows]
    assert st.mean(naive) == pytest.approx(0.027, abs=0.001)  # "2.7% on average"
    assert max(naive) == pytest.approx(0.10, abs=0.005)  # "up to 10%"
    assert all(r["unsafe_full"] == 0 for r in rows)  # "all of which the full gate blocks"


@pytest.mark.slow
def test_detector_sensitivity_matches_paper():
    rows = run_detector_sensitivity(detectors=[(0.99, 0.10), (0.95, 0.05)])
    by = {r: [x for x in rows if x["recall"] == r] for r in (0.99, 0.95)}
    assert st.mean(x["unsafe"] for x in by[0.99]) == pytest.approx(0.0037, abs=0.0005)
    assert st.mean(x["unsafe"] for x in by[0.95]) == pytest.approx(0.0116, abs=0.0005)
    assert st.mean(x["donation_forgone"] for x in by[0.99]) == pytest.approx(0.098, abs=0.002)
    assert st.mean(x["donation_forgone"] for x in by[0.95]) == pytest.approx(0.050, abs=0.002)
