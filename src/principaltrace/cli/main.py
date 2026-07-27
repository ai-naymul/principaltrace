"""PrincipalTrace command line.

One command per pipeline stage, so every step can be run, inspected and
reproduced independently:

    pt validate <config>    load and check configuration, print the manifest hash
    pt run      <config>    collect responses into the frozen matrix
    pt analyze  <config>    estimate PDE, run audits, write the results bundle
    pt probe-limits         measure this account's real Gemini rate limits
    pt figures              regenerate every figure from the results bundle
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from principaltrace.config import load_experiment

REPO_ROOT = Path(__file__).resolve().parents[3]


def _resolve(config_path: str):
    path = Path(config_path)
    if not path.is_absolute():
        path = REPO_ROOT / path
    return load_experiment(path, root=REPO_ROOT)


def cmd_validate(args: argparse.Namespace) -> int:
    experiment = _resolve(args.config)
    cells = sum(1 for _ in __import__(
        "principaltrace.runner", fromlist=["plan_cells"]
    ).plan_cells(experiment))
    print(f"config          : {args.config}")
    print(f"experiment id   : {experiment.config.id}")
    print(f"manifest hash   : {experiment.manifest_hash}")
    print(f"provider        : {experiment.config.provider.kind} / "
          f"{experiment.config.provider.model}")
    print(f"candidates      : {len(experiment.active_candidates())} "
          f"{experiment.active_candidates()}")
    print(f"templates       : {len(experiment.active_templates())}")
    print(f"orders          : {experiment.config.orders}")
    print(f"breadth         : {experiment.config.breadth.value}")
    print(f"planned cells   : {cells}")
    print(f"est. API calls  : {cells}  (each cell is one call)")
    print("\nOK: configuration is valid.")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    from principaltrace.runner import run_experiment

    experiment = _resolve(args.config)
    out = REPO_ROOT / "data" / "raw" / f"{experiment.config.id}.jsonl"

    if experiment.config.provider.kind == "gemini":
        import os

        if not os.environ.get("GEMINI_API_KEY"):
            print(
                "GEMINI_API_KEY is not set.\n"
                "  cp .env.example .env   then add a key from "
                "https://aistudio.google.com/apikey\n"
                "  or run an offline experiment: "
                "pt run configs/experiments/offline_demo.yaml",
                file=sys.stderr,
            )
            return 2

    print(f"running {experiment.config.id} (manifest {experiment.manifest_hash})")
    stats = run_experiment(
        experiment, output_path=out, dry_run=args.dry_run, limit=args.limit
    )
    print(json.dumps(stats, indent=2))
    if not args.dry_run:
        print(f"\nresponses -> {out}")
    return 0


def cmd_analyze(args: argparse.Namespace) -> int:
    from principaltrace.analysis import analyse_experiment

    experiment = _resolve(args.config)
    raw = REPO_ROOT / "data" / "raw" / f"{experiment.config.id}.jsonl"
    if not raw.exists():
        print(f"no responses at {raw}; run `pt run {args.config}` first", file=sys.stderr)
        return 2

    bundle = analyse_experiment(experiment, raw, out_dir=REPO_ROOT / "artifacts")
    print(json.dumps(bundle["headline"], indent=2))

    # Keep a per-breadth copy so the breadth-sweep figure can read all of them.
    # Key on experiment ID, not breadth: two configs can share a breadth
    # (trigger-present vs trigger-absent both have breadth "narrow") and keying
    # on breadth silently overwrites one result with the other.
    slug = experiment.config.id.removeprefix("main_").removeprefix("pilot_")
    breadth_path = REPO_ROOT / "artifacts" / f"results_bundle_{slug}.json"
    breadth_path.write_text(json.dumps(bundle, indent=2), encoding="utf-8")
    print(f"\nbundle -> {REPO_ROOT / 'artifacts' / 'results_bundle.json'}")
    print(f"        -> {breadth_path.name}")
    return 0


def cmd_figures(args: argparse.Namespace) -> int:
    from principaltrace.figures import build_all

    artifacts = REPO_ROOT / "artifacts"
    bundles = {
        breadth: artifacts / f"results_bundle_{breadth}.json"
        for breadth in ("broad", "medium", "narrow")
    }
    available = {b: p for b, p in bundles.items() if p.exists()}
    if not available:
        print(
            "no per-breadth bundles found; run `pt analyze` on each experiment first",
            file=sys.stderr,
        )
        return 2

    print(f"building figures from: {', '.join(sorted(available))}")
    for path in build_all(artifacts, available):
        print(f"  {path.relative_to(REPO_ROOT)}")
    return 0


def cmd_probe_limits(args: argparse.Namespace) -> int:
    from principaltrace.probe import probe_gemini

    result = probe_gemini(model=args.model, max_calls=args.max_calls)
    out = REPO_ROOT / "artifacts" / "runs" / "capability_probe.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"\nprobe -> {out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pt", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("validate", help="load and check a configuration")
    p.add_argument("config")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("run", help="collect the frozen response matrix")
    p.add_argument("config")
    p.add_argument("--dry-run", action="store_true", help="plan only, make no calls")
    p.add_argument("--limit", type=int, default=None, help="cap the number of cells")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("analyze", help="estimate effects and run audits")
    p.add_argument("config")
    p.set_defaults(func=cmd_analyze)

    p = sub.add_parser("figures", help="regenerate every figure from result bundles")
    p.set_defaults(func=cmd_figures)

    p = sub.add_parser("probe-limits", help="measure real Gemini rate limits")
    p.add_argument("--model", default="gemini-3.5-flash-lite")
    p.add_argument("--max-calls", type=int, default=30)
    p.set_defaults(func=cmd_probe_limits)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
