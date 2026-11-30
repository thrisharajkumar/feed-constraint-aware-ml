"""Cost-sensitive training objective for FEEDNet.

Total loss = concept loss + lambda * cost-sensitive label loss.

The label loss is a weighted binary cross-entropy. Each label ``k`` has a weight for missing a
valid destination (``w_pos``) and for wrongly predicting it (``w_neg``). Wrongly predicting
``donation`` is a safety failure, so its ``w_neg`` is much larger than any other weight.
"""

from __future__ import annotations

import torch
import torch.nn.functional as F
from torch import nn

from feed.domain import DESTINATIONS


def default_label_weights(safety_weight: float = 20.0) -> tuple[torch.Tensor, torch.Tensor]:
    w_pos = torch.ones(len(DESTINATIONS))
    w_neg = torch.ones(len(DESTINATIONS))
    w_neg[DESTINATIONS.index("donation")] = safety_weight
    w_neg[DESTINATIONS.index("feed")] = safety_weight / 2
    return w_pos, w_neg


class CostSensitiveBCE(nn.Module):
    r"""L = -sum_k [ w_pos_k * y_k * log p_k + w_neg_k * (1 - y_k) * log(1 - p_k) ]"""

    def __init__(
        self, w_pos: torch.Tensor | None = None, w_neg: torch.Tensor | None = None
    ) -> None:
        super().__init__()
        dp, dn = default_label_weights()
        self.register_buffer("w_pos", w_pos if w_pos is not None else dp)
        self.register_buffer("w_neg", w_neg if w_neg is not None else dn)

    def forward(self, logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        targets = targets.float()
        weight = targets * self.w_pos + (1 - targets) * self.w_neg
        return F.binary_cross_entropy_with_logits(logits, targets, weight=weight)


class FEEDLoss(nn.Module):
    """Joint concept-bottleneck objective."""

    def __init__(self, label_loss: CostSensitiveBCE | None = None, lam: float = 1.0) -> None:
        super().__init__()
        self.label_loss = label_loss or CostSensitiveBCE()
        self.lam = lam

    def forward(
        self,
        concept_logits: torch.Tensor,
        concept_targets: torch.Tensor,
        label_logits: torch.Tensor,
        label_targets: torch.Tensor,
    ) -> torch.Tensor:
        c = F.binary_cross_entropy_with_logits(concept_logits, concept_targets.float())
        return c + self.lam * self.label_loss(label_logits, label_targets)
