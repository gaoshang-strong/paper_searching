# Usage:
#   python get_impact_factors.py                   # reads all CSVs in results/
#   python get_impact_factors.py --csv foo.csv     # specific file(s) in results/
#   python get_impact_factors.py --refetch-empty   # retry journals that previously had no match
#   python get_impact_factors.py --email you@x.com
#
# Output: impact_factors.csv  (skips journals already present — safe to re-run)
#
# Also importable:
#   from get_impact_factors import fetch_and_cache
#   if_map = fetch_and_cache({"Nature", "Science"}, email="you@x.com")

import argparse
import os
import re
import time
from pathlib import Path

import pandas as pd
import requests

OPENALEX_API = "https://api.openalex.org/sources"
RESULTS_DIR = "results"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CACHE = os.path.join(SCRIPT_DIR, "impact_factors.csv")


def _clean_journal_name(name: str) -> str:
    """Shorten verbose PubMed journal names for better OpenAlex matching.

    PubMed stores names like:
      "Annals of oncology : official journal of the European Society..."
      "Advanced materials (Deerfield Beach, Fla.)"
      "Biomedicine & pharmacotherapy = Biomedecine & pharmacotherapie"
    OpenAlex matches better on the short title.
    """
    # Strip everything after the first ':' or '='
    for sep in (":", "="):
        if sep in name:
            name = name[: name.index(sep)].strip()
            break
    # Strip trailing parenthetical, e.g. "(Deerfield Beach, Fla.)"
    name = re.sub(r"\s*\([^)]*\)\s*$", "", name).strip()
    return name


def _query_openalex(name: str, email: str = "") -> dict:
    params = {
        "search": name,
        "filter": "type:journal",
        "per_page": 1,
        "select": "id,display_name,issn_l,summary_stats,works_count",
    }
    headers = {"User-Agent": f"mailto:{email}"} if email else {}
    try:
        resp = requests.get(OPENALEX_API, params=params, headers=headers, timeout=15)
        resp.raise_for_status()
        results = resp.json().get("results", [])
        return results[0] if results else {}
    except Exception as exc:
        print(f"  [error] {name}: {exc}")
        return {}


def _search_openalex(name: str, email: str = "") -> dict:
    """Try the original name, then a cleaned short name if the first attempt returns nothing."""
    data = _query_openalex(name, email)
    if data:
        return data
    cleaned = _clean_journal_name(name)
    if cleaned != name:
        data = _query_openalex(cleaned, email)
    return data


def _to_row(journal_name: str, data: dict) -> dict:
    stats = data.get("summary_stats", {})
    return {
        "journal": journal_name,
        "matched_name": data.get("display_name", ""),
        "issn": data.get("issn_l", ""),
        "impact_factor_2yr": stats.get("2yr_mean_citedness", ""),
        "h_index": stats.get("h_index", ""),
        "works_count": data.get("works_count", ""),
        "openalex_id": data.get("id", ""),
    }


def fetch_and_cache(
    journals: set[str],
    cache_file: str = DEFAULT_CACHE,
    email: str = "",
    verbose: bool = True,
    refetch_empty: bool = False,
) -> dict[str, str]:
    """Fetch impact factors for any journals not already in cache_file.

    Returns a dict mapping journal name -> impact_factor_2yr string.
    Journals with no OpenAlex match map to an empty string.
    """
    existing: dict[str, dict] = {}
    if os.path.exists(cache_file):
        for _, row in pd.read_csv(cache_file, dtype=str).fillna("").iterrows():
            existing[row["journal"]] = row.to_dict()

    to_fetch = sorted(j for j in journals if j not in existing)
    if refetch_empty:
        to_fetch = sorted(
            set(to_fetch) | {j for j in journals if j in existing and existing[j].get("impact_factor_2yr", "") == ""}
        )

    if to_fetch:
        if verbose:
            print(f"Fetching impact factors for {len(to_fetch)} journal(s) from OpenAlex...")
        rows = [v for k, v in existing.items() if k not in to_fetch]
        for i, journal in enumerate(to_fetch, 1):
            if verbose:
                print(f"  [{i}/{len(to_fetch)}] {journal}")
            data = _search_openalex(journal, email)
            row = _to_row(journal, data)
            if verbose and not data:
                print(f"    [no match]")
            elif verbose and data:
                print(f"    → {row['matched_name']}  IF={row['impact_factor_2yr'] or 'n/a'}")
            rows.append(row)
            time.sleep(0.12)
        df_cache = pd.DataFrame(rows).sort_values("journal", ignore_index=True)
        df_cache.to_csv(cache_file, index=False)
        if verbose:
            print(f"  Cache updated → {cache_file}\n")
        existing = {row["journal"]: row for row in df_cache.to_dict("records")}

    return {j: existing[j].get("impact_factor_2yr", "") for j in journals if j in existing}


def _get_unique_journals(csv_files: list[Path]) -> set[str]:
    journals: set[str] = set()
    for f in csv_files:
        df = pd.read_csv(f, dtype=str).fillna("")
        if "journal" in df.columns:
            for j in df["journal"].str.strip():
                if j:
                    journals.add(j)
    return journals


def main():
    parser = argparse.ArgumentParser(
        description="Fetch journal impact factors from OpenAlex and save to CSV."
    )
    parser.add_argument("--csv", nargs="+", help="Specific CSV filenames inside results/")
    parser.add_argument("--output", default=DEFAULT_CACHE, help=f"Output file (default: {DEFAULT_CACHE})")
    parser.add_argument("--email", default="", help="Your email for OpenAlex polite pool (faster rate limits)")
    parser.add_argument("--refetch-empty", action="store_true",
                        help="Retry journals that previously returned no OpenAlex match")
    args = parser.parse_args()

    if args.csv:
        csv_files = [Path(RESULTS_DIR) / f for f in args.csv]
    else:
        csv_files = sorted(Path(RESULTS_DIR).glob("*.csv"))

    csv_files = [f for f in csv_files if f.exists()]
    if not csv_files:
        print(f"No CSV files found in {RESULTS_DIR}/")
        return

    print(f"Reading journals from {len(csv_files)} CSV file(s)...")
    journals = _get_unique_journals(csv_files)
    print(f"Found {len(journals)} unique journals.\n")

    fetch_and_cache(journals, cache_file=args.output, email=args.email, refetch_empty=args.refetch_empty)

    df_out = pd.read_csv(args.output, dtype=str).fillna("")
    numeric_if = pd.to_numeric(df_out["impact_factor_2yr"], errors="coerce")
    still_empty = (df_out["impact_factor_2yr"] == "").sum()
    print(f"Still unmatched: {still_empty} journals")

    df_preview = df_out[numeric_if.notna()].copy()
    df_preview["_if"] = pd.to_numeric(df_preview["impact_factor_2yr"], errors="coerce")
    top = df_preview.nlargest(10, "_if")[["journal", "impact_factor_2yr", "h_index"]]
    if not top.empty:
        print("\nTop 10 by 2-year impact factor:")
        print(top.to_string(index=False))


if __name__ == "__main__":
    main()
