"""Split conformal prediction for multi-label destination sets.

Raw sigmoid scores look like probabilities but are often overconfident. Conformal prediction
wraps any model and returns *sets* with a distribution-free guarantee:

    P(true label set is contained in the predicted set) >= 1 - alpha

assuming calibration and test data are exchangeable.

Nonconformity score of an example = ``max over its true labels of (1 - p_label)``, i.e. how
unconvincing the model found the least-convincing correct label.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class MultiLabelConformal:
    """Fit on a held-out calibration set, then call :meth:`predict_sets`."""

    alpha: float = 0.05
    qhat: float | None = None

    def fit(self, probs: np.ndarray, labels: np.ndarray) -> MultiLabelConformal:
        """``probs`` and ``labels`` are ``(n, k)``; each row needs one or more true labels."""
        probs = np.asarray(probs, dtype=float)
        labels = np.asarray(labels, dtype=bool)
        keep = labels.any(axis=1)
        scores = np.where(labels[keep], 1.0 - probs[keep], -np.inf).max(axis=1)
        n = len(scores)
        if n == 0:
            raise ValueError("calibration set has no labelled rows")
        level = min(1.0, np.ceil((n + 1) * (1 - self.alpha)) / n)
        self.qhat = float(np.quantile(scores, level, method="higher"))
        return self

    def predict_sets(self, probs: np.ndarray) -> np.ndarray:
        """Boolean ``(n, k)`` mask: label ``k`` is in the set when ``1 - p_k <= qhat``."""
        if self.qhat is None:
            raise RuntimeError("call fit() first")
        return (1.0 - np.asarray(probs, dtype=float)) <= self.qhat

    @staticmethod
    def coverage(sets: np.ndarray, labels: np.ndarray) -> float:
        """Share of rows whose full true label set is inside the predicted set."""
        labels = np.asarray(labels, dtype=bool)
        return float(((~labels) | sets).all(axis=1).mean())
