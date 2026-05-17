from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class ExtractionField:
    name: str
    type: str
    description: str


@dataclass
class Strategy:
    yaml_path: Path

    # study metadata
    name: str
    description: str

    # scenario
    scenario: str
    research_questions: list[str]

    # search
    pubmed_query: str
    max_results: int
    use_journal_filter: bool

    # filter
    relevance_goal: str
    min_confidence: int

    # extraction
    fields: list[ExtractionField]

    # scoring
    weights: dict[str, int]

    # output
    top_n: int
    summary_fields: list[str]

    # resolved paths
    base_dir: Path
    results_dir: Path
    raw_dir: Path
    screened_dir: Path
    reports_dir: Path

    @classmethod
    def load(cls, path: str | Path) -> Strategy:
        yaml_path = Path(path).resolve()
        if not yaml_path.exists():
            raise FileNotFoundError(f"Strategy file not found: {yaml_path}")

        with open(yaml_path) as f:
            data = yaml.safe_load(f)

        output = data.get("output") or {}
        base_dir_override = (output.get("base_dir") or "").strip()
        base_dir = Path(base_dir_override).resolve() if base_dir_override else yaml_path.parent

        study = data.get("study") or {}
        name = (study.get("name") or yaml_path.parent.name).strip()

        search = data.get("search") or {}
        pubmed_query = (search.get("pubmed_query") or "").strip()

        filt = data.get("filter") or {}

        extraction = data.get("extraction") or {}
        fields = [
            ExtractionField(
                name=f["name"],
                type=f.get("type", "string"),
                description=(f.get("description") or "").strip(),
            )
            for f in (extraction.get("fields") or [])
        ]

        weights_raw = (data.get("scoring") or {}).get("weights") or {}
        weights = {k: int(v) for k, v in weights_raw.items()}

        return cls(
            yaml_path=yaml_path,
            name=name,
            description=(study.get("description") or "").strip(),
            scenario=(data.get("scenario") or "").strip(),
            research_questions=data.get("research_questions") or [],
            pubmed_query=pubmed_query,
            max_results=int(search.get("max_results", 500)),
            use_journal_filter=bool(search.get("use_journal_filter", False)),
            relevance_goal=(filt.get("relevance_goal") or "").strip(),
            min_confidence=int(filt.get("min_confidence", 1)),
            fields=fields,
            weights=weights,
            top_n=int(output.get("top_n", 30)),
            summary_fields=output.get("summary_fields") or [],
            base_dir=base_dir,
            results_dir=base_dir / "results",
            raw_dir=base_dir / "raw",
            screened_dir=base_dir / "screened",
            reports_dir=base_dir / "reports",
        )

    def make_dirs(self) -> None:
        for d in (self.results_dir, self.raw_dir, self.screened_dir, self.reports_dir):
            d.mkdir(parents=True, exist_ok=True)

    @property
    def score_field_names(self) -> list[str]:
        return [f.name for f in self.fields if f.name.startswith("score_")]

    @property
    def max_possible_score(self) -> int:
        return sum(3 * w for w in self.weights.values())

    def build_field_definitions(self) -> str:
        """Render extraction fields as a prompt-ready text block for the AI."""
        lines = ["For each paper, extract these fields from the title and abstract:", ""]
        for f in self.fields:
            desc = f.description.strip()
            if "\n" in desc:
                lines.append(f"{f.name}  ({f.type})")
                for line in desc.splitlines():
                    stripped = line.strip()
                    if stripped:
                        lines.append(f"    {stripped}")
            else:
                lines.append(f"{f.name}  ({f.type})  {desc}")
            lines.append("")
        lines += [
            "similar_to_scenario  (bool)  True if this paper's data structure or analytical",
            "                              questions are meaningfully similar to the research scenario.",
            "reason  (string)  One sentence explaining why similar_to_scenario is true or false.",
        ]
        return "\n".join(lines)
