"""Command-line interface: ``feed --help``."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from feed import experiments as ex
from feed.pipeline import RouteRequest, route_item


def _reproduce(args: argparse.Namespace) -> None:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    if args.quick:
        sizes, big, seeds, big_seeds = [10, 50], [], range(3), []
    else:
        sizes, big, seeds, big_seeds = [10, 25, 50, 100], [1000], range(5), range(3)
    scaling = []
    for n in sizes:
        print(f"scaling: n={n}", flush=True)
        scaling += ex.run_scaling(n, seeds, time_limit_s=20)
    for n in big:
        print(f"scaling: n={n} (30 s limit per seed)", flush=True)
        scaling += ex.run_scaling(n, big_seeds, time_limit_s=30)
    print("gate ablation", flush=True)
    gate = ex.run_gate_ablation(seeds=range(3) if args.quick else range(10))
    print("detector sensitivity", flush=True)
    sens = ex.run_detector_sensitivity(seeds=range(3) if args.quick else range(10))
    rows = scaling + gate + sens
    (out / "results.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    report = (
        "# FEED feasibility study: reproduced results\n\n"
        f"Mode: {'quick' if args.quick else 'full (paper settings)'}; "
        f"run time {time.perf_counter() - t0:.0f} s.\n\n"
        "## Stage 2 scaling (Table 1)\n\n" + ex.summarize_scaling(scaling) + "\n\n"
        "## Arrival-time gate ablation (perfect detector, 50 items)\n\n"
        + ex.summarize_gate(gate)
        + "\n\n"
        "## Detector sensitivity (ample shelter capacity, 50 items)\n\n"
        + ex.summarize_sensitivity(sens)
        + "\n"
    )
    (out / "summary.md").write_text(report)
    print(report)


def _route(args: argparse.Namespace) -> None:
    req = RouteRequest(
        args.food,
        args.storage,
        args.hours,
        args.kg,
        args.x,
        args.y,
        {"mold_detected": float(args.mold), "spoilage_visible": float(args.spoilage)},
    )
    res = route_item(req)
    print(json.dumps(res.to_dict(), indent=2))


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="feed", description="FEED surplus-food routing toolkit")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("reproduce", help="re-run the paper's feasibility study")
    r.add_argument("--quick", action="store_true", help="small run (about a minute)")
    r.add_argument("--out", default="results", help="output folder")
    r.set_defaults(func=_reproduce)

    q = sub.add_parser("route", help="route one item through the demo district")
    q.add_argument(
        "--food", default="cooked_meal", choices=["cooked_meal", "bakery", "produce", "meat_dairy"]
    )
    q.add_argument("--storage", default="ambient", choices=["hot_held", "chilled", "ambient"])
    q.add_argument("--hours", type=float, default=2.5, help="hours since preparation")
    q.add_argument("--kg", type=float, default=10.0)
    q.add_argument("--x", type=float, default=4.0, help="km east in the district")
    q.add_argument("--y", type=float, default=4.0, help="km north in the district")
    q.add_argument("--mold", action="store_true", help="volunteer saw mould")
    q.add_argument("--spoilage", action="store_true", help="volunteer saw spoilage")
    q.set_defaults(func=_route)

    args = p.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
