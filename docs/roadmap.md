# Roadmap

FEED moves from a workshop proposal, to a single-district pilot, to a learned city-scale system. Each phase produces what the next one needs.

```mermaid
flowchart LR
    P0["**Now: proposal** ✅<br/>architecture · simulated pilot<br/>NeurIPS 2026 workshop<br/>this repo + apps"]
    P1["**Data + Stage 1**<br/>collect dish photos<br/>annotate concepts<br/>benchmark encoders"]
    P2["**District pilot**<br/>anchor partners<br/>exact-solver routing<br/>measure CO₂e avoided"]
    P3["**City scale**<br/>learned routing (NCO)<br/>learned spoilage<br/>new regions"]
    P0 --> P1 --> P2 --> P3
    classDef done fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    class P0 done;
```

## Committed in the paper

- [ ] Collect and annotate in-app images of prepared and mixed dishes.
- [ ] Train FEEDNet; benchmark EfficientNet B0–B4 against ResNet-50, ConvNeXt, and a ViT if data allows.
- [ ] Calibrate with conformal prediction; report precision at fixed high recall.
- [ ] Learn item-specific degradation from logged pilot outcomes, never less conservative than the 2-hour/4-hour rule.
- [ ] Run a single-district pilot with anchor partners: restaurants, hotels, an NGO, and a compost or biogas site.
- [ ] Learned routing for continuous arrivals, multi-stop collection and uncertain travel; compare construction (Kool) and deconstruction (NDS) decoders on asymmetric travel matrices (RRNCO); benchmark against SCIP and the greedy rule.
- [ ] Settle the safety-aware metrics and their weights with mentors.

## Where it can grow next

- Temperature loggers at large donors, so the gate uses measured rather than estimated history.
- Prevention: logged data shows which dishes are over-produced, the top tier of the EPA scale.
- Verified avoided-emissions reporting for ESG or carbon credits.
- An open, anonymised prepared-food condition dataset.
- Domain adaptation to new cuisines, climates and regulations.
- Partnership with municipal programmes, such as Swachh Bharat Mission 2.0 and India's SATAT compressed-biogas scheme, as a feedstock supplier.

## Open questions for mentorship

1. Which safety-aware metrics, with what weighting?
2. How best to collect and annotate prepared and mixed dishes?
3. When does learned routing truly beat the exact solver in the dynamic, city-scale setting?
4. How to learn item-specific degradation safely, and who are the right anchor partners?
