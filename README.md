# Paper Searching

A pipeline to search PubMed, screen papers for relevance using DeepSeek, extract structured information, rank results by similarity to your study, and generate a human-readable summary report.

The pipeline has two modes:

- **Strategy-based pipeline** (`run_pipeline.py`) — recommended for all real projects. A YAML strategy file drives the full search → screen → report workflow. Designed to work across multiple projects and multiple searches per project, with no hardcoded paths.
- **Standalone scripts** (`pubmed_search_to_table.py`, `filter_papers.py`) — for quick, one-off tasks that do not need the full pipeline.

---

## Repository Layout

```
Paper_searching/
├── run_pipeline.py          # Main entry point for the strategy-based pipeline
├── strategy_template.yaml   # Template to copy for each new search
│
├── engine/                  # Pipeline module (imported by run_pipeline.py)
│   ├── strategy.py          # Loads and validates the strategy YAML; resolves all paths
│   ├── search.py            # PubMed search and XML parsing
│   ├── screen.py            # DeepSeek extraction and similarity scoring
│   └── report.py            # Markdown report generation
│
├── high_impact_journal.txt  # Curated journal list for optional search restriction
│
├── pubmed_search_to_table.py  # Standalone: search PubMed → CSV
└── filter_papers.py           # Standalone: binary relevance filter with DeepSeek
```

---

## Requirements

```bash
pip install biopython pandas requests openai pyyaml
```

## Environment Variables

```bash
# Required for the search step
export NCBI_EMAIL=you@example.com

# Optional — raises PubMed rate limit from 3 to 10 requests/second
export NCBI_API_KEY=your_ncbi_key

# Required for the screen step
export DEEPSEEK_API_KEY=your_deepseek_key
```

---

## Strategy-Based Pipeline

### Concept

Every search is defined by a **strategy YAML file** that contains:

- Your study scenario (cohort description, data types, planned analyses)
- Research questions the search should help answer
- The PubMed query string (high-recall)
- A relevance filter goal
- A structured extraction schema — what fields to extract from each abstract
- A scoring rubric — how to weight each dimension to produce a 0–10 similarity score
- Output settings

Claude reads your background, proposes the strategy content, you review and revise it, then run the pipeline. DeepSeek does the bulk processing. This separation — **Claude for strategy design, DeepSeek for execution** — means you never write prompts manually.

---

### Project and Folder Structure

Each project keeps its literature searches in numbered sub-folders. All outputs for a search are co-located with the strategy that produced them:

```
YourProject/
└── literature/
    ├── 01_similar_data_papers/
    │   ├── strategy.yaml        ← filled-in strategy for this search
    │   ├── results/             ← PubMed search CSVs
    │   ├── raw/                 ← DeepSeek raw JSON (enables crash recovery)
    │   ├── screened/            ← scored and ranked CSVs
    │   └── reports/             ← markdown summary reports
    │
    ├── 02_immunotherapy_response/
    │   ├── strategy.yaml
    │   └── ...
    │
    └── 03_biomarker_validation/
        ├── strategy.yaml
        └── ...
```

`Paper_searching/` is a shared tool — it contains only code and the template. It never stores project data.

---

### Step-by-Step Workflow

#### 1. Copy the template into your project

```bash
cp /path/to/Paper_searching/strategy_template.yaml \
   /path/to/YourProject/literature/01_my_search/strategy.yaml
```

#### 2. Fill in the strategy with Claude

Open a Claude Code session in your project folder and describe your study:

> "Here is my study background: [paragraph]. Here are 3 example papers from my CSV. Please fill in the strategy YAML for this search."

Claude reads your data and background, proposes content for every section, and generates the PubMed query and DeepSeek extraction schema. Review the YAML, request changes, and repeat until you are satisfied.

#### 3. Run the pipeline

```bash
python /path/to/Paper_searching/run_pipeline.py \
    --strategy /path/to/YourProject/literature/01_my_search/strategy.yaml
```

All outputs are written automatically to sub-folders next to the strategy YAML — no path configuration required.

---

### Strategy YAML Reference

Below is a description of every section. See `strategy_template.yaml` for the annotated template with comments.

#### `study`

```yaml
study:
  name: my_gastric_panel          # Used in output filenames. No spaces.
  description: "One sentence summarising this search."
```

`name` defaults to the parent folder name if left blank.

#### `scenario`

```yaml
scenario: |
  Describe your cohort or dataset in 4–8 sentences. Include: study type,
  disease area, data types (sequencing, imaging, EHR), sample size,
  key clinical variables, and planned analyses. The more specific this is,
  the better the AI judges similarity.
```

This text is passed verbatim to DeepSeek as context for every extraction call.

#### `research_questions`

```yaml
research_questions:
  - "What cohort sizes are used in similar studies?"
  - "Which clinical endpoints are most commonly reported?"
  - "What analytical methods are applied to this data type?"
```

Guides what "relevant" means and what information to extract. Aim for 3–6 questions.

#### `search`

```yaml
search:
  pubmed_query: |
    ("Stomach Neoplasms"[MeSH] OR "gastric cancer"[tiab])
    AND ("targeted panel"[tiab] OR "next-generation sequencing"[tiab])
    AND ("2020/01/01"[Date - Publication] : "3000"[Date - Publication])

  max_results: 500        # Narrow topic: 100–300. Broad topic: 500–1000.
  use_journal_filter: false   # true = restrict to high_impact_journal.txt
```

**Design principle: aim for high recall.** It is better to retrieve 500 papers and score 50 as relevant than to miss papers at the search stage. Specificity is handled by the scoring step.

When `use_journal_filter: true`, PubMed's `[ta]` field is used to restrict results to journals listed in `high_impact_journal.txt`.

#### `filter`

```yaml
filter:
  relevance_goal: >
    Studies reporting targeted DNA sequencing in cancer patients
    with clinical outcome data.
  min_confidence: 1   # 1=possibly, 2=likely, 3=clearly relevant
```

A lightweight pass before the expensive extraction step. Keep this inclusive — use scoring to differentiate quality, not this filter.

#### `extraction.fields`

```yaml
extraction:
  fields:
    - name: cancer_type
      type: string
      description: 'Cancer type studied, e.g. "gastric", "lung", "pan-cancer".'

    - name: sample_size
      type: "int|null"
      description: "Number of patients analysed; null if not stated."

    - name: has_matched_normal
      type: bool
      description: "True if tumour-normal paired sequencing is described."

    - name: clinical_endpoints
      type: array
      description: 'Clinical variables reported, e.g. ["overall survival", "TMB", "MSI"].'

    - name: score_cancer_relevance
      type: "int 0-3"
      description: |
        0 = unrelated cancer type
        1 = adjacent cancer type (other GI)
        2 = gastric or stomach cancer
        3 = gastric cancer with treatment or survival context
```

**Field types:**

| Type | Format in output |
|---|---|
| `string` | Single value |
| `int\|null` | Integer, or blank if not reported |
| `bool` | `True` / `False` |
| `array` | Semicolons-separated list in CSV |
| `int 0-3` | Scoring dimension; must start with `score_` |

**Design guidelines:**
- Include 3–5 descriptive fields (what the paper is about).
- Include 3–5 scoring fields (how similar it is to your scenario). Every `score_*` field must also appear in `scoring.weights`.
- Two fixed fields are always appended automatically — no configuration needed:
  - `similar_to_scenario` (bool) — overall AI judgment
  - `reason` (string) — one-sentence explanation

#### `scoring.weights`

```yaml
scoring:
  weights:
    score_cancer_relevance: 2
    score_data_similarity:  3
    score_analysis_overlap: 1
```

Controls how per-dimension scores are combined into a single 0–10 similarity score:

```
similarity_score = sum(score_* × weight) / max_possible × 10
```

Higher weight = more important to your study. Only the ratios matter — not absolute values.

#### `output`

```yaml
output:
  base_dir: ""     # Optional. Absolute path to redirect outputs. Default: next to strategy YAML.
  top_n: 30        # Number of top papers to include in the markdown report.
  summary_fields:  # Extra columns to display in the ranked table and per-paper sections.
    - cancer_type
    - sample_size
    - score_cancer_relevance
    - similar_to_scenario
    - reason
```

---

### Running the Pipeline

#### Full pipeline (search → screen → report)

```bash
python run_pipeline.py --strategy path/to/strategy.yaml
```

#### Run individual steps

```bash
# Search only
python run_pipeline.py --strategy path/to/strategy.yaml --steps search

# Screen + report using an existing search CSV
python run_pipeline.py --strategy path/to/strategy.yaml \
    --steps screen report \
    --csv results/my_study_2026-05-16.csv

# Report only from an existing screened CSV
python run_pipeline.py --strategy path/to/strategy.yaml \
    --steps report \
    --csv screened/my_study_2026-05-16_screened.csv
```

#### Re-parse saved JSON without API calls

The screen step saves raw DeepSeek responses to `raw/raw_<stem>.json` after every batch. If the run crashes, or if you want to adjust scoring weights and re-score without re-calling the API, use `--reparse`:

```bash
python run_pipeline.py --strategy path/to/strategy.yaml \
    --steps screen report \
    --csv results/my_study_2026-05-16.csv \
    --reparse
```

#### Use a different DeepSeek model

```bash
python run_pipeline.py --strategy path/to/strategy.yaml \
    --model deepseek-v4-pro \
    --batch-size 5
```

### CLI Reference — `run_pipeline.py`

| Argument | Default | Description |
|---|---|---|
| `--strategy` | required | Path to strategy YAML (absolute or relative to cwd) |
| `--steps` | `search screen report` | Which steps to run |
| `--csv` | — | Existing CSV to use instead of running the search step |
| `--model` | `deepseek-v4-flash` | DeepSeek model ID |
| `--batch-size` | `10` | Papers per DeepSeek API call |
| `--reparse` | — | Re-score from saved raw JSON; skip DeepSeek API |
| `--email` | `NCBI_EMAIL` | NCBI-registered email for the search step |
| `--api-key` | `NCBI_API_KEY` | NCBI API key for higher rate limits |

---

### Output Files

All paths are relative to the strategy YAML's parent directory (or `output.base_dir` if set).

| Path | Description |
|---|---|
| `results/<name>_<date>.csv` | PubMed search results — one row per paper |
| `results/<name>_<date>_query.txt` | Log of the original and final PubMed queries |
| `raw/raw_<name>_<date>.json` | Raw DeepSeek responses keyed by PMID — used for crash recovery and `--reparse` |
| `screened/<name>_<date>_screened.csv` | All papers with extracted fields and similarity scores, sorted descending |
| `reports/<name>_<date>_screened_report.md` | Human-readable markdown report with ranked table and per-paper details |

#### Screened CSV columns

The screened CSV contains all original PubMed columns plus:

| Column | Description |
|---|---|
| `<field_name>` | One column per field defined in `extraction.fields` |
| `similar_to_scenario` | AI overall judgment: `True` / `False` |
| `reason` | One sentence explaining the judgment |
| `similarity_score` | Weighted score 0–10 (higher = more similar to scenario) |

Papers with no abstract are included with blank extraction columns and `similarity_score = 0`.

#### Report structure

The markdown report contains:

1. Scenario and research questions (from the strategy)
2. Summary statistics (total retrieved, number similar, report size)
3. Ranked table of top-N papers with configurable columns
4. Per-paper detail sections with all extracted fields and the AI's reason

---

### Crash Recovery

The screen step writes `raw/raw_<stem>.json` after every batch. If the process is interrupted:

1. Re-run the same command — already-processed PMIDs are loaded from the JSON and skipped automatically.
2. Only the incomplete batch needs to be re-fetched.

To re-score without any API calls (e.g. after changing scoring weights):

```bash
python run_pipeline.py --strategy path/to/strategy.yaml \
    --steps screen report \
    --csv results/my_study_2026-05-16.csv \
    --reparse
```

---

### Journal Filter

`high_impact_journal.txt` lists journals one per line. Blank lines and `#` comments are ignored. When `use_journal_filter: true` is set in the strategy, the search query is extended with:

```
(USER_QUERY) AND ("Nature"[ta] OR "Cell"[ta] OR ...)
```

This reduces recall significantly. Recommended only when you specifically want top-tier journals and are willing to miss relevant papers in specialist journals.

---

## Standalone Scripts

These scripts are useful for quick, one-off tasks that do not need a strategy file.

### `pubmed_search_to_table.py` — Search PubMed

Searches PubMed and writes a CSV to `results/` in the current directory.

```bash
# Simple query
python pubmed_search_to_table.py \
    --query "CRISPR AND cancer[MeSH]" \
    --searching-name "CRISPR_cancer"

# Long query from a file, no journal restriction
python pubmed_search_to_table.py \
    --query-file searching_string/my_query.txt \
    --searching-name "my_topic" \
    --no-journal-filter \
    --max-results 1000

# With email delivery
python pubmed_search_to_table.py \
    --query "CRISPR AND cancer[MeSH]" \
    --searching-name "CRISPR_cancer" \
    --email-results \
    --smtp-user sender@gmail.com \
    --smtp-password "app_password" \
    --to-email recipient@example.com
```

**Output columns:** `pmid`, `title`, `doi`, `abstract`, `journal`, `publication_date`, `year`, `authors`, `article_type`, `mesh_terms`, `keywords`, `pubmed_url`, `doi_url`

**CLI reference:**

| Argument | Default | Description |
|---|---|---|
| `--query` | — | PubMed query string (mutually exclusive with `--query-file`) |
| `--query-file` | — | Path to a text file with the query string |
| `--searching-name` | required | Short label used in output filenames |
| `--max-results` | `200` | Maximum records to retrieve |
| `--batch-size` | `100` | Records per API fetch call |
| `--email` | `NCBI_EMAIL` | NCBI email |
| `--api-key` | `NCBI_API_KEY` | NCBI API key |
| `--no-journal-filter` | — | Disable high-impact journal restriction |
| `--email-results` | — | Send the CSV by email after writing |
| `--smtp-user` | `SMTP_USER` | SMTP sender address |
| `--smtp-password` | `SMTP_PASSWORD` | SMTP password or app password |
| `--smtp-host` | `smtp.gmail.com` | SMTP host |
| `--smtp-port` | `587` | SMTP port |
| `--to-email` | `RESULT_TO_EMAIL` | Recipient email address |

---

### `filter_papers.py` — Binary Relevance Filter

Screens each paper's title and abstract against a one-sentence relevance goal using DeepSeek. Outputs an annotated CSV (all papers with scores) and a filtered CSV (relevant papers only).

```bash
# Basic
python filter_papers.py \
    --csv CRISPR_cancer_2026-05-08.csv \
    --goal "CRISPR screens identifying cancer driver genes in human cell lines"

# Stricter threshold
python filter_papers.py \
    --csv CRISPR_cancer_2026-05-08.csv \
    --goal "CRISPR screens identifying cancer driver genes in human cell lines" \
    --min-confidence 2

# With thinking mode
python filter_papers.py \
    --csv CRISPR_cancer_2026-05-08.csv \
    --goal "CRISPR screens identifying cancer driver genes in human cell lines" \
    --thinking --reasoning-effort max
```

Output filenames are derived from both the CSV stem and the first 6 words of `--goal`, so different goals on the same CSV never overwrite each other.

| Path | Description |
|---|---|
| `filtered_tables/<stem>__<goal_slug>_annotated.csv` | All papers with `relevant`, `confidence`, `reason` columns |
| `filtered_tables/<stem>__<goal_slug>_filtered.csv` | Relevant papers only |

**Confidence scale:** 1 = possibly relevant, 2 = likely relevant, 3 = clearly relevant.

**CLI reference:**

| Argument | Default | Description |
|---|---|---|
| `--csv` | required | CSV filename inside `results/` |
| `--goal` | required | One-sentence relevance description |
| `--model` | `deepseek-v4-flash` | DeepSeek model ID |
| `--thinking` | — | Enable thinking mode (auto-switches to `deepseek-v4-pro`) |
| `--reasoning-effort` | `high` | Thinking depth: `high` or `max` |
| `--batch-size` | `10` | Papers per API call |
| `--min-confidence` | `1` | Minimum confidence to include in filtered CSV |
