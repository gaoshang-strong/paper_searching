from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

from .strategy import Strategy


def _fmt(val) -> str:
    if val is None or (isinstance(val, float) and pd.isna(val)) or str(val).strip() == "":
        return "—"
    if isinstance(val, float):
        return f"{val:.2f}"
    return str(val)


def run_report(strategy: Strategy, screened_csv_path: Path) -> Path:
    """Generate a markdown summary report from the screened CSV. Returns the report path."""
    strategy.make_dirs()

    stem = screened_csv_path.stem
    report_path = strategy.reports_dir / f"{stem}_report.md"

    df = pd.read_csv(screened_csv_path, dtype=str).fillna("")
    df["similarity_score"] = pd.to_numeric(df["similarity_score"], errors="coerce").fillna(0)
    df = df.sort_values("similarity_score", ascending=False).reset_index(drop=True)

    total = len(df)
    n_similar = (df.get("similar_to_scenario", pd.Series(dtype=str))
                   .astype(str).str.lower() == "true").sum()
    top = df.head(strategy.top_n)

    lines: list[str] = []

    # --- Header ---
    lines += [
        f"# Literature Search Report: {strategy.name}",
        "",
        f"**Date:** {date.today().isoformat()}  ",
        f"**Strategy:** `{strategy.yaml_path.name}`  ",
    ]
    if strategy.description:
        lines.append(f"**Description:** {strategy.description}  ")
    lines.append("")

    # --- Scenario ---
    lines += ["## Scenario", "", strategy.scenario, ""]

    # --- Research questions ---
    if strategy.research_questions:
        lines += ["## Research Questions", ""]
        for q in strategy.research_questions:
            if q:
                lines.append(f"- {q}")
        lines.append("")

    # --- Summary statistics ---
    lines += [
        "## Summary Statistics",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Total papers retrieved | {total} |",
        f"| Papers marked similar to scenario | {n_similar} |",
        f"| Papers in this report (top {strategy.top_n}) | {min(strategy.top_n, total)} |",
        "",
    ]

    # --- Ranked table ---
    always_cols = ["title", "journal", "year", "similarity_score", "pubmed_url"]
    extra_cols = [
        c for c in strategy.summary_fields
        if c not in always_cols and c in df.columns
    ]
    display_cols = always_cols + extra_cols

    header_labels = ["#"] + [c.replace("_", " ").title() for c in display_cols]
    lines += [
        f"## Top {min(strategy.top_n, total)} Papers by Similarity Score",
        "",
        "| " + " | ".join(header_labels) + " |",
        "|" + "|".join(["---"] * len(header_labels)) + "|",
    ]

    for rank, (_, row) in enumerate(top.iterrows(), 1):
        cells = [str(rank)] + [_fmt(row.get(c)) for c in display_cols]
        lines.append("| " + " | ".join(cells) + " |")

    lines += ["", "---", ""]

    # --- Per-paper detail sections ---
    lines.append("## Paper Details")
    lines.append("")

    for rank, (_, row) in enumerate(top.iterrows(), 1):
        title = _fmt(row.get("title"))
        journal = _fmt(row.get("journal"))
        year = _fmt(row.get("year"))
        url = _fmt(row.get("pubmed_url"))
        score = _fmt(row.get("similarity_score"))
        similar = _fmt(row.get("similar_to_scenario"))
        reason = _fmt(row.get("reason"))

        lines += [
            f"### {rank}. {title}",
            "",
            f"**Journal:** {journal} &nbsp; **Year:** {year} &nbsp; **Score:** {score}  ",
            f"**PubMed:** {url}  ",
            "",
        ]

        for col in extra_cols:
            if col not in ("similar_to_scenario", "reason"):
                lines.append(f"**{col.replace('_', ' ').title()}:** {_fmt(row.get(col))}  ")

        lines += [
            "",
            f"**Similar to scenario:** {similar}  ",
            f"**Reason:** {reason}",
            "",
            "---",
            "",
        ]

    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Report → {report_path}")
    return report_path
