#!/usr/bin/env python3
"""
Paper Search Pipeline — single entry point for all steps.

Usage examples:

  # Full pipeline (search → screen → report)
  python run_pipeline.py --strategy path/to/strategy.yaml

  # Search only
  python run_pipeline.py --strategy path/to/strategy.yaml --steps search

  # Screen + report using an existing search CSV
  python run_pipeline.py --strategy path/to/strategy.yaml --steps screen report \\
      --csv results/my_study_2026-05-16.csv

  # Re-parse saved raw JSON (no API calls) then regenerate report
  python run_pipeline.py --strategy path/to/strategy.yaml --steps screen report \\
      --csv results/my_study_2026-05-16.csv --reparse

Environment variables:
  NCBI_EMAIL        Required for the search step
  NCBI_API_KEY      Optional — raises PubMed rate limit from 3 to 10 req/s
  DEEPSEEK_API_KEY  Required for the screen step (unless --reparse)
"""

import argparse
import os
import sys
from pathlib import Path

# Paper_searching/ is the package root; engine/ is a sub-package.
# When this script is invoked directly, Python adds its directory to sys.path,
# so "from engine.X import Y" works without any installation step.
from engine.strategy import Strategy


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the paper search pipeline.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--strategy", required=True,
        help="Path to a strategy YAML file (absolute or relative to cwd)",
    )
    parser.add_argument(
        "--steps", nargs="+",
        choices=["search", "screen", "report"],
        default=["search", "screen", "report"],
        help="Steps to run in order (default: all three)",
    )
    parser.add_argument(
        "--csv",
        help=(
            "Existing CSV to use instead of running the search step. "
            "Can be a filename inside the strategy's results/ directory "
            "or an absolute path."
        ),
    )
    parser.add_argument(
        "--model", default="deepseek-v4-flash",
        help="DeepSeek model ID for the screen step (default: deepseek-v4-flash)",
    )
    parser.add_argument(
        "--batch-size", type=int, default=10,
        help="Papers per DeepSeek API call (default: 10)",
    )
    parser.add_argument(
        "--reparse", action="store_true",
        help="Re-parse saved raw JSON without calling the DeepSeek API",
    )
    parser.add_argument(
        "--email",
        help="NCBI-registered email for the search step (or set NCBI_EMAIL)",
    )
    parser.add_argument(
        "--api-key",
        help="NCBI API key for higher rate limits (or set NCBI_API_KEY)",
    )
    return parser.parse_args()


def resolve_csv(csv_arg: str, strategy: Strategy) -> Path:
    """Return an absolute Path for a --csv argument."""
    p = Path(csv_arg)
    if p.is_absolute():
        return p
    # Try relative to cwd first, then relative to the strategy's results dir
    if p.exists():
        return p.resolve()
    candidate = strategy.results_dir / csv_arg
    if candidate.exists():
        return candidate
    sys.exit(f"Error: CSV not found: {csv_arg}")


def main() -> None:
    args = parse_args()
    steps = args.steps  # ordered list as supplied by the user

    strategy = Strategy.load(args.strategy)
    print(f"Strategy : {strategy.name}")
    print(f"Base dir : {strategy.base_dir}")
    print(f"Steps    : {' → '.join(steps)}\n")

    csv_path: Path | None = None

    # If the user supplied an existing CSV, resolve it now
    if args.csv:
        csv_path = resolve_csv(args.csv, strategy)
        print(f"Using existing CSV: {csv_path}\n")

    # ------------------------------------------------------------------
    # Step 1 — Search PubMed
    # ------------------------------------------------------------------
    if "search" in steps:
        if csv_path is not None:
            print("Search step skipped — using supplied --csv.\n")
        else:
            email = args.email or os.environ.get("NCBI_EMAIL", "")
            if not email:
                sys.exit(
                    "Error: NCBI email required for the search step. "
                    "Use --email or set NCBI_EMAIL."
                )
            ncbi_api_key = args.api_key or os.environ.get("NCBI_API_KEY", "")
            from engine.search import run_search
            csv_path = run_search(strategy, email=email, api_key=ncbi_api_key)
            print()

    # ------------------------------------------------------------------
    # Step 2 — Screen with DeepSeek
    # ------------------------------------------------------------------
    if "screen" in steps:
        if csv_path is None:
            sys.exit(
                "Error: no CSV available for the screen step. "
                "Either include 'search' in --steps or pass --csv."
            )
        deepseek_key = os.environ.get("DEEPSEEK_API_KEY", "")
        if not deepseek_key and not args.reparse:
            sys.exit(
                "Error: DEEPSEEK_API_KEY not set. "
                "Set it or use --reparse to work from cached JSON."
            )
        from engine.screen import run_screen
        csv_path = run_screen(
            strategy,
            csv_path,
            model=args.model,
            batch_size=args.batch_size,
            reparse=args.reparse,
            api_key=deepseek_key,
        )
        print()

    # ------------------------------------------------------------------
    # Step 3 — Generate report
    # ------------------------------------------------------------------
    if "report" in steps:
        if csv_path is None:
            sys.exit(
                "Error: no CSV available for the report step. "
                "Either include 'screen' in --steps or pass --csv pointing to a screened file."
            )
        from engine.report import run_report
        run_report(strategy, csv_path)
        print()

    print("Done.")


if __name__ == "__main__":
    main()
