import math

import pytest

torch = pytest.importorskip("torch")
pytest.importorskip("torchvision")

from torch.utils.data import DataLoader  # noqa: E402

from feed.models import FEEDNet, FEEDNetConfig, SyntheticFoodDataset, train_epoch  # noqa: E402

pytestmark = pytest.mark.torch


@pytest.fixture(scope="module")
def model():
    torch.manual_seed(0)
    return FEEDNet(FEEDNetConfig(d_model=64, n_heads=2, n_queries=2)).eval()


def _batch(b=3):
    return (
        torch.randn(b, 3, 64, 64),
        torch.tensor([0, 1, 2][:b]),
        torch.tensor([2, 1, 0][:b]),
        torch.tensor([[math.log1p(10), 0.1]] * b),
    )


def test_shapes(model):
    out = model(*_batch())
    assert out.concept_probs.shape == (3, 4)
    assert out.label_probs.shape == (3, 4)
    assert out.attention.shape[:2] == (3, 2)


def test_volunteer_override_hard_blocks_donation_and_feed(model):
    override = torch.full((3, 4), float("nan"))
    override[0, 0] = 1.0  # mold_detected = yes on item 0
    out = model(*_batch(), concept_override=override)
    assert out.label_probs[0, 0] == 0 and out.label_probs[0, 1] == 0
    assert out.label_probs[0, 2] > 0 and out.label_probs[0, 3] > 0


def test_time_check_blocks_donation_only(model):
    override = torch.zeros(3, 4)  # all concepts clean
    out = model(*_batch(), time_ok=torch.tensor([False, True, True]), concept_override=override)
    assert out.label_probs[0, 0] == 0
    assert out.label_probs[1, 0] > 0


def test_one_training_step_runs():
    torch.manual_seed(0)
    m = FEEDNet(FEEDNetConfig(d_model=32, n_heads=2, n_queries=1))
    loader = DataLoader(SyntheticFoodDataset(n=8), batch_size=4)
    loss = train_epoch(m, loader, torch.optim.AdamW(m.parameters(), lr=1e-3))
    assert math.isfinite(loss)
