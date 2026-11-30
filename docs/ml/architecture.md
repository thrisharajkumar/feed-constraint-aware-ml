# Architecture

Stage 1 encodes the image and metadata, predicts interpretable safety concepts, gates them with a time-temperature check at projected arrival, and outputs a multi-label set of valid destinations. Stage 2 assigns each item to a specific real-world endpoint.

```mermaid
flowchart TB
    subgraph S1["Stage 1 · on the phone"]
        direction TB
        IMG["Food photo"] --> VE["Vision encoder<br/>EfficientNet B0–B4"]
        META["Metadata<br/>food type · quantity · time · storage"] --> ME["Metadata encoder"]
        VE -- "image tokens (K, V)" --> CA["Cross-attention fusion"]
        ME -- "queries (Q)" --> CA
        CA --> CP["Concept prediction<br/>mold_detected · spoilage_visible"]
        VOL["Volunteer at handover"] -. "test-time correction" .-> CP
        CP --> HG{"Hard gate<br/>unsafe concept?"}
        HG --> ML["Multi-label head<br/>donation · feed · compost · biogas"]
        ME --> ML
    end
    subgraph S2["Stage 2 · on the server"]
        direction TB
        TT{"Time-temperature gate<br/>≤ 4 h at serving?"} --> AS["Facility assignment<br/>SCIP now · learned routing later"]
    end
    ML --> TT
    AS -. "transit time to each facility" .-> TT
    AS --> N["NGO / shelter"]
    AS --> F["Livestock farm"]
    AS --> C["Compost → fertiliser"]
    AS --> B["Digester → bio-CNG"]
    classDef gate fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    class HG,TT gate;
```

## One request, end to end

```mermaid
sequenceDiagram
    autonumber
    actor D as Donor
    participant P as Phone app
    participant M as FEEDNet (on device)
    participant A as FEED API
    participant S as Stage 2 solver
    D->>P: Photo + food type, storage, time, kg
    P->>M: image + metadata
    M-->>P: concept probabilities + valid destination types
    D->>P: (optional) correct a concept
    P->>A: metadata + concepts (no photo)
    A->>A: arrival-time gate for every facility
    A->>S: valid (item, facility) pairs + capacities
    S-->>A: assignment
    A-->>P: facility + reasons for every blocked option
    P-->>D: "Send it to Shelter A · 9 min"
```

!!! note "Privacy by design"
    The photo is processed on the phone and cropped to the food. Only metadata and concept answers reach the server.

## Why the gate straddles both stages

Donation validity depends on transit time, and transit time depends on which facility Stage 2 picks. So the visual part of the gate runs in Stage 1, while the time-temperature part is resolved **per (item, facility) pair** inside Stage 2. In code, `feed.gate.valid_pairs` produces exactly the set of pairs the solver is allowed to use.

## Code map

| Diagram box | Code |
|---|---|
| Vision encoder | `feed.models.feednet.VisionEncoder` |
| Metadata encoder | `feed.models.feednet.MetadataEncoder` |
| Cross-attention fusion | `feed.models.feednet.CrossAttentionFusion` |
| Concept prediction + hard gate + multi-label head | `feed.models.feednet.FEEDNet` |
| Time-temperature gate | `feed.gate.check_pair`, `feed.gate.valid_pairs` |
| Facility assignment | `feed.assignment.solve_mip` (exact), `solve_greedy` (baseline) |
| One request through the whole system | `feed.pipeline.route_item` |
