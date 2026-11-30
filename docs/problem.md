# The problem

Food loss and waste cause **8–10% of global greenhouse-gas emissions**, about five times aviation, while **783 million people face hunger**. Most of the climate damage happens when food rots in landfill without oxygen and releases methane.

```mermaid
flowchart LR
    S["Surplus food<br/>restaurants · hotels · households"]
    S --> L["Landfill or open dump<br/>buried, no oxygen"] --> AD["Anaerobic decay"] --> M["Methane escapes<br/>~80× CO₂ over 20 years"]
    S --> F["FEED decides<br/>safety-gated destinations"] --> U["Useful endpoint<br/>shelter · farm · compost · digester"] --> OK["Methane avoided<br/>or captured as bio-CNG"]
    classDef bad fill:#fdecea,stroke:#c62828;
    classDef good fill:#e8f5e9,stroke:#2e7d32;
    class M bad;
    class OK good;
```

## Key numbers

| Number | Meaning | Source |
|---|---|---|
| 8–10% | Food loss and waste share of global GHG emissions | UNEP Food Waste Index 2024; WRAP |
| 1.05 billion t | Food wasted in 2022 | UNEP 2024 |
| 783 million | People facing hunger | UNEP 2024 |
| 27–30× / ~80× | Methane warming vs CO₂ over 100 / 20 years | IPCC AR6 WG1 |
| 50–55% | Organic share of Indian municipal solid waste | Regional reporting, 2025 |
| > 400 t CH₄/h | Recorded landfill plume events, including Delhi's Ghazipur | Maasakkers et al. 2022; Carbon Mapper 2026 |
| ~40 of 5,000 | Compressed-biogas plants operating vs target (2022 review) | PRS India, SATAT review |

## Where FEED fits

Existing surplus-food platforms match donors to *one* destination, usually a charity, and fall back to landfill when that match fails. Computer vision on food condition stops at *state estimation* ("this is ripe") without recommending an action. Methane recovery works *after* burial. FEED makes the upstream decision: before food is buried, which destination captures the most value, safely?

See [Paper references](references.md) for every source.
