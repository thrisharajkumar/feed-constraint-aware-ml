# The safety gate at projected arrival

Donation is allowed only if the food **looks** safe **and** its total time out of temperature control, counted up to serving at *that specific* shelter, stays within the 2-hour/4-hour rule. Implementation: `feed.gate`.

## Why a photo is not enough

The most dangerous hazards are invisible: bacteria such as *Bacillus cereus* in rice can multiply with no visible change. A photo can **rule food out**, but it can never **certify it safe**. So the gate pairs a visual concept check with a time-temperature check.

## The rule

Under the 2-hour/4-hour rule (Food Standards Australia New Zealand), ready-to-eat potentially hazardous food held between 5 °C and 60 °C may be used or refrigerated within 2 h, must be used within 2–4 h, and must be discarded after 4 h. Time before receipt, **including delivery**, counts.

For item \(i\) and candidate shelter \(j\):

\[
\text{donate}_{ij} \iff \neg\,\text{unsafe concept}_i \;\wedge\; \big(t^{\text{out}}_i + t^{\text{pickup}} + t^{\text{transit}}_{ij} + t^{\text{buffer}} \le 4\,\text{h}\big)
\]

```mermaid
flowchart TD
    S(["Item i, shelter j"]) --> V{"Unsafe concept<br/>flagged?"}
    V -- yes --> X1["❌ Blocked<br/>visible spoilage"]
    V -- no --> T["t_out = hours since prep if ambient,<br/>else 0 (chilled / hot-held)"]
    T --> SUM["total = t_out + 0.25 pickup<br/>+ transit to j + 0.5 serving buffer"]
    SUM --> L{"total ≤ 4 h?"}
    L -- no --> X2["❌ Blocked<br/>time limit at j"]
    L -- yes --> OK["✅ Donation to j allowed"]
    classDef ok fill:#e8f5e9,stroke:#2e7d32;
    classDef bad fill:#fdecea,stroke:#c62828;
    class OK ok;
    class X1,X2 bad;
```

## Worked example

Food already 2.5 h out of control; 20 km/h, road detour 1.3.

| Shelter | Transit | Total at serving | Decision |
|---|---|---|---|
| 6 km away | 6 × 1.3 / 20 = 0.39 h | 2.5 + 0.25 + 0.39 + 0.5 = **3.64 h** | Allowed |
| 15 km away | 15 × 1.3 / 20 = 0.98 h | 2.5 + 0.25 + 0.98 + 0.5 = **4.23 h** | Blocked |

A pickup-time check would allow both, since only 2.5 h have passed at pickup. `tests/test_gate.py` encodes exactly this example.

```python
from feed import Item, Facility, check_pair

rice = Item(0, 0, 0, "restaurant", 10, "cooked_meal", "ambient", elapsed_h=2.5)
check_pair(rice, Facility(0, "donation", 6, 0, 100)).allowed    # True  (3.64 h)
check_pair(rice, Facility(1, "donation", 15, 0, 100))            # allowed=False, reasons=[...4.23 h...]
```

## The other destinations

| Destination | Rule in this prototype |
|---|---|
| Animal feed | Unspoiled, plant-based items only; switch off where banned (`SimConfig(feed_allowed=False)`, e.g. EU Regulation 1069/2009) |
| Compost | Accepts all organics |
| Anaerobic digestion | Accepts all organics |

## Design guarantees

- The gate can only **block** donation; it never forces food into it.
- It starts conservative: transport is treated as uncontrolled for every storage mode.
- Later, item-specific degradation is to be **learned** from pilot outcomes, never less conservative than this rule.
- A human check at NGO handover is the final layer.
