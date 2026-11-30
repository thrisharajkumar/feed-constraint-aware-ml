"""Safety-aware evaluation metrics proposed in the paper.

Standard multi-label metrics (Hamming loss, macro-F1) treat every error the same. In FEED,
sending spoiled food to a shelter is a *safety failure*, while sending good food to compost
is only an *efficiency loss*, so these metrics weight errors by what they cost.
The exact weights are an open question for the mentorship period.
"""

from __future__ import annotations

import numpy as np

from feed.domain import DESTINATIONS

#: Tier on the EPA Wasted Food Scale (lower is better). Compost and AD are co-equal.
EPA_TIER: dict[str, int] = {"donation": 0, "feed": 1, "compost": 2, "biogas": 2, "landfill": 3}


def cost_weighted_hamming(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    fp_cost: np.ndarray | None = None,
    fn_cost: np.ndarray | None = None,
) -> float:
    """Hamming loss with an asymmetric cost per label and error direction.

    ``y_true`` and ``y_pred`` are ``(n_items, n_labels)`` 0/1 arrays over
    :data:`feed.domain.DESTINATIONS`. By default a false positive on ``donation`` (calling
    unsafe food donatable) costs 10x any other error.
    """
    y_true = np.asarray(y_true, dtype=bool)
    y_pred = np.asarray(y_pred, dtype=bool)
    k = y_true.shape[1]
    if fp_cost is None:
        fp_cost = np.ones(k)
        fp_cost[DESTINATIONS.index("donation")] = 10.0
    if fn_cost is None:
        fn_cost = np.ones(k)
    fp = (~y_true & y_pred) * fp_cost
    fn = (y_true & ~y_pred) * fn_cost
    return float((fp + fn).sum() / (y_true.size * max(fp_cost.max(), fn_cost.max())))


def precision_at_recall(
    scores: np.ndarray, is_unsafe: np.ndarray, target_recall: float = 0.99
) -> dict[str, float]:
    """Fix recall on *unsafe* items at ``target_recall`` and report what it costs.

    ``scores`` are unsafe-probabilities. Returns the threshold, the achieved recall, the
    precision, and the false-alarm rate (share of safe items wrongly blocked).
    """
    scores = np.asarray(scores, dtype=float)
    y = np.asarray(is_unsafe, dtype=bool)
    if y.sum() == 0:
        raise ValueError("need at least one unsafe item")
    pos = np.sort(scores[y])[::-1]
    k = int(np.ceil(target_recall * len(pos))) - 1
    thr = pos[max(k, 0)]
    flagged = scores >= thr
    tp = (flagged & y).sum()
    return {
        "threshold": float(thr),
        "recall": float(tp / y.sum()),
        "precision": float(tp / max(flagged.sum(), 1)),
        "false_alarm_rate": float((flagged & ~y).sum() / max((~y).sum(), 1)),
    }


def hierarchy_distance(true_dest: list[str], pred_dest: list[str]) -> float:
    """Mean distance in EPA tiers between the true and predicted best destination.

    Predicting compost when biogas was right costs 0; predicting landfill when donation was
    right costs 3.
    """
    d = [abs(EPA_TIER[t] - EPA_TIER[p]) for t, p in zip(true_dest, pred_dest, strict=True)]
    return float(np.mean(d))


def stage1_attributable_gap(oracle_value: float, predicted_value: float) -> float:
    """Share of Stage 2 value lost because of Stage 1 errors.

    ``oracle_value`` is the optimal routing value with perfect concepts; ``predicted_value``
    is the optimal routing value with the model's concepts, scored against ground truth. Both
    use the same exact solver, so the gap isolates classification error from routing error.
    """
    return (oracle_value - predicted_value) / oracle_value
