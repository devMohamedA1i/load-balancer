"""CLI for net-load-balancer."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import LoadBalancer


def build_parser():
    p = argparse.ArgumentParser(
        prog="net-load-balancer", description="Demo load-balancer strategies."
    )
    p.add_argument(
        "--strategy",
        default="round_robin",
        choices=["round_robin", "least_connections", "ewma", "weighted_random"],
    )
    p.add_argument("--upstreams", default="web-1,web-2,web-3")
    p.add_argument("--picks", type=int, default=6)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    balancer = LoadBalancer(strategy=args.strategy)
    upstreams = [u.strip() for u in args.upstreams.split(",") if u.strip()]
    picks = [balancer.choose(upstreams) for _ in range(args.picks)]
    result = {"strategy": args.strategy, "picks": picks, "stats": balancer.stats()}
    print(json.dumps(result, indent=2) if args.json else " -> ".join(picks))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
