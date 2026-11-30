"""The paper's feasibility study, as reusable functions.

* :func:`run_scaling` - Table 1: exact solver vs. capacity-and-distance rule.
* :func:`run_gate_ablation` - pickup-time visual check vs. full arrival-time gate.
* :func:`run_detector_sensitivity` - concept-detector recall/false-alarm trade-off.

Each function returns plain dict rows (one per seed), ready for JSONL or pandas.
"""

from __future__ import annotations

import statistics as st
from collections.abc import Iterable, Sequence
from dataclasses import replace

from feed.assignment import evaluate, solve_greedy, solve_mip
from feed.config import DEFAULT_CONFIG, SimConfig
from feed.gate import valid_pairs
from feed.simulation import make_instance, predict_concepts

PAPER_DETECTORS: tuple[tuple[float, float], ...] = (
    (1.0, 0.0),
    (0.99, 0.10),
    (0.95, 0.05),
    (0.90, 0.02),
)


def run_scaling(
    n: int,
    seeds: Iterable[int],
    time_limit_s: float = 20.0,
    cfg: SimConfig = DEFAULT_CONFIG,
) -> list[dict]:
    """Stage 2 scaling on one instance size. Detector fixed at recall 0.95 / false alarms 0.05."""
    rows = []
    for sd in seeds:
        items, fac = make_instance(n, sd, cfg)
        predict_concepts(items, 0.95, 0.05, sd)
        pairs = valid_pairs(items, fac, cfg)
        ex = solve_mip(items, fac, pairs, cfg, time_limit_s)
        gr = solve_greedy(items, fac, pairs, cfg)
        e, g = (
            evaluate(items, fac, pairs, ex.assign, cfg),
            evaluate(items, fac, pairs, gr.assign, cfg),
        )
        total = sum(i.kg for i in items)
        rows.append(
            dict(
                exp="scaling",
                n=n,
                seed=sd,
                n_fac=len(fac),
                n_vars=len(pairs),
                status=ex.status,
                rt=ex.runtime_s,
                rt_greedy=gr.runtime_s,
                gap_bound=(ex.bound - e.value) / abs(ex.bound),
                greedy_gap=(e.value - g.value) / e.value,
                don=e.kg_by_destination["donation"] / total,
                don_g=g.kg_by_destination["donation"] / total,
                land=e.kg_by_destination["landfill"] / total,
                land_g=g.kg_by_destination["landfill"] / total,
            )
        )
    return rows


def run_gate_ablation(
    n: int = 50,
    seeds: Iterable[int] = range(10),
    time_limit_s: float = 10.0,
    cfg: SimConfig = DEFAULT_CONFIG,
) -> list[dict]:
    """Perfect detector; compare a pickup-time visual check with the full arrival-time gate."""
    rows = []
    for sd in seeds:
        items, fac = make_instance(n, sd, cfg)
        predict_concepts(items, 1.0, 0.0, sd)
        total = sum(i.kg for i in items)
        naive = valid_pairs(items, fac, cfg, mode="pickup")
        en = evaluate(
            items, fac, naive, solve_mip(items, fac, naive, cfg, time_limit_s).assign, cfg
        )
        full = valid_pairs(items, fac, cfg, mode="arrival")
        ef = evaluate(items, fac, full, solve_mip(items, fac, full, cfg, time_limit_s).assign, cfg)
        rows.append(
            dict(
                exp="gate_ablation",
                n=n,
                seed=sd,
                unsafe_naive=en.unsafe_kg / en.kg_by_destination["donation"],
                unsafe_full=ef.unsafe_kg / max(ef.kg_by_destination["donation"], 1e-9),
                don_naive=en.kg_by_destination["donation"] / total,
                don_full=ef.kg_by_destination["donation"] / total,
            )
        )
    return rows


def run_detector_sensitivity(
    detectors: Sequence[tuple[float, float]] = PAPER_DETECTORS,
    n: int = 50,
    seeds: Iterable[int] = range(10),
    time_limit_s: float = 10.0,
    donation_capacity_share: float = 1.0,
    cfg: SimConfig = DEFAULT_CONFIG,
) -> list[dict]:
    """Detector recall / false-alarm trade-off against an oracle (perfect) detector.

    ``donation_capacity_share=1.0`` is the paper's "ample shelter capacity" setting;
    ``0.35`` is the binding-capacity setting.
    """
    cfg = replace(cfg, donation_capacity_share=donation_capacity_share)
    seeds = list(seeds)
    rows = []
    for rec, far in detectors:
        for sd in seeds:
            items, fac = make_instance(n, sd, cfg)
            orc = valid_pairs(items, fac, cfg, use_pred=False)
            eo = evaluate(
                items, fac, orc, solve_mip(items, fac, orc, cfg, time_limit_s).assign, cfg
            )
            predict_concepts(items, rec, far, sd)
            p = valid_pairs(items, fac, cfg)
            a = solve_mip(items, fac, p, cfg, time_limit_s).assign
            ev = evaluate(items, fac, {**orc, **p}, a, cfg)
            total = sum(i.kg for i in items)
            rows.append(
                dict(
                    exp="sensitivity",
                    n=n,
                    seed=sd,
                    recall=rec,
                    false_alarm=far,
                    capacity_share=donation_capacity_share,
                    unsafe=ev.unsafe_kg / max(ev.kg_by_destination["donation"], 1e-9),
                    value_loss=(eo.value - ev.value) / eo.value,
                    donation_forgone=(
                        eo.kg_by_destination["donation"] - ev.kg_by_destination["donation"]
                    )
                    / total,
                )
            )
    return rows


# ----------------------------------------------------------------------------- summaries


def _mean(rows: list[dict], key: str) -> float:
    return st.mean(r[key] for r in rows)


def summarize_scaling(rows: list[dict]) -> str:
    out = [
        "| Items | Facilities | Solver time (mean) | Proven optimal | Gap to proven bound (max) | Rule shortfall (mean) |",
        "|---|---|---|---|---|---|",
    ]
    for n in sorted({r["n"] for r in rows}):
        g = [r for r in rows if r["n"] == n]
        opt = sum(r["status"] == "OPTIMAL" for r in g)
        out.append(
            f"| {n} | {_mean(g, 'n_fac'):.0f} | {_mean(g, 'rt'):.1f} s | {opt}/{len(g)} | "
            f"{100 * max(r['gap_bound'] for r in g):.2f}% | {100 * _mean(g, 'greedy_gap'):.1f}% |"
        )
    return "\n".join(out)


def summarize_gate(rows: list[dict]) -> str:
    naive = [100 * r["unsafe_naive"] for r in rows]
    full = [100 * r["unsafe_full"] for r in rows]
    return (
        "| Gate | Unsafe share of donated kg (mean) | Worst instance |\n|---|---|---|\n"
        f"| Pickup-time visual check | {st.mean(naive):.1f}% | {max(naive):.1f}% |\n"
        f"| Full arrival-time gate | {st.mean(full):.1f}% | {max(full):.1f}% |"
    )


def summarize_sensitivity(rows: list[dict]) -> str:
    out = [
        "| Recall / false alarm | Unsafe donated mass | Donations forgone (% of surplus) | Value loss |",
        "|---|---|---|---|",
    ]
    for rec, far in dict.fromkeys((r["recall"], r["false_alarm"]) for r in rows):
        g = [r for r in rows if r["recall"] == rec and r["false_alarm"] == far]
        out.append(
            f"| {rec:.2f} / {far:.2f} | {100 * _mean(g, 'unsafe'):.2f}% | "
            f"{100 * _mean(g, 'donation_forgone'):.1f}% | {100 * _mean(g, 'value_loss'):.2f}% |"
        )
    return "\n".join(out)
