# Paper Searching

A pipeline to search PubMed, export article metadata to CSV, filter papers by relevance using DeepSeek, and annotate each paper with journal impact factor and CAS ranking.

## Features

- Search PubMed with any query string or query file
- Optionally restrict results to a curated list of high-impact journals
- Outputs structured CSV with rich metadata (title, abstract, authors, DOI, MeSH terms, keywords, etc.)
- Automatically fetches journal impact factors (2-year) from OpenAlex
- Saves the search query to a log file for reproducibility
- Filter results by relevance using the DeepSeek LLM, with confidence scoring
- Optionally emails the CSV as an attachment via SMTP

## Requirements

```bash
pip install biopython pandas requests openai
```

## Setup

```bash
# Required for PubMed search
export NCBI_EMAIL=you@example.com

# Optional: higher PubMed rate limits (10 req/s vs 3 req/s)
export NCBI_API_KEY=your_key_here

# Required for filter_papers.py
export DEEPSEEK_API_KEY=your_deepseek_key
```

---

## Step 1 — Search PubMed (`pubmed_search_to_table.py`)

Searches PubMed and writes a CSV to `results/`. Impact factors are fetched automatically and cached in `impact_factors.csv`.

### Basic usage

```bash
python pubmed_search_to_table.py \
    --query "CRISPR AND cancer[MeSH]" \
    --searching-name "CRISPR_cancer"
```

### Long or complex queries — use a query file

For multi-line queries with many quoted terms, save the query to a `.txt` file and pass it with `--query-file` to avoid shell quoting issues:

```bash
python pubmed_search_to_table.py \
    --query-file searching_string/my_query.txt \
    --searching-name "CRISPR_cancer" \
    --no-journal-filter \
    --max-results 1000
```

Query files support plain multi-line PubMed syntax:

```
("Stomach Neoplasms"[Mesh] OR "gastric cancer"[Title/Abstract])
AND (immunotherapy[Title/Abstract] OR "anti-PD-1"[Title/Abstract])
AND ("2019/01/01"[Date - Publication] : "3000"[Date - Publication])
```

### With email delivery

```bash
export SMTP_USER=sender@gmail.com
export SMTP_PASSWORD=your_app_password
export RESULT_TO_EMAIL=recipient@example.com

python pubmed_search_to_table.py \
    --query "CRISPR AND cancer[MeSH]" \
    --searching-name "CRISPR_cancer" \
    --email-results
```

For Gmail, use a 16-character [App Password](https://myaccount.google.com/apppasswords) rather than your account password.

### Output

| Path | Description |
|---|---|
| `results/<name>_<date>.csv` | Article metadata table |
| `searching_string/<name>_<date>.txt` | Log of original and final queries |
| `impact_factors.csv` | Cumulative journal impact factor cache |

### CSV columns

| Column | Description |
|---|---|
| `pmid` | PubMed ID |
| `title` | Article title |
| `doi` | DOI |
| `abstract` | Full abstract |
| `journal` | Journal name |
| `impact_factor_2yr` | 2-year mean citedness from OpenAlex |
| `publication_date` | Publication date (YYYY-MM-DD) |
| `year` | Publication year |
| `authors` | Semicolon-separated author names |
| `article_type` | Semicolon-separated publication types |
| `mesh_terms` | Semicolon-separated MeSH descriptor names |
| `keywords` | Semicolon-separated author keywords |
| `pubmed_url` | Link to PubMed record |
| `doi_url` | Link via doi.org |

### CLI reference

| Argument | Default | Description |
|---|---|---|
| `--query` | — | PubMed search string (mutually exclusive with `--query-file`) |
| `--query-file` | — | Path to a text file containing the search string |
| `--searching-name` | required | Short label used in output filenames |
| `--max-results` | 200 | Maximum records to retrieve |
| `--batch-size` | 100 | Records per API fetch call |
| `--email` | `NCBI_EMAIL` | NCBI-registered email address |
| `--api-key` | `NCBI_API_KEY` | NCBI API key |
| `--no-journal-filter` | — | Disable high-impact journal restriction |
| `--email-results` | — | Send CSV by email after writing |
| `--smtp-user` | `SMTP_USER` | SMTP sender address |
| `--smtp-password` | `SMTP_PASSWORD` | SMTP password or app password |
| `--smtp-host` | `smtp.gmail.com` | SMTP host |
| `--smtp-port` | `587` | SMTP port (STARTTLS) |
| `--to-email` | `RESULT_TO_EMAIL` | Recipient email address |

---

## Step 2 — Filter by relevance (`filter_papers.py`)

Uses the DeepSeek API to screen each paper's title and abstract against a relevance goal. Outputs an annotated CSV (all papers with relevance scores) and a filtered CSV (relevant papers only). The `impact_factor_2yr` column from OpenAlex is dropped from output — use the separately maintained `Journal_impact_factor.csv` (Clarivate JCR values) for IF-based filtering.

### Basic usage

```bash
python filter_papers.py \
    --csv CRISPR_cancer_2026-05-08.csv \
    --goal "CRISPR screens identifying cancer driver genes in human cell lines"
```

### With thinking mode (deeper reasoning, slower)

```bash
python filter_papers.py \
    --csv CRISPR_cancer_2026-05-08.csv \
    --goal "CRISPR screens identifying cancer driver genes in human cell lines" \
    --thinking \
    --reasoning-effort max
```

### Adjust confidence threshold

```bash
python filter_papers.py \
    --csv CRISPR_cancer_2026-05-08.csv \
    --goal "CRISPR screens identifying cancer driver genes in human cell lines" \
    --min-confidence 2
```

### Output

Output filenames are derived from both the CSV stem and the first 6 words of `--goal`, so different goals on the same CSV never overwrite each other:

| Path | Description |
|---|---|
| `filtered_tables/<csv_stem>__<goal_slug>_annotated.csv` | All papers with `relevant`, `confidence`, and `reason` columns added |
| `filtered_tables/<csv_stem>__<goal_slug>_filtered.csv` | Relevant papers only |

Example: `--csv CRISPR_cancer_2026-05-08.csv --goal "CRISPR screens identifying cancer driver genes"` → `CRISPR_cancer_2026-05-08__crispr_screens_identifying_cancer_driver_genes_filtered.csv`

### Confidence scale

| Score | Meaning |
|---|---|
| 1 | Possibly relevant |
| 2 | Likely relevant |
| 3 | Clearly relevant |

Papers with no abstract are passed through with `reason = no_abstract` and excluded from the filtered CSV.

### CLI reference

| Argument | Default | Description |
|---|---|---|
| `--csv` | required | CSV filename inside `results/` |
| `--goal` | required | One-sentence description of what you are looking for |
| `--model` | `deepseek-v4-flash` | DeepSeek model ID |
| `--thinking` | — | Enable thinking mode (auto-switches to `deepseek-v4-pro`) |
| `--reasoning-effort` | `high` | Thinking depth: `high` or `max` |
| `--batch-size` | 10 | Papers per API call |
| `--min-confidence` | 1 | Minimum confidence (1–3) to include in filtered CSV |

---

## Step 3 — Update impact factors (`get_impact_factors.py`)

Fetches impact factors for all journals in `results/*.csv` from the OpenAlex API and updates `impact_factors.csv`. Safe to re-run — already-cached journals are skipped.

```bash
# All CSVs in results/
python get_impact_factors.py

# Specific file
python get_impact_factors.py --csv CRISPR_cancer_2026-05-08.csv

# With email for OpenAlex polite pool (faster rate limits)
python get_impact_factors.py --email you@example.com
```

---

## Journal Filter

By default, every search is restricted to journals listed in `high_impact_journal.txt`. The file uses one journal name per line; blank lines and lines starting with `#` are ignored.

```
# High-impact journals
Nature
Science
Cell
Cancer Cell
```

The filter is appended to your query using PubMed's `[ta]` field:

```
(USER_QUERY) AND ("Nature"[ta] OR "Cell"[ta] OR ...)
```

Pass `--no-journal-filter` to skip this restriction entirely.

---

## Typical workflow

```bash
# 1. Search
python pubmed_search_to_table.py \
    --query-file searching_string/my_query.txt \
    --searching-name "my_topic" \
    --no-journal-filter \
    --max-results 500

# 2. Filter
python filter_papers.py \
    --csv my_topic_2026-05-13.csv \
    --goal "your relevance criteria here" \
    --min-confidence 2
```

The filtered CSV at `filtered_tables/my_topic_2026-05-13_filtered.csv` contains only the relevant papers, with impact factors included.
