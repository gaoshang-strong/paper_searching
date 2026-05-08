# Paper Searching

A command-line tool to search PubMed and export article metadata to a CSV file.

## Features

- Search PubMed with any query string
- Optionally restrict results to a curated list of high-impact journals
- Outputs structured CSV with rich metadata (title, abstract, authors, DOI, MeSH terms, keywords, etc.)
- Saves the search query to a log file for reproducibility
- Optionally emails the CSV as an attachment via SMTP

## Requirements

```bash
pip install biopython pandas
```

## Setup

Set your NCBI email (required by NCBI for all API use):

```bash
export NCBI_EMAIL=you@example.com
```

Optionally set an NCBI API key for higher rate limits (10 req/s vs 3 req/s):

```bash
export NCBI_API_KEY=your_key_here
```

## Journal Filter

By default, every search is restricted to journals listed in `high_impact_journal.txt` (same folder as the script). The file uses one journal name per line; blank lines and lines starting with `#` are ignored.

```
# High-impact journals
Nature
Science
Cell
Cancer Cell
Immunity
Nature Medicine
```

The filter is appended to your query using PubMed's `[ta]` field:

```
(USER_QUERY) AND ("Nature"[ta] OR "Cell"[ta] OR ...)
```

Pass `--no-journal-filter` to skip this restriction entirely.

## Usage

### Basic

```bash
python pubmed_search_to_table.py \
    --query "CRISPR AND cancer[MeSH]" \
    --searching-name "CRISPR_cancer"
```

### Without journal filter

```bash
python pubmed_search_to_table.py \
    --query "CRISPR AND cancer[MeSH]" \
    --searching-name "CRISPR_cancer" \
    --no-journal-filter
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

## Output

| Path | Description |
|---|---|
| `results/<name>_<date>.csv` | Article metadata table |
| `searching_string/<name>_<date>.txt` | Log of original and final queries |

### CSV columns

| Column | Description |
|---|---|
| `pmid` | PubMed ID |
| `title` | Article title |
| `doi` | DOI |
| `abstract` | Full abstract (structured abstracts joined with labels) |
| `journal` | Journal name |
| `publication_date` | Publication date (YYYY-MM-DD) |
| `year` | Publication year |
| `authors` | Semicolon-separated author names |
| `article_type` | Semicolon-separated publication types |
| `mesh_terms` | Semicolon-separated MeSH descriptor names |
| `keywords` | Semicolon-separated author keywords |
| `pubmed_url` | Link to PubMed record |
| `doi_url` | Link via doi.org |

## CLI Reference

| Argument | Default | Description |
|---|---|---|
| `--query` | required | PubMed search string |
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
