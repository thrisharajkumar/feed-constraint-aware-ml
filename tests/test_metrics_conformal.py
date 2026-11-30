import numpy as np
import pytest

from feed.conformal import MultiLabelConformal
from feed.metrics import (
    cost_weighted_hamming,
    hierarchy_distance,
    precision_at_recall,
    stage1_attributable_gap,
)


def test_false_donation_costs_more_than_missed_compost():
    truth = np.array([[0, 0, 1, 1]])
    wrong_donation = np.array([[1, 0, 1, 1]])
    missed_compost = np.array([[0, 0, 0, 1]])
    assert cost_weighted_hamming(truth, wrong_donation) > cost_weighted_hamming(
        truth, missed_compost
    )
    assert cost_weighted_hamming(truth, truth) == 0


def test_precision_at_recall():
    scores = np.array([0.9, 0.8, 0.7, 0.2, 0.1, 0.05])
    unsafe = np.array([1, 1, 0, 1, 0, 0], dtype=bool)
    r = precision_at_recall(scores, unsafe, target_recall=1.0)
    assert r["recall"] == 1.0
    assert r["threshold"] == pytest.approx(0.2)
    assert r["precision"] == pytest.approx(3 / 4)
    assert r["false_alarm_rate"] == pytest.approx(1 / 3)


def test_hierarchy_distance_and_gap():
    assert hierarchy_distance(["compost"], ["biogas"]) == 0
    assert hierarchy_distance(["donation"], ["landfill"]) == 3
    assert stage1_attributable_gap(100.0, 95.0) == pytest.approx(0.05)


def test_conformal_coverage_guarantee():
    rng = np.random.default_rng(0)
    n, k = 4000, 4
    labels = rng.random((n, k)) < 0.5
    labels[~labels.any(axis=1), 2] = True
    probs = np.clip(labels * 0.7 + rng.normal(0, 0.2, (n, k)), 0, 1)
    cal, test = slice(0, 2000), slice(2000, None)
    cp = MultiLabelConformal(alpha=0.1).fit(probs[cal], labels[cal])
    cov = MultiLabelConformal.coverage(cp.predict_sets(probs[test]), labels[test])
    assert cov >= 0.88  # guarantee is 0.90 in expectation; small finite-sample slack
