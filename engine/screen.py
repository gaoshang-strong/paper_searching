from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd
from openai import OpenAI

from .strategy import Strategy

DEEPSEEK_BASE_URL = "https://api.deepseek.com"


# ---------------------------------------------------------------------------
# Prompt building
# ---------------------------------------------------------------------------

def _build_prompt(strategy: Strategy, batch: list[dict]) -> str:
    rq_lines = "\n".join(f"- {q}" for q in strategy.research_questions if q)
    lines = [
        "Research scenario:",
        strategy.scenario,
    ]
    if rq_lines:
        lines += ["", "Research questions this search should address:", rq_lines]
    if strategy.relevance_goal:
        lines += ["", f"Relevance goal: {strategy.relevance_goal}"]
    lines += [
        "",
        strategy.build_field_definitions(),
        "",
        'Return a JSON object with a single key "papers" whose value is an array',
        "— one object per paper in the exact schema above, in the same order as the input.",
        "",
        "Papers:",
    ]
    for i, paper in enumerate(batch, 1):
        lines.append(
            f"[{i}] PMID: {paper['pmid']} | Title: {paper['title']} | Abstract: {paper['abstract']}"
        )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# API calls
# ---------------------------------------------------------------------------

def _call_api(client: OpenAI, model: str, strategy: Strategy, batch: list[dict]) -> str:
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a biomedical literature screening assistant. "
                    "You must return only valid JSON — no prose, no markdown fences."
                ),
            },
            {"role": "user", "content": _build_prompt(strategy, batch)},
        ],
        response_format={"type": "json_object"},
    )
    return response.choices[0].message.content


def _parse_response(raw: str, batch: list[dict]) -> dict[str, dict]:
    """Parse the model's JSON response and key results by PMID (positional match)."""
    data = json.loads(raw)
    if not isinstance(data, dict) or "papers" not in data:
        keys = list(data.keys()) if isinstance(data, dict) else type(data).__name__
        raise ValueError(f"Expected JSON object with 'papers' key; got: {keys}")
    items = data["papers"]
    if not isinstance(items, list):
        raise ValueError(f"'papers' must be a list, got {type(items).__name__}")
    if len(items) != len(batch):
        raise ValueError(f"Response length {len(items)} != batch length {len(batch)}")
    return {str(paper["pmid"]).strip(): item for paper, item in zip(batch, items)}


def _process_batch(
    client: OpenAI,
    model: str,
    strategy: Strategy,
    batch: list[dict],
    max_retries: int = 3,
) -> dict[str, dict]:
    last_exc = None
    for attempt in range(max_retries):
        try:
            raw = _call_api(client, model, strategy, batch)
            try:
                return _parse_response(raw, batch)
            except (json.JSONDecodeError, ValueError):
                raw2 = _call_api(client, model, strategy, batch)
                return _parse_response(raw2, batch)
        except (json.JSONDecodeError, ValueError) as exc:
            last_exc = exc
            print(f"  Parse error (attempt {attempt + 1}): {exc}")
            break
        except Exception as exc:
            last_exc = exc
            wait = 2 ** attempt
            print(f"  API error (attempt {attempt + 1}): {exc}. Retrying in {wait}s...")
            time.sleep(wait)
    print(f"  Batch failed: {last_exc}")
    return {}


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------

def _compute_score(extracted: dict, strategy: Strategy) -> float:
    if strategy.max_possible_score == 0:
        return 0.0
    try:
        raw = sum(int(extracted.get(k, 0) or 0) * w for k, w in strategy.weights.items())
        return round(raw / strategy.max_possible_score * 10, 2)
    except (TypeError, ValueError):
        return 0.0


# ---------------------------------------------------------------------------
# Raw JSON persistence (crash recovery)
# ---------------------------------------------------------------------------

def _load_raw(path: Path) -> dict:
    if path.exists():
        with open(path) as f:
            return json.load(f)
    return {}


def _save_raw(path: Path, results: dict) -> None:
    with open(path, "w") as f:
        json.dump(results, f, indent=2)


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def run_screen(
    strategy: Strategy,
    csv_path: Path,
    model: str,
    batch_size: int = 10,
    reparse: bool = False,
    api_key: str = "",
) -> Path:
    """Screen and score papers using DeepSeek. Returns the screened CSV path."""
    strategy.make_dirs()

    stem = csv_path.stem
    raw_json_path = strategy.raw_dir / f"raw_{stem}.json"
    out_csv_path = strategy.screened_dir / f"{stem}_screened.csv"

    df = pd.read_csv(csv_path, dtype=str).fillna("")
    has_abstract = df["abstract"].str.strip() != ""
    df_with = df[has_abstract].copy()
    df_without = df[~has_abstract].copy()

    print(
        f"\n{csv_path.name}: {len(df)} papers "
        f"({len(df_with)} with abstracts, {len(df_without)} skipped)"
    )

    results: dict[str, dict] = _load_raw(raw_json_path)
    if results:
        print(f"  Loaded {len(results)} cached results from {raw_json_path.name}")

    if reparse:
        print("  --reparse: skipping API calls, using saved JSON only.")
    else:
        client = OpenAI(api_key=api_key, base_url=DEEPSEEK_BASE_URL)
        records = df_with[["pmid", "title", "abstract"]].to_dict(orient="records")
        pending = [r for r in records if str(r["pmid"]).strip() not in results]

        if not pending:
            print("  All papers already processed — nothing to call.")
        else:
            print(f"  {len(pending)} to process ({len(records) - len(pending)} cached).")
            batches = [pending[i: i + batch_size] for i in range(0, len(pending), batch_size)]
            for idx, batch in enumerate(batches):
                start = idx * batch_size + 1
                end = min(start + batch_size - 1, len(pending))
                print(f"  Batch {idx + 1}/{len(batches)} — papers {start}–{end} ...")
                batch_results = _process_batch(client, model, strategy, batch)
                for paper in batch:
                    pmid = str(paper["pmid"]).strip()
                    results[pmid] = batch_results.get(pmid, {"reason": "parse_error"})
                _save_raw(raw_json_path, results)
            print(f"  Raw JSON → {raw_json_path}")

    # Annotate rows that had abstracts
    extracted_cols = [f.name for f in strategy.fields] + ["similar_to_scenario", "reason"]
    list_col_names = {f.name for f in strategy.fields if f.type == "array"}

    for col in extracted_cols:
        df_with[col] = df_with["pmid"].map(
            lambda p, c=col: results.get(str(p).strip(), {}).get(c)
        )

    for col in list_col_names:
        df_with[col] = df_with[col].apply(
            lambda v: "; ".join(v) if isinstance(v, list) else (v or "")
        )

    df_with["similarity_score"] = df_with["pmid"].apply(
        lambda p: _compute_score(results.get(str(p).strip(), {}), strategy)
    )

    # Mark skipped rows
    for col in extracted_cols:
        df_without[col] = None
    df_without["similarity_score"] = 0.0

    df_out = pd.concat([df_with, df_without], ignore_index=True)
    df_out = df_out.sort_values("similarity_score", ascending=False).reset_index(drop=True)
    df_out.to_csv(out_csv_path, index=False)
    print(f"  Screened CSV → {out_csv_path}")
    return out_csv_path
