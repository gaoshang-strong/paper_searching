# Usage examples:
#
#   python filter_papers.py \
#       --csv Gastric_Cancer_eQTL_2026-05-12.csv \
#       --goal "eQTL studies in gastric tissue linking SNPs to gene expression in cancer"
#
#   # With thinking mode (switches model to deepseek-v4-pro automatically):
#   python filter_papers.py \
#       --csv Gastric_Cancer_eQTL_2026-05-12.csv \
#       --goal "eQTL studies in gastric tissue linking SNPs to gene expression in cancer" \
#       --thinking --reasoning-effort max
#
# Output filenames are derived from both the CSV stem and the goal, e.g.:
#   filtered_tables/Gastric_Cancer_eQTL_2026-05-12__eqtl_studies_in_gastric_filtered.csv
#
# Environment variables:
#   DEEPSEEK_API_KEY   required

import argparse
import json
import os
import re
import sys
import time

import pandas as pd
from openai import OpenAI

DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-v4-flash"
THINKING_MODEL = "deepseek-v4-pro"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Filter PubMed CSV results by relevance using DeepSeek."
    )
    parser.add_argument("--csv", required=True, help="CSV filename inside results/")
    parser.add_argument("--goal", required=True, help="Relevance sentence describing what you are looking for")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"DeepSeek model ID (default: {DEFAULT_MODEL})")
    parser.add_argument("--thinking", action="store_true", help="Enable thinking mode (auto-uses deepseek-v4-pro)")
    parser.add_argument("--reasoning-effort", default="high", choices=["high", "max"],
                        help="Thinking depth when --thinking is set (default: high)")
    parser.add_argument("--batch-size", type=int, default=10, help="Papers per API call (default: 10)")
    parser.add_argument("--min-confidence", type=int, default=1, choices=[1, 2, 3],
                        help="Minimum confidence (1-3) to include in filtered CSV (default: 1)")
    return parser.parse_args()


def goal_to_slug(goal: str, max_words: int = 6) -> str:
    words = goal.strip().split()[:max_words]
    slug = "_".join(re.sub(r"[^\w]", "", w) for w in words)
    return slug.lower()


def build_prompt(goal: str, batch: list[dict]) -> str:
    lines = [
        f"Goal: {goal}",
        "",
        "For each paper below, decide whether it is relevant to the goal.",
        'Return a JSON array — one object per paper in this exact format:',
        '[{"pmid": "...", "relevant": true, "confidence": 2, "reason": "one sentence"}, ...]',
        "",
        "Confidence scale: 1 = possibly relevant, 2 = likely relevant, 3 = clearly relevant.",
        "Set relevant=false for papers with no meaningful connection to the goal.",
        "",
        "Papers:",
    ]
    for i, paper in enumerate(batch, 1):
        lines.append(f"[{i}] PMID: {paper['pmid']} | Title: {paper['title']} | Abstract: {paper['abstract']}")
    return "\n".join(lines)


def call_api(client: OpenAI, model: str, goal: str, batch: list[dict],
             thinking: bool, reasoning_effort: str) -> str:
    messages = [
        {
            "role": "system",
            "content": (
                "You are a biomedical literature screening assistant. "
                "You must return only valid JSON — no prose, no markdown fences."
            ),
        },
        {"role": "user", "content": build_prompt(goal, batch)},
    ]

    kwargs = dict(
        model=model,
        messages=messages,
        response_format={"type": "json_object"},
    )

    if thinking:
        kwargs["extra_body"] = {
            "thinking": {"type": "enabled"},
            "reasoning_effort": reasoning_effort,
        }

    response = client.chat.completions.create(**kwargs)

    if thinking and hasattr(response.choices[0].message, "reasoning_content"):
        rc = response.choices[0].message.reasoning_content
        if rc:
            print(f"  [thinking] {rc[:200].strip()}{'...' if len(rc) > 200 else ''}")

    return response.choices[0].message.content


def parse_response(raw: str, batch: list[dict]) -> list[dict]:
    """Parse JSON array from model response. Returns list of result dicts keyed by pmid."""
    data = json.loads(raw)

    # Model may wrap the array in a key like {"results": [...]} or {"papers": [...]}
    if isinstance(data, dict):
        for val in data.values():
            if isinstance(val, list):
                data = val
                break
        else:
            raise ValueError(f"Unexpected JSON structure: {list(data.keys())}")

    pmid_to_result = {}
    for item in data:
        pmid = str(item.get("pmid", "")).strip()
        pmid_to_result[pmid] = {
            "relevant": item.get("relevant"),
            "confidence": item.get("confidence"),
            "reason": item.get("reason", ""),
        }
    return pmid_to_result


def process_batch_with_retry(client: OpenAI, model: str, goal: str, batch: list[dict],
                              thinking: bool, reasoning_effort: str,
                              max_retries: int = 3) -> dict:
    """Call API with exponential backoff for transient errors, one parse retry."""
    last_exc = None

    for attempt in range(max_retries):
        try:
            raw = call_api(client, model, goal, batch, thinking, reasoning_effort)
            try:
                return parse_response(raw, batch)
            except (json.JSONDecodeError, ValueError):
                # One immediate parse retry
                raw2 = call_api(client, model, goal, batch, thinking, reasoning_effort)
                return parse_response(raw2, batch)
        except (json.JSONDecodeError, ValueError) as exc:
            last_exc = exc
            print(f"  Parse error (attempt {attempt + 1}): {exc}")
            break
        except Exception as exc:
            last_exc = exc
            wait = 2 ** attempt
            print(f"  API error (attempt {attempt + 1}): {exc}. Retrying in {wait}s...")
            time.sleep(wait)

    print(f"  Batch failed after retries: {last_exc}")
    return {}  # caller marks these as parse_error


def main():
    args = parse_args()

    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not api_key:
        sys.exit("Error: DEEPSEEK_API_KEY environment variable is not set.")

    model = args.model
    if args.thinking and model == DEFAULT_MODEL:
        print(f"Note: --thinking requires {THINKING_MODEL}. Switching model automatically.")
        model = THINKING_MODEL

    csv_path = os.path.join("results", args.csv)
    if not os.path.isfile(csv_path):
        sys.exit(f"Error: {csv_path} not found.")

    df = pd.read_csv(csv_path, dtype=str).fillna("")

    if "abstract" not in df.columns:
        sys.exit("Error: CSV has no 'abstract' column.")

    # Separate rows with and without abstracts
    has_abstract = df["abstract"].str.strip() != ""
    df_with = df[has_abstract].copy()
    df_without = df[~has_abstract].copy()

    skipped = len(df_without)
    total = len(df_with)
    print(f"Loaded {len(df)} papers: {total} with abstracts, {skipped} skipped (no abstract).")
    print(f"Model: {model}  |  Thinking: {args.thinking}  |  Batch size: {args.batch_size}")
    print(f"Goal: {args.goal}\n")

    client = OpenAI(api_key=api_key, base_url=DEEPSEEK_BASE_URL)

    records = df_with[["pmid", "title", "abstract"]].to_dict(orient="records")
    batches = [records[i: i + args.batch_size] for i in range(0, len(records), args.batch_size)]

    results: dict[str, dict] = {}
    parse_errors = 0

    for idx, batch in enumerate(batches):
        start = idx * args.batch_size + 1
        end = min(start + args.batch_size - 1, total)
        print(f"Batch {idx + 1}/{len(batches)} — papers {start}–{end} ...")

        batch_results = process_batch_with_retry(
            client, model, args.goal, batch,
            args.thinking, args.reasoning_effort,
        )

        for paper in batch:
            pmid = str(paper["pmid"]).strip()
            if pmid in batch_results:
                results[pmid] = batch_results[pmid]
            else:
                results[pmid] = {"relevant": None, "confidence": None, "reason": "parse_error"}
                parse_errors += 1

    # Annotate rows that had abstracts
    df_with["relevant"] = df_with["pmid"].map(lambda p: results.get(str(p).strip(), {}).get("relevant"))
    df_with["confidence"] = df_with["pmid"].map(lambda p: results.get(str(p).strip(), {}).get("confidence"))
    df_with["reason"] = df_with["pmid"].map(lambda p: results.get(str(p).strip(), {}).get("reason", ""))

    # Mark skipped rows
    df_without["relevant"] = None
    df_without["confidence"] = None
    df_without["reason"] = "no_abstract"

    df_annotated = pd.concat([df_with, df_without], ignore_index=True)

    # Drop impact_factor_2yr — sourced from OpenAlex which does not report official JIF
    if "impact_factor_2yr" in df_annotated.columns:
        df_annotated = df_annotated.drop(columns=["impact_factor_2yr"])

    stem = args.csv.removesuffix(".csv")
    slug = goal_to_slug(args.goal)
    out_dir = "filtered_tables"
    os.makedirs(out_dir, exist_ok=True)
    annotated_path = os.path.join(out_dir, f"{stem}__{slug}_annotated.csv")
    filtered_path = os.path.join(out_dir, f"{stem}__{slug}_filtered.csv")

    df_annotated.to_csv(annotated_path, index=False)
    print(f"\nWrote annotated CSV → {annotated_path}")

    relevant_mask = (df_annotated["relevant"] == True) | (df_annotated["relevant"] == "True")
    conf_values = pd.to_numeric(df_annotated["confidence"], errors="coerce")
    confident_mask = conf_values >= args.min_confidence

    df_filtered = df_annotated[relevant_mask & confident_mask]

    df_filtered.to_csv(filtered_path, index=False)
    print(f"Wrote filtered CSV  → {filtered_path}")

    n_relevant = int(relevant_mask.sum())
    n_filtered = len(df_filtered)
    print(f"\nSummary: {total} screened | {n_relevant} relevant | {n_filtered} in filtered CSV "
          f"(confidence >= {args.min_confidence}) | {skipped} no abstract | {parse_errors} parse errors")


if __name__ == "__main__":
    main()
