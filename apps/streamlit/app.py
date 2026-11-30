"""FEED prototype: Streamlit demo.

Run:  streamlit run apps/streamlit/app.py

Three tabs:
1. Route an item - photo + metadata -> safety gate -> valid destinations -> facility.
2. Simulate a district - exact solver vs. the capacity-and-distance rule.
3. Safety trade-off - the paper's detector-sensitivity results.

Privacy: uploaded photos are shown on screen only. They are kept in memory for this session
and are never saved or sent anywhere.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from feed import make_instance, predict_concepts
from feed.config import DEFAULT_CONFIG
from feed.pipeline import RouteRequest, demo_network, route_batch, route_item

st.set_page_config(page_title="FEED: surplus food routing", page_icon="🌱", layout="wide")

GREEN, AMBER, RED, GREY = "#2e7d32", "#f9a825", "#c62828", "#9e9e9e"
KIND_COLOUR = {"donation": "#1565c0", "feed": "#8d6e63", "compost": "#2e7d32", "biogas": "#6a1b9a"}
KIND_LABEL = {
    "donation": "Donation",
    "feed": "Animal feed",
    "compost": "Compost",
    "biogas": "Biogas",
}
FOOD_LABEL = {
    "cooked_meal": "Cooked meal",
    "bakery": "Bakery",
    "produce": "Produce",
    "meat_dairy": "Meat / dairy",
}
STORAGE_LABEL = {
    "hot_held": "Hot-held (above 60 °C)",
    "chilled": "Chilled (below 5 °C)",
    "ambient": "Room temperature",
}

st.markdown(
    """
    <style>
    .chip {display:inline-block;padding:6px 14px;margin:4px 6px 4px 0;border-radius:18px;font-weight:600;}
    .ok {background:#e8f5e9;color:#1b5e20;border:1.5px solid #2e7d32;}
    .no {background:#f5f5f5;color:#757575;border:1.5px solid #bdbdbd;text-decoration:line-through;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🌱 FEED")
st.caption(
    "Food-waste Evaluation via Explainable Destination-routing · prototype for the NeurIPS 2026 "
    "Tackling Climate Change with ML workshop. Synthetic demo district; not for real food-safety decisions."
)

tab_route, tab_sim, tab_trade = st.tabs(
    ["Route an item", "Simulate a district", "Safety trade-off"]
)


def district_map(
    facilities, item_xy=None, chosen_id=None, assignments=None, items=None
) -> go.Figure:
    fig = go.Figure()
    if items is not None:
        fac_by_id = {f.id: f for f in facilities}
        for it in items:
            f = fac_by_id.get((assignments or {}).get(it.id))
            if f:
                fig.add_trace(
                    go.Scatter(
                        x=[it.x, f.x],
                        y=[it.y, f.y],
                        mode="lines",
                        line=dict(color=KIND_COLOUR[f.kind], width=1),
                        opacity=0.35,
                        hoverinfo="skip",
                        showlegend=False,
                    )
                )
        landfill = [it for it in items if it.id not in (assignments or {})]
        fig.add_trace(
            go.Scatter(
                x=[i.x for i in items],
                y=[i.y for i in items],
                mode="markers",
                marker=dict(size=6, color=GREY),
                name="Surplus item",
            )
        )
        if landfill:
            fig.add_trace(
                go.Scatter(
                    x=[i.x for i in landfill],
                    y=[i.y for i in landfill],
                    mode="markers",
                    marker=dict(size=9, color=RED, symbol="x"),
                    name="Landfill",
                )
            )
    for kind in KIND_COLOUR:
        fs = [f for f in facilities if f.kind == kind]
        if fs:
            fig.add_trace(
                go.Scatter(
                    x=[f.x for f in fs],
                    y=[f.y for f in fs],
                    mode="markers+text",
                    text=[f.name for f in fs] if items is None else None,
                    textposition="top center",
                    marker=dict(
                        size=[22 if f.id == chosen_id else 14 for f in fs],
                        color=KIND_COLOUR[kind],
                        symbol="square",
                        line=dict(width=2, color="white"),
                    ),
                    name=KIND_LABEL[kind],
                )
            )
    if item_xy:
        if chosen_id is not None:
            f = next(f for f in facilities if f.id == chosen_id)
            fig.add_trace(
                go.Scatter(
                    x=[item_xy[0], f.x],
                    y=[item_xy[1], f.y],
                    mode="lines",
                    line=dict(color=GREEN, width=3, dash="dash"),
                    showlegend=False,
                )
            )
        fig.add_trace(
            go.Scatter(
                x=[item_xy[0]],
                y=[item_xy[1]],
                mode="markers+text",
                text=["Your food"],
                textposition="bottom right",
                marker=dict(size=16, color=AMBER, symbol="star"),
                name="Your food",
            )
        )
    fig.update_layout(
        height=430,
        margin=dict(l=10, r=10, t=10, b=10),
        plot_bgcolor="white",
        xaxis=dict(range=[-0.5, 10.5], title="km east", gridcolor="#eee"),
        yaxis=dict(range=[-0.5, 10.5], title="km north", gridcolor="#eee"),
        legend=dict(orientation="h", y=-0.15),
    )
    return fig


# ---------------------------------------------------------------- tab 1: route one item
with tab_route:
    left, right = st.columns([1, 1.35], gap="large")
    with left:
        st.subheader("1 · Capture")
        photo = st.file_uploader(
            "Photo of the surplus food (optional)", type=["jpg", "jpeg", "png"]
        )
        if photo:
            st.image(photo, caption="Kept in memory only, never saved", width="stretch")
        food = st.selectbox("Food type", list(FOOD_LABEL), format_func=FOOD_LABEL.get)
        storage = st.selectbox(
            "How has it been kept?", list(STORAGE_LABEL), format_func=STORAGE_LABEL.get, index=2
        )
        hours = st.slider("Hours since preparation", 0.0, 12.0, 2.5, 0.25)
        kg = st.number_input("Quantity (kg)", 0.5, 200.0, 10.0, 0.5)
        c1, c2 = st.columns(2)
        x = c1.slider("Location: km east", 0.0, 10.0, 4.0, 0.5)
        y = c2.slider("Location: km north", 0.0, 10.0, 4.0, 0.5)
        st.subheader("2 · Safety concepts")
        st.caption(
            "Prototype: a trained image model will fill these in. For now a person checks the food "
            "and can always override the model (concept-bottleneck intervention)."
        )
        mold = st.checkbox("Mould visible (`mold_detected`)")
        spoil = st.checkbox("Other visible spoilage (`spoilage_visible`)")

    res = route_item(
        RouteRequest(
            food,
            storage,
            hours,
            kg,
            x,
            y,
            {"mold_detected": float(mold), "spoilage_visible": float(spoil)},
        )
    )
    with right:
        st.subheader("3 · Valid destinations")
        chips = "".join(
            f"<span class='chip {'ok' if v else 'no'}'>{KIND_LABEL[k]}</span>"
            for k, v in res.destinations.items()
        )
        st.markdown(chips, unsafe_allow_html=True)
        for k, reasons in res.blocked_reasons.items():
            st.caption(f"**{KIND_LABEL[k]} blocked:** " + "; ".join(reasons))

        st.subheader("4 · Assigned facility")
        if res.chosen:
            c = res.chosen
            st.success(
                f"**{c.name}** · {KIND_LABEL[c.kind]} · {c.road_km:.1f} km by road, "
                f"about {c.transit_h * 60:.0f} min"
            )
        else:
            st.error("No valid facility with capacity: this item would go to landfill.")
        st.plotly_chart(
            district_map(demo_network(), (x, y), res.chosen.facility_id if res.chosen else None),
            width="stretch",
        )

        st.subheader("Time budget at each shelter")
        st.caption(
            f"Already {res.hours_out_at_pickup:.2f} h out of temperature control at pickup. "
            f"Limit: {DEFAULT_CONFIG.danger_limit_h:g} h at serving (2-hour/4-hour rule)."
        )
        rows = []
        for o in res.options:
            if o.kind != "donation":
                continue
            rows.append(
                {
                    "Shelter": o.name,
                    "Already out": res.hours_out_at_pickup,
                    "Pickup": DEFAULT_CONFIG.pickup_h,
                    "Transit": o.transit_h,
                    "Serving buffer": DEFAULT_CONFIG.serve_buffer_h,
                }
            )
        df = pd.DataFrame(rows)
        fig = go.Figure()
        for col, colour in zip(
            ["Already out", "Pickup", "Transit", "Serving buffer"],
            ["#1e88e5", "#fb8c00", "#43a047", "#283593"],
            strict=True,
        ):
            fig.add_trace(
                go.Bar(y=df["Shelter"], x=df[col], name=col, orientation="h", marker_color=colour)
            )
        fig.add_vline(
            x=DEFAULT_CONFIG.danger_limit_h,
            line_dash="dash",
            line_color=RED,
            annotation_text="4 h limit",
            annotation_position="top",
        )
        fig.update_layout(
            barmode="stack",
            height=230,
            margin=dict(l=10, r=10, t=30, b=10),
            xaxis_title="hours out of temperature control",
            plot_bgcolor="white",
            legend=dict(orientation="h", y=-0.4),
        )
        st.plotly_chart(fig, width="stretch")

        with st.expander("All facilities and gate decisions"):
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Facility": o.name,
                            "Type": KIND_LABEL[o.kind],
                            "Road km": o.road_km,
                            "Allowed": "yes" if o.allowed else "no",
                            "Value": o.value,
                            "Why not": "; ".join(o.reasons),
                        }
                        for o in res.options
                    ]
                ),
                hide_index=True,
                width="stretch",
            )

# ---------------------------------------------------------------- tab 2: simulate a district
with tab_sim:
    st.subheader("Route a whole district at once")
    st.caption(
        "Items compete for nearby shelter capacity, so Stage 2 assigns them together. "
        "Exact solver: SCIP via OR-Tools. Baseline: the capacity-and-distance rule."
    )
    c1, c2, c3, c4 = st.columns(4)
    n = c1.slider("Surplus items", 10, 200, 50, 10)
    seed = c2.number_input("Random seed", 0, 999, 0)
    rec = c3.slider("Detector recall", 0.80, 1.00, 0.95, 0.01)
    far = c4.slider("False-alarm rate", 0.00, 0.20, 0.05, 0.01)
    if st.button("Run simulation", type="primary"):
        items, fac = make_instance(n, int(seed))
        predict_concepts(items, rec, far, int(seed))
        with st.spinner("Solving..."):
            out = route_batch(items, fac)
        total = sum(i.kg for i in items)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Solver status", out["status"], f"{out['runtime_s']:.2f} s")
        m2.metric(
            "Kept out of landfill",
            f"{100 * (1 - out['kg_by_destination']['landfill'] / total):.1f}%",
        )
        m3.metric(
            "Rule shortfall vs exact",
            f"{100 * (out['value'] - out['greedy_value']) / out['value']:.1f}%",
        )
        m4.metric("Unsafe donated kg", f"{out['unsafe_kg']:.1f}")
        st.plotly_chart(district_map(fac, assignments=out["assign"], items=items), width="stretch")
        kinds = ["donation", "feed", "compost", "biogas", "landfill"]
        comp = go.Figure(
            [
                go.Bar(
                    name="Exact solver",
                    x=kinds,
                    y=[out["kg_by_destination"][k] for k in kinds],
                    marker_color=GREEN,
                ),
                go.Bar(
                    name="Capacity-and-distance rule",
                    x=kinds,
                    y=[out["greedy_kg_by_destination"][k] for k in kinds],
                    marker_color=GREY,
                ),
            ]
        )
        comp.update_layout(
            barmode="group",
            height=320,
            yaxis_title="kg",
            plot_bgcolor="white",
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(comp, width="stretch")

# ---------------------------------------------------------------- tab 3: safety trade-off
with tab_trade:
    st.subheader("Catching spoilage costs some good donations")
    st.caption(
        "Paper results: ample shelter capacity, 50 items, 10 seeds. Reproduce with `feed reproduce`."
    )
    df = pd.DataFrame(
        {
            "Detector (recall / false alarms)": [
                "1.00 / 0.00",
                "0.99 / 0.10",
                "0.95 / 0.05",
                "0.90 / 0.02",
            ],
            "Unsafe donated mass (%)": [0.0, 0.37, 1.16, 2.21],
            "Donations forgone (% of surplus)": [0.0, 9.8, 5.0, 0.1],
        }
    )
    fig = go.Figure()
    fig.add_trace(
        go.Bar(x=df.iloc[:, 0], y=df.iloc[:, 1], name="Unsafe donated mass (%)", marker_color=RED)
    )
    fig.add_trace(
        go.Bar(
            x=df.iloc[:, 0],
            y=df.iloc[:, 2],
            name="Donations forgone (% of surplus)",
            marker_color=GREY,
        )
    )
    fig.update_layout(
        barmode="group", height=360, plot_bgcolor="white", margin=dict(l=10, r=10, t=10, b=10)
    )
    st.plotly_chart(fig, width="stretch")
    st.markdown(
        "- Raising recall from 0.95 to 0.99 cuts unsafe donated mass from **1.16% to 0.37%**, "
        "but doubles forgone donations from **5% to 10%**.\n"
        "- When shelter capacity is the bottleneck, false alarms cost almost nothing (≤ 0.1% value), "
        "because other safe food fills the space.\n"
        "- This is why FEED reports **precision at a fixed high recall** and keeps a **human check at handover**."
    )
