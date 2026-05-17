# Usage:
#   python summarize_papers.py results/foundation_model_retinal_prediction_2026-05-14.csv
#   python summarize_papers.py results/my_search.csv --output-dir summaries/ --model deepseek-chat
#
# Outputs:
#   <output_dir>/<stem>_summary.json
#   <output_dir>/<stem>_summary.md
#
# Requires: DEEPSEEK_API_KEY env var

import argparse
import json
import os
import sys
import time

import pandas as pd
from openai import OpenAI

SYSTEM_PROMPT = """You are a biomedical research assistant. Given the abstract of a scientific paper,
extract and return a JSON object with exactly these three keys:
- "goal": one or two sentences describing the main objective of the study
- "data": one or two sentences describing the datasets, imaging modalities, cohorts, or data sources used
- "main_finding": two or three sentences summarizing the key results and conclusions

Return only valid JSON. No explanation, no markdown fences."""


def parse_args():
    parser = argparse.ArgumentParser(
        description="Summarize paper abstracts using DeepSeek and export JSON + Markdown."
    )
    parser.add_argument("csv_path", help="Path to the CSV produced by pubmed_search_to_table.py")
    parser.add_argument("--output-dir", default="summaries", help="Directory for output files (default: summaries/)")
    parser.add_argument("--model", default="deepseek-chat", help="DeepSeek model ID (default: deepseek-chat)")
    parser.add_argument("--delay", type=float, default=0.5, help="Seconds between API calls (default: 0.5)")
    return parser.parse_args()


def summarize_abstract(client, model, abstract, title):
    user_msg = f'Title: {title}\n\nAbstract: {abstract}'
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        temperature=0.2,
        max_tokens=512,
    )
    raw = response.choices[0].message.content.strip()
    # Strip markdown code fences if model wraps output anyway
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw)


def build_markdown(records):
    lines = ["# Paper Summaries\n"]
    for i, r in enumerate(records, 1):
        lines.append(f"## {i}. {r['title']}")
        lines.append(f"**Journal:** {r['journal']}  ")
        lines.append(f"**Year:** {r['year']}  ")
        if r.get("impact_factor_2yr"):
            lines.append(f"**Impact Factor (2yr):** {r['impact_factor_2yr']}  ")
        lines.append(f"**PubMed:** {r['pubmed_url']}  ")
        lines.append("")
        lines.append(f"**Goal:** {r['summary']['goal']}")
        lines.append("")
        lines.append(f"**Data:** {r['summary']['data']}")
        lines.append("")
        lines.append(f"**Main Finding:** {r['summary']['main_finding']}")
        lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines)


def main():
    args = parse_args()

    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not api_key:
        sys.exit("Error: DEEPSEEK_API_KEY environment variable not set.")

    client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

    df = pd.read_csv(args.csv_path)
    required = {"title", "abstract", "journal", "year", "pubmed_url"}
    missing = required - set(df.columns)
    if missing:
        sys.exit(f"Error: CSV is missing columns: {missing}")

    df = df.where(pd.notna(df), "")

    os.makedirs(args.output_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.csv_path))[0]
    json_path = os.path.join(args.output_dir, f"{stem}_summary.json")
    md_path = os.path.join(args.output_dir, f"{stem}_summary.md")

    records = []
    total = len(df)

    for idx, row in df.iterrows():
        title = str(row["title"]).strip()
        abstract = str(row["abstract"]).strip()
        print(f"[{idx + 1}/{total}] {title[:80]}...")

        if not abstract:
            print("  → skipped (no abstract)")
            summary = {"goal": "", "data": "", "main_finding": ""}
        else:
            try:
                summary = summarize_abstract(client, args.model, abstract, title)
            except json.JSONDecodeError as e:
                print(f"  → JSON parse error: {e}")
                summary = {"goal": "", "data": "", "main_finding": ""}
            except Exception as e:
                print(f"  → API error: {e}")
                summary = {"goal": "", "data": "", "main_finding": ""}

        records.append({
            "pmid": str(row.get("pmid", "")),
            "title": title,
            "journal": str(row.get("journal", "")),
            "year": str(row.get("year", "")),
            "impact_factor_2yr": str(row.get("impact_factor_2yr", "")),
            "pubmed_url": str(row.get("pubmed_url", "")),
            "doi_url": str(row.get("doi_url", "")),
            "summary": summary,
        })

        if idx + 1 < total:
            time.sleep(args.delay)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    print(f"\nSaved JSON → {json_path}")

    md_content = build_markdown(records)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"Saved Markdown → {md_path}")


if __name__ == "__main__":
    main()
