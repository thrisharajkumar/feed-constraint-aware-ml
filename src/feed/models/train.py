"""Minimal training loop, plus a synthetic dataset to smoke-test the pipeline.

The synthetic dataset uses random images, so the model learns only metadata patterns. Its
job is to prove the code path works end to end. Real training waits for pilot images.
"""

from __future__ import annotations

import math
import random

import torch
from torch.utils.data import DataLoader, Dataset

from feed.config import DEFAULT_CONFIG
from feed.models.feednet import FOOD_TYPES, STORAGE_MODES, FEEDNet
from feed.models.losses import FEEDLoss


class SyntheticFoodDataset(Dataset):
    """Random images with labels derived from the simulation's rules."""

    def __init__(
        self, n: int = 64, image_size: int = 64, seed: int = 0, n_concepts: int = 4
    ) -> None:
        rng = random.Random(seed)
        g = torch.Generator().manual_seed(seed)
        self.images = torch.randn(n, 3, image_size, image_size, generator=g)
        self.rows = []
        for _ in range(n):
            food = rng.randrange(len(FOOD_TYPES))
            storage = rng.randrange(len(STORAGE_MODES))
            hours = rng.uniform(0, 6)
            kg = rng.lognormvariate(math.log(8), 0.5)
            spoiled = rng.random() < 0.1 + 0.05 * hours * (STORAGE_MODES[storage] == "ambient")
            concepts = [float(spoiled), float(spoiled), 0.0, 0.0][:n_concepts]
            plant = DEFAULT_CONFIG.is_plant_based(FOOD_TYPES[food])
            labels = [float(not spoiled), float(plant and not spoiled), 1.0, 1.0]
            self.rows.append((food, storage, [math.log1p(kg), hours / 24], concepts, labels))

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, i: int):
        food, storage, numeric, concepts, labels = self.rows[i]
        return (
            self.images[i],
            torch.tensor(food),
            torch.tensor(storage),
            torch.tensor(numeric, dtype=torch.float32),
            torch.tensor(concepts),
            torch.tensor(labels),
        )


def train_epoch(
    model: FEEDNet,
    loader: DataLoader,
    optimiser: torch.optim.Optimizer,
    loss_fn: FEEDLoss | None = None,
) -> float:
    """One pass over ``loader``; returns the mean loss."""
    loss_fn = loss_fn or FEEDLoss()
    model.train()
    total, n = 0.0, 0
    for images, food, storage, numeric, concepts, labels in loader:
        out = model(images, food, storage, numeric)
        loss = loss_fn(out.concept_logits, concepts, out.label_logits, labels)
        optimiser.zero_grad()
        loss.backward()
        optimiser.step()
        total += loss.item() * len(images)
        n += len(images)
    return total / max(n, 1)
