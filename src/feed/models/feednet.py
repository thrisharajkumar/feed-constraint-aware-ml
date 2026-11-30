"""FEEDNet: the proposed Stage 1 model (PyTorch).

    image ──► EfficientNet encoder ──► image tokens (K, V)
                                              │
    metadata ──► metadata encoder ──► query tokens (Q) ──► cross-attention ──► fused vector
                                                                                  │
                                                       concept head (mold, spoilage, ...)
                                                                                  │
                                         hard safety gate (concepts + time-temperature mask)
                                                                                  │
                                 multi-label head ──► P(donation), P(feed), P(compost), P(biogas)

This is the architecture proposed in the paper. It has not been trained on real data yet;
the pilot will provide the images. Requires the ``ml`` extra (``pip install -e ".[ml]"``).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import torch
from torch import nn

from feed.domain import DESTINATIONS

DEFAULT_CONCEPTS: tuple[str, ...] = (
    "mold_detected",
    "spoilage_visible",
    "discoloration",
    "packaging_damaged",
)
UNSAFE_CONCEPTS: tuple[str, ...] = ("mold_detected", "spoilage_visible")
FOOD_TYPES: tuple[str, ...] = ("cooked_meal", "bakery", "produce", "meat_dairy")
STORAGE_MODES: tuple[str, ...] = ("hot_held", "chilled", "ambient")


@dataclass
class FEEDNetConfig:
    backbone: str = "efficientnet_b0"
    """One of efficientnet_b0 ... efficientnet_b4, resnet50, convnext_tiny."""
    pretrained: bool = False
    """Load ImageNet weights (downloads on first use)."""
    d_model: int = 256
    n_heads: int = 4
    n_queries: int = 4
    concepts: tuple[str, ...] = DEFAULT_CONCEPTS
    unsafe_concepts: tuple[str, ...] = UNSAFE_CONCEPTS
    gate_threshold: float = 0.5
    """An unsafe concept at or above this probability hard-blocks donation and feed."""
    dropout: float = 0.1
    destinations: tuple[str, ...] = field(default_factory=lambda: tuple(DESTINATIONS))


class VisionEncoder(nn.Module):
    """CNN backbone turned into a sequence of image-region tokens."""

    def __init__(self, cfg: FEEDNetConfig) -> None:
        super().__init__()
        import torchvision.models as tvm

        weights = "DEFAULT" if cfg.pretrained else None
        name = cfg.backbone
        if name.startswith("efficientnet_b"):
            net = getattr(tvm, name)(weights=weights)
            self.features = net.features
            channels = net.classifier[1].in_features
        elif name == "resnet50":
            net = tvm.resnet50(weights=weights)
            self.features = nn.Sequential(*list(net.children())[:-2])
            channels = 2048
        elif name == "convnext_tiny":
            net = tvm.convnext_tiny(weights=weights)
            self.features = net.features
            channels = 768
        else:
            raise ValueError(f"unknown backbone {name!r}")
        self.proj = nn.Conv2d(channels, cfg.d_model, kernel_size=1)

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        fmap = self.proj(self.features(images))  # (B, d, H, W)
        return fmap.flatten(2).transpose(1, 2)  # (B, H*W, d): one token per image region


class MetadataEncoder(nn.Module):
    """Food type, storage mode, log-quantity and hours since preparation -> query tokens."""

    def __init__(self, cfg: FEEDNetConfig) -> None:
        super().__init__()
        d = cfg.d_model
        self.food = nn.Embedding(len(FOOD_TYPES), d)
        self.storage = nn.Embedding(len(STORAGE_MODES), d)
        self.numeric = nn.Sequential(nn.Linear(2, d), nn.GELU(), nn.Linear(d, d))
        self.to_queries = nn.Linear(d, cfg.n_queries * d)
        self.n_queries, self.d = cfg.n_queries, d

    def forward(
        self, food_idx: torch.Tensor, storage_idx: torch.Tensor, numeric: torch.Tensor
    ) -> tuple[torch.Tensor, torch.Tensor]:
        m = self.food(food_idx) + self.storage(storage_idx) + self.numeric(numeric)
        q = self.to_queries(m).view(-1, self.n_queries, self.d)
        return m, q


class CrossAttentionFusion(nn.Module):
    """Metadata queries attend over image tokens: softmax(QK^T / sqrt(d)) V."""

    def __init__(self, cfg: FEEDNetConfig) -> None:
        super().__init__()
        d = cfg.d_model
        self.attn = nn.MultiheadAttention(d, cfg.n_heads, dropout=cfg.dropout, batch_first=True)
        self.norm1, self.norm2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.ffn = nn.Sequential(
            nn.Linear(d, 4 * d), nn.GELU(), nn.Dropout(cfg.dropout), nn.Linear(4 * d, d)
        )

    def forward(
        self, queries: torch.Tensor, tokens: torch.Tensor
    ) -> tuple[torch.Tensor, torch.Tensor]:
        out, weights = self.attn(queries, tokens, tokens, need_weights=True)
        h = self.norm1(queries + out)
        h = self.norm2(h + self.ffn(h))
        return h.mean(dim=1), weights  # pooled (B, d), attention map (B, n_queries, H*W)


@dataclass
class FEEDNetOutput:
    concept_logits: torch.Tensor
    concept_probs: torch.Tensor
    label_logits: torch.Tensor
    """Pre-gate logits, used by the loss."""
    label_probs: torch.Tensor
    """Post-gate probabilities: blocked labels are exactly 0."""
    gate_mask: torch.Tensor
    """True where a label is allowed."""
    attention: torch.Tensor


class FEEDNet(nn.Module):
    """Concept-bottleneck multi-label classifier with a hard safety gate."""

    def __init__(self, cfg: FEEDNetConfig | None = None) -> None:
        super().__init__()
        self.cfg = cfg = cfg or FEEDNetConfig()
        self.vision = VisionEncoder(cfg)
        self.meta = MetadataEncoder(cfg)
        self.fusion = CrossAttentionFusion(cfg)
        self.concept_head = nn.Linear(cfg.d_model, len(cfg.concepts))
        # The label head sees ONLY concepts plus explicit metadata (bottleneck): no hidden
        # visual shortcut around the interpretable layer.
        self.label_head = nn.Sequential(
            nn.Linear(len(cfg.concepts) + cfg.d_model, cfg.d_model),
            nn.GELU(),
            nn.Linear(cfg.d_model, len(cfg.destinations)),
        )
        self._unsafe_idx = [cfg.concepts.index(c) for c in cfg.unsafe_concepts]
        self._blocked_by_unsafe = [cfg.destinations.index(d) for d in ("donation", "feed")]

    def forward(
        self,
        images: torch.Tensor,
        food_idx: torch.Tensor,
        storage_idx: torch.Tensor,
        numeric: torch.Tensor,
        *,
        time_ok: torch.Tensor | None = None,
        concept_override: torch.Tensor | None = None,
    ) -> FEEDNetOutput:
        """Run Stage 1.

        Args:
            images: ``(B, 3, H, W)`` normalised RGB.
            food_idx: ``(B,)`` indices into ``FOOD_TYPES``.
            storage_idx: ``(B,)`` indices into ``STORAGE_MODES``.
            numeric: ``(B, 2)`` = ``[log1p(kg), hours_since_prep / 24]``.
            time_ok: ``(B,)`` bool from the time-temperature check at projected arrival
                (:func:`feed.gate.danger_hours_at_arrival`). ``False`` blocks donation.
            concept_override: ``(B, n_concepts)`` with values in ``[0, 1]`` where a volunteer
                corrected a concept and ``NaN`` elsewhere (test-time intervention).
        """
        tokens = self.vision(images)
        m, q = self.meta(food_idx, storage_idx, numeric)
        fused, attn = self.fusion(q, tokens)
        c_logits = self.concept_head(fused)
        c_probs = torch.sigmoid(c_logits)
        if concept_override is not None:
            c_probs = torch.where(torch.isnan(concept_override), c_probs, concept_override)
        y_logits = self.label_head(torch.cat([c_probs, m], dim=-1))
        mask = self.gate(c_probs, time_ok)
        y_probs = torch.sigmoid(y_logits) * mask
        return FEEDNetOutput(c_logits, c_probs, y_logits, y_probs, mask, attn)

    def gate(
        self, concept_probs: torch.Tensor, time_ok: torch.Tensor | None = None
    ) -> torch.Tensor:
        """Hard gate: a rule, not a learned weight, so it can never be outvoted."""
        B = concept_probs.shape[0]
        mask = torch.ones(
            B, len(self.cfg.destinations), dtype=torch.bool, device=concept_probs.device
        )
        unsafe = (concept_probs[:, self._unsafe_idx] >= self.cfg.gate_threshold).any(dim=1)
        for j in self._blocked_by_unsafe:
            mask[:, j] &= ~unsafe
        if time_ok is not None:
            mask[:, self.cfg.destinations.index("donation")] &= time_ok.bool()
        return mask
