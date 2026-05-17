from __future__ import annotations

import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

import pandas as pd
from Bio import Entrez

from .strategy import Strategy

COLUMNS = [
    "pmid", "title", "doi", "abstract", "journal",
    "publication_date", "year", "authors", "article_type",
    "mesh_terms", "keywords", "pubmed_url", "doi_url",
]

# high_impact_journal.txt lives next to the engine/ package
_JOURNAL_FILE = Path(__file__).parent.parent / "high_impact_journal.txt"


def _get_text(element, path, default=""):
    node = element.find(path)
    if node is not None and node.text:
        return node.text.strip()
    return default


def _parse_abstract(article):
    node = article.find(".//Abstract")
    if node is None:
        return ""
    parts = []
    for text_node in node.findall("AbstractText"):
        label = text_node.get("Label")
        text = (text_node.text or "").strip()
        if not text:
            continue
        parts.append(f"{label}: {text}" if label else text)
    return " ".join(parts)


def _parse_authors(article):
    authors = []
    for author in article.findall(".//AuthorList/Author"):
        collective = _get_text(author, "CollectiveName")
        if collective:
            authors.append(collective)
        else:
            last = _get_text(author, "LastName")
            fore = _get_text(author, "ForeName")
            if last:
                authors.append(f"{last} {fore}".strip())
    return "; ".join(authors)


def _parse_pub_date(article):
    for pub_date in article.findall(".//History/PubMedPubDate"):
        if pub_date.get("PubStatus") == "pubmed":
            year = _get_text(pub_date, "Year")
            month = _get_text(pub_date, "Month")
            day = _get_text(pub_date, "Day")
            parts = [p for p in [year, month.zfill(2) if month else "", day.zfill(2) if day else ""] if p]
            return "-".join(parts), year

    article_date = article.find(".//ArticleDate")
    if article_date is not None:
        year = _get_text(article_date, "Year")
        month = _get_text(article_date, "Month")
        day = _get_text(article_date, "Day")
        parts = [p for p in [year, month.zfill(2) if month else "", day.zfill(2) if day else ""] if p]
        return "-".join(parts), year

    pub_date = article.find(".//Journal/JournalIssue/PubDate")
    if pub_date is not None:
        year = _get_text(pub_date, "Year")
        medline_date = _get_text(pub_date, "MedlineDate")
        if year:
            month = _get_text(pub_date, "Month")
            parts = [p for p in [year, month] if p]
            return "-".join(parts), year
        if medline_date:
            m = re.search(r"\b(\d{4})\b", medline_date)
            return medline_date, (m.group(1) if m else "")

    return "", ""


def _parse_doi(article):
    for article_id in article.findall(".//ArticleIdList/ArticleId"):
        if article_id.get("IdType") == "doi":
            return (article_id.text or "").strip()
    return ""


def _parse_record(pubmed_article):
    medline = pubmed_article.find("MedlineCitation")
    if medline is None:
        return None
    pmid = _get_text(medline, "PMID")
    article = medline.find("Article")
    if article is None:
        return None

    pub_date, year = _parse_pub_date(pubmed_article)
    doi = _parse_doi(pubmed_article)

    mesh_terms = "; ".join(
        _get_text(h, "DescriptorName")
        for h in medline.findall(".//MeshHeadingList/MeshHeading")
        if _get_text(h, "DescriptorName")
    )
    keywords = "; ".join(
        (kw.text or "").strip()
        for kw in medline.findall(".//KeywordList/Keyword")
        if (kw.text or "").strip()
    )
    article_type = "; ".join(
        (pt.text or "").strip()
        for pt in article.findall(".//PublicationTypeList/PublicationType")
        if (pt.text or "").strip()
    )

    return {
        "pmid": pmid,
        "title": _get_text(article, "ArticleTitle"),
        "doi": doi,
        "abstract": _parse_abstract(article),
        "journal": _get_text(article, ".//Journal/Title"),
        "publication_date": pub_date,
        "year": year,
        "authors": _parse_authors(medline),
        "article_type": article_type,
        "mesh_terms": mesh_terms,
        "keywords": keywords,
        "pubmed_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
        "doi_url": f"https://doi.org/{doi}" if doi else "",
    }


def _load_journal_filter() -> list[str]:
    if not _JOURNAL_FILE.exists():
        sys.exit(f"Error: journal list not found at {_JOURNAL_FILE}.")
    journals = [
        line.strip()
        for line in _JOURNAL_FILE.read_text().splitlines()
        if line.strip() and not line.startswith("#")
    ]
    if not journals:
        sys.exit(f"Error: {_JOURNAL_FILE} contains no journal entries.")
    return journals


def _build_query(strategy: Strategy) -> str:
    query = strategy.pubmed_query
    if not strategy.use_journal_filter:
        return query
    journals = _load_journal_filter()
    clause = " OR ".join(f'"{j}"[ta]' for j in journals)
    return f"({query}) AND ({clause})"


def run_search(
    strategy: Strategy,
    email: str,
    api_key: str = "",
    batch_size: int = 100,
) -> Path:
    """Search PubMed using the strategy and write results CSV. Returns the CSV path."""
    if not strategy.pubmed_query:
        sys.exit("Error: search.pubmed_query is empty in the strategy YAML.")

    Entrez.email = email
    if api_key:
        Entrez.api_key = api_key

    strategy.make_dirs()

    today = date.today().isoformat()
    safe_name = re.sub(r"[^\w\-]", "_", strategy.name).strip("_")
    csv_path = strategy.results_dir / f"{safe_name}_{today}.csv"
    query_log_path = strategy.results_dir / f"{safe_name}_{today}_query.txt"

    final_query = _build_query(strategy)

    preview = final_query[:200] + ("..." if len(final_query) > 200 else "")
    print(f"Query: {preview}")

    query_log_path.write_text(
        f"Original query:\n{strategy.pubmed_query}\n\nFinal query:\n{final_query}\n"
    )
    print(f"Query log → {query_log_path}")

    handle = Entrez.esearch(db="pubmed", term=final_query, retmax=strategy.max_results)
    record = Entrez.read(handle)
    handle.close()
    pmids = record["IdList"]
    total_found = int(record["Count"])
    print(f"Found {total_found} total; retrieving {len(pmids)}.")

    if not pmids:
        print("No results. Writing empty CSV.")
        pd.DataFrame(columns=COLUMNS).to_csv(csv_path, index=False)
        return csv_path

    rows = []
    delay = 0.11 if api_key else 0.34

    for start in range(0, len(pmids), batch_size):
        batch = pmids[start: start + batch_size]
        end = min(start + batch_size, len(pmids))
        print(f"Fetching {start + 1}–{end} of {len(pmids)}...")
        ids = ",".join(batch)
        handle = Entrez.efetch(db="pubmed", id=ids, rettype="xml", retmode="xml")
        xml_data = handle.read()
        handle.close()
        root = ET.fromstring(xml_data)
        for pubmed_article in root.findall("PubmedArticle"):
            row = _parse_record(pubmed_article)
            if row is not None:
                rows.append(row)
        if end < len(pmids):
            time.sleep(delay)

    df = pd.DataFrame(rows).reindex(columns=COLUMNS)
    df.to_csv(csv_path, index=False)
    print(f"Wrote {len(df)} records → {csv_path}")
    return csv_path
