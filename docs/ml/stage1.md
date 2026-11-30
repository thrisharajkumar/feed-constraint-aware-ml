# Stage 1: the constraint-aware classifier

Stage 1 turns a photo plus metadata into a safe set of destinations through five pieces: a vision encoder, a metadata encoder, cross-attention fusion, a concept bottleneck that hard-gates the output, and a cost-sensitive loss with conformal confidence. Implementation: `feed.models.FEEDNet`.

!!! info "Status"
    The architecture is implemented and unit-tested on synthetic tensors. It is **not trained**: training needs the pilot's images of prepared and mixed dishes, which no public dataset covers.

## Problem formulation

Given image \(x\) and metadata \(m\), predict a set of valid destinations

\[
y \subseteq \{\text{donation}, \text{feed}, \text{compost}, \text{biogas}\}
\]

This is **multi-label** (any subset can be right), not multi-class (exactly one is right). A fresh rice dish may be valid for all four; mouldy bread only for compost and biogas. Each label has its own sigmoid rather than one softmax that forces labels to compete.

## 1. Vision encoder

```mermaid
flowchart LR
    I["Image 3×H×W"] --> B["EfficientNet features<br/>(compound-scaled CNN)"] --> P["1×1 conv<br/>to d_model"] --> T["Tokens<br/>(H'·W') × d"]
```

**EfficientNet** scales depth, width and input resolution together (*compound scaling*). B0 has about 5M parameters, small enough for a phone. Benchmarks planned against the same interface: `resnet50` (residual connections), `convnext_tiny` (CNN modernised with transformer design choices) and a ViT once data scale allows.

**Transfer learning:** pretrain on public produce-quality imagery, then fine-tune on pilot photos (`FEEDNetConfig(pretrained=True)` loads ImageNet weights).

## 2–3. Metadata encoder and cross-attention fusion

Metadata (food type, storage, \(\log(1+\text{kg})\), hours/24) becomes a few **query** tokens. Image regions become **keys** and **values**. The metadata decides *where in the image to look*:

\[
\operatorname{Attention}(Q, K, V) = \operatorname{softmax}\!\left(\frac{QK^{\top}}{\sqrt{d}}\right)V
\]

```mermaid
flowchart LR
    M["Metadata<br/>cooked rice, 5 h, room temp"] -- "Q: where should I look?" --> A(("softmax(QKᵀ/√d)"))
    R["Image regions"] -- "K, V" --> A
    A --> W["Weighted mix of region values"] --> F["Fused embedding"]
```

Concatenation only glues the two vectors together; cross-attention lets "5 hours at room temperature" steer attention to the edges and surface of the dish, where spoilage shows first. The attention map is returned (`FEEDNetOutput.attention`) so you can visualise it.

## 4. Concept bottleneck with a hard gate

Following Concept Bottleneck Models (Koh et al., ICML 2020), the network predicts **human-readable concepts** before the answer:

\[
x \;\rightarrow\; \hat c = g(x, m) \;\rightarrow\; \hat y = f(\hat c, m)
\]

```mermaid
flowchart LR
    X["Image + metadata"] --> C["Concepts<br/>mold_detected: 0.91<br/>spoilage_visible: 0.12"]
    V["Volunteer"] -. "override: not mould, it's charred crust" .-> C
    C --> G{"any unsafe concept ≥ 0.5?"}
    G -- yes --> BL["donation = 0<br/>feed = 0"]
    G -- no --> H["multi-label head"]
    BL --> O["Destination set"]
    H --> O
```

- **Interpretable:** you can always say *why* donation was blocked.
- **Hard gate:** blocked labels are multiplied by 0, so they cannot be outvoted (`FEEDNet.gate`).
- **Test-time intervention:** pass `concept_override` (values where a person corrected, `NaN` elsewhere) and the decision updates instantly.
- **No shortcut:** the label head sees only concepts plus explicit metadata, never raw image features.

## 5. Cost-sensitive loss

Total loss = concept BCE + \(\lambda\) × cost-sensitive label BCE (`feed.models.FEEDLoss`):

\[
\mathcal{L}_{\text{label}} = -\sum_k \Big[ w^{+}_k\, y_k \log \hat p_k + w^{-}_k\, (1 - y_k) \log (1 - \hat p_k) \Big]
\]

By default \(w^-_{\text{donation}} = 20\): wrongly saying "safe to donate" is penalised 20× more than other errors. The right weights are an open question for the mentorship period.

## 6. Conformal prediction

Raw sigmoid scores are often overconfident. `feed.conformal.MultiLabelConformal` wraps any model:

1. Hold out a calibration set.
2. Score each example by \(\max_{k \in y}(1 - \hat p_k)\): how unconvincing its least-convincing true label was.
3. Take the \(\lceil (n+1)(1-\alpha) \rceil / n\) quantile as \(\hat q\).
4. Predict \(\{k : 1 - \hat p_k \le \hat q\}\).

Then \(P(\text{true set} \subseteq \text{predicted set}) \ge 1 - \alpha\), assuming exchangeability. Uncertain items get bigger sets, which is a natural trigger for a human check.

## Minimal usage

```python
import torch
from feed.models import FEEDNet, FEEDNetConfig

model = FEEDNet(FEEDNetConfig(backbone="efficientnet_b0", pretrained=False)).eval()
out = model(
    images=torch.randn(1, 3, 224, 224),
    food_idx=torch.tensor([0]),            # cooked_meal
    storage_idx=torch.tensor([2]),         # ambient
    numeric=torch.tensor([[2.4, 0.1]]),    # log1p(kg), hours/24
    time_ok=torch.tensor([True]),          # from the arrival-time gate
)
out.concept_probs, out.label_probs, out.gate_mask
```

## Data plan

| Step | Detail |
|---|---|
| Pretraining | Public produce-quality imagery (e.g. avocado ripeness datasets) |
| Fine-tuning | In-app photos from pilot restaurants, hotels and households |
| Labels | Destination labels and safety concepts, from a food-safety checklist |
| Quality | A double-annotated subset to measure inter-annotator agreement (Cohen's κ) |
| Speed-up | A vision-language model may pre-label concepts; every label is human-verified |
| Priority | Prepared and mixed dishes, the main gap in existing datasets |
