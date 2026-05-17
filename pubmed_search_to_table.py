# Usage example:
#   python pubmed_search_to_table.py \
#       --query "CRISPR AND cancer[MeSH]" \
#       --searching-name "CRISPR_cancer" \
#       --max-results 500 \
#       --email you@example.com \
#       --email-results \
#       --smtp-user sender@gmail.com \
#       --smtp-password "app_password" \
#       --to-email recipient@example.com
#
#   Outputs:
#     results/CRISPR_cancer_2026-05-08.csv
#     searching_string/CRISPR_cancer_2026-05-08.txt
#
# Environment variables (alternatives to CLI flags):
#   NCBI_EMAIL=you@example.com
#   NCBI_API_KEY=your_key_here
#   SMTP_USER=sender@gmail.com
#   SMTP_PASSWORD=app_password
#   RESULT_TO_EMAIL=recipient@example.com

import argparse
import os
import re
import smtplib
import sys
import time
import xml.etree.ElementTree as ET
from datetime import date
from email.message import EmailMessage

import pandas as pd
from Bio import Entrez

from get_impact_factors import fetch_and_cache


def parse_args():
    parser = argparse.ArgumentParser(
        description="Search PubMed and export article metadata to CSV."
    )
    query_group = parser.add_mutually_exclusive_group(required=True)
    query_group.add_argument("--query", help="PubMed search string")
    query_group.add_argument("--query-file", help="Path to a text file containing the PubMed search string")
    parser.add_argument("--searching-name", required=True, help="Short label for this search topic (used in output filenames)")
    parser.add_argument("--max-results", type=int, default=200, help="Max records to retrieve (default: 200)")
    parser.add_argument("--batch-size", type=int, default=100, help="Fetch batch size (default: 100)")
    parser.add_argument("--email", help="NCBI email (or set NCBI_EMAIL env var)")
    parser.add_argument("--api-key", help="NCBI API key (or set NCBI_API_KEY env var)")
    parser.add_argument(
        "--no-journal-filter",
        action="store_true",
        help="Skip the high-impact journal restriction and run the query as-is",
    )

    email_group = parser.add_argument_group("email delivery (requires --email-results)")
    email_group.add_argument("--email-results", action="store_true", help="Send the output CSV by email after writing")
    email_group.add_argument("--smtp-user", help="SMTP login address (or set SMTP_USER)")
    email_group.add_argument("--smtp-password", help="SMTP password / app password (or set SMTP_PASSWORD)")
    email_group.add_argument("--smtp-host", default="smtp.gmail.com", help="SMTP host (default: smtp.gmail.com)")
    email_group.add_argument("--smtp-port", type=int, default=587, help="SMTP port (default: 587)")
    email_group.add_argument("--to-email", help="Recipient address (or set RESULT_TO_EMAIL)")

    return parser.parse_args()


def get_text(element, path, default=""):
    node = element.find(path)
    if node is not None and node.text:
        return node.text.strip()
    return default


def parse_abstract(article):
    abstract_node = article.find(".//Abstract")
    if abstract_node is None:
        return ""
    parts = []
    for text_node in abstract_node.findall("AbstractText"):
        label = text_node.get("Label")
        text = (text_node.text or "").strip()
        if not text:
            continue
        if label:
            parts.append(f"{label}: {text}")
        else:
            parts.append(text)
    return " ".join(parts)


def parse_authors(article):
    authors = []
    for author in article.findall(".//AuthorList/Author"):
        last = get_text(author, "LastName")
        fore = get_text(author, "ForeName")
        collective = get_text(author, "CollectiveName")
        if collective:
            authors.append(collective)
        elif last:
            authors.append(f"{last} {fore}".strip())
    return "; ".join(authors)


def parse_pub_date(article):
    # Prefer PubMedPubDate with PubStatus="pubmed", fall back to ArticleDate, then JournalIssue/PubDate
    for pub_date in article.findall(".//History/PubMedPubDate"):
        if pub_date.get("PubStatus") == "pubmed":
            year = get_text(pub_date, "Year")
            month = get_text(pub_date, "Month")
            day = get_text(pub_date, "Day")
            parts = [p for p in [year, month.zfill(2) if month else "", day.zfill(2) if day else ""] if p]
            return "-".join(parts), year

    article_date = article.find(".//ArticleDate")
    if article_date is not None:
        year = get_text(article_date, "Year")
        month = get_text(article_date, "Month")
        day = get_text(article_date, "Day")
        parts = [p for p in [year, month.zfill(2) if month else "", day.zfill(2) if day else ""] if p]
        return "-".join(parts), year

    pub_date = article.find(".//Journal/JournalIssue/PubDate")
    if pub_date is not None:
        year = get_text(pub_date, "Year")
        medline_date = get_text(pub_date, "MedlineDate")
        if year:
            month = get_text(pub_date, "Month")
            parts = [p for p in [year, month] if p]
            return "-".join(parts), year
        if medline_date:
            # e.g. "2003 Nov-Dec" — extract 4-digit year
            m = re.search(r"\b(\d{4})\b", medline_date)
            extracted_year = m.group(1) if m else ""
            return medline_date, extracted_year

    return "", ""


def parse_doi(article):
    for article_id in article.findall(".//ArticleIdList/ArticleId"):
        if article_id.get("IdType") == "doi":
            return (article_id.text or "").strip()
    return ""


def parse_mesh_terms(article):
    terms = []
    for heading in article.findall(".//MeshHeadingList/MeshHeading"):
        descriptor = get_text(heading, "DescriptorName")
        if descriptor:
            terms.append(descriptor)
    return "; ".join(terms)


def parse_keywords(article):
    kws = []
    for kw in article.findall(".//KeywordList/Keyword"):
        text = (kw.text or "").strip()
        if text:
            kws.append(text)
    return "; ".join(kws)


def parse_article_types(article):
    types = []
    for pub_type in article.findall(".//PublicationTypeList/PublicationType"):
        text = (pub_type.text or "").strip()
        if text:
            types.append(text)
    return "; ".join(types)


def parse_record(pubmed_article):
    medline = pubmed_article.find("MedlineCitation")
    if medline is None:
        return None

    pmid = get_text(medline, "PMID")
    article = medline.find("Article")
    if article is None:
        return None

    title = get_text(article, "ArticleTitle")
    journal = get_text(article, ".//Journal/Title")
    abstract = parse_abstract(article)
    authors = parse_authors(medline)
    article_type = parse_article_types(article)
    mesh_terms = parse_mesh_terms(medline)
    keywords = parse_keywords(medline)

    pub_date, year = parse_pub_date(pubmed_article)
    doi = parse_doi(pubmed_article)

    pubmed_url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else ""
    doi_url = f"https://doi.org/{doi}" if doi else ""

    return {
        "pmid": pmid,
        "title": title,
        "doi": doi,
        "abstract": abstract,
        "journal": journal,
        "publication_date": pub_date,
        "year": year,
        "authors": authors,
        "article_type": article_type,
        "mesh_terms": mesh_terms,
        "keywords": keywords,
        "pubmed_url": pubmed_url,
        "doi_url": doi_url,
    }


def search_pubmed(query, max_results):
    handle = Entrez.esearch(db="pubmed", term=query, retmax=max_results)
    record = Entrez.read(handle)
    handle.close()
    pmids = record["IdList"]
    total = int(record["Count"])
    print(f"Found {total} total results; retrieving {len(pmids)}.")
    return pmids


def fetch_batch(pmid_batch):
    ids = ",".join(pmid_batch)
    handle = Entrez.efetch(db="pubmed", id=ids, rettype="xml", retmode="xml")
    xml_data = handle.read()
    handle.close()
    return xml_data


def parse_xml_batch(xml_data):
    root = ET.fromstring(xml_data)
    rows = []
    for pubmed_article in root.findall("PubmedArticle"):
        row = parse_record(pubmed_article)
        if row is not None:
            rows.append(row)
    return rows


def load_journal_filter(script_dir):
    journal_file = os.path.join(script_dir, "high_impact_journal.txt")
    if not os.path.isfile(journal_file):
        sys.exit(f"Error: journal list not found at {journal_file}. Create it or use --no-journal-filter.")
    journals = []
    with open(journal_file) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            journals.append(line)
    if not journals:
        sys.exit(f"Error: {journal_file} contains no journal entries.")
    return journals


def build_journal_clause(journals):
    terms = " OR ".join(f'"{j}"[ta]' for j in journals)
    return f"({terms})"


def safe_filename(name):
    return re.sub(r"[^\w\-]", "_", name).strip("_")


def send_results_email(args, csv_path, original_query):
    smtp_user = args.smtp_user or os.environ.get("SMTP_USER", "")
    smtp_password = args.smtp_password or os.environ.get("SMTP_PASSWORD", "")
    to_email = args.to_email or os.environ.get("RESULT_TO_EMAIL", "")

    if not smtp_user:
        sys.exit("Error: SMTP sender address is required. Use --smtp-user or set SMTP_USER.")
    if not smtp_password:
        sys.exit("Error: SMTP password is required. Use --smtp-password or set SMTP_PASSWORD.")
    if not to_email:
        sys.exit("Error: recipient address is required. Use --to-email or set RESULT_TO_EMAIL.")

    body = (
        f"Searching name : {args.searching_name}\n"
        f"Original query : {original_query}\n"
    )

    msg = EmailMessage()
    msg["Subject"] = "PubMed search results"
    msg["From"] = smtp_user
    msg["To"] = to_email
    msg.set_content(body)

    with open(csv_path, "rb") as f:
        msg.add_attachment(
            f.read(),
            maintype="text",
            subtype="csv",
            filename=os.path.basename(csv_path),
        )

    with smtplib.SMTP(args.smtp_host, args.smtp_port) as smtp:
        smtp.ehlo()
        smtp.starttls()
        smtp.login(smtp_user, smtp_password)
        smtp.send_message(msg)

    print(f"Results emailed to {to_email}")


def main():
    args = parse_args()

    email = args.email or os.environ.get("NCBI_EMAIL", "")
    if not email:
        sys.exit("Error: NCBI email is required. Use --email or set NCBI_EMAIL.")

    api_key = args.api_key or os.environ.get("NCBI_API_KEY", "")

    Entrez.email = email
    if api_key:
        Entrez.api_key = api_key

    today = date.today().isoformat()
    stem = f"{safe_filename(args.searching_name)}_{today}"

    results_dir = "results"
    strings_dir = "searching_string"
    os.makedirs(results_dir, exist_ok=True)
    os.makedirs(strings_dir, exist_ok=True)

    csv_path = os.path.join(results_dir, f"{stem}.csv")
    txt_path = os.path.join(strings_dir, f"{stem}.txt")

    script_dir = os.path.dirname(os.path.abspath(__file__))

    if args.query_file:
        if not os.path.isfile(args.query_file):
            sys.exit(f"Error: query file not found: {args.query_file}")
        with open(args.query_file) as f:
            original_query = f.read().strip()
    else:
        original_query = args.query

    if args.no_journal_filter:
        final_query = original_query
    else:
        journals = load_journal_filter(script_dir)
        journal_clause = build_journal_clause(journals)
        final_query = f"({original_query}) AND {journal_clause}"

    print(f"Original query : {original_query}")
    print(f"Final PubMed query : {final_query}")

    with open(txt_path, "w") as f:
        f.write(f"Original query: {original_query}\n")
        f.write(f"Final query:    {final_query}\n")
    print(f"Saved search string to {txt_path}")

    pmids = search_pubmed(final_query, args.max_results)

    columns = [
        "pmid", "title", "doi", "abstract", "journal", "impact_factor_2yr",
        "publication_date", "year", "authors", "article_type",
        "mesh_terms", "keywords", "pubmed_url", "doi_url",
    ]

    if not pmids:
        print("No results found. Writing empty CSV.")
        pd.DataFrame(columns=columns).to_csv(csv_path, index=False)
        if args.email_results:
            send_results_email(args, csv_path, original_query)
        return

    rows = []
    total = len(pmids)
    batch_size = args.batch_size
    delay = 0.34 if not api_key else 0.11  # respect NCBI rate limits

    for start in range(0, total, batch_size):
        batch = pmids[start: start + batch_size]
        end = min(start + batch_size, total)
        print(f"Fetching records {start + 1}–{end} of {total}...")
        xml_data = fetch_batch(batch)
        rows.extend(parse_xml_batch(xml_data))
        if end < total:
            time.sleep(delay)

    df = pd.DataFrame(rows)

    print("\nFetching journal impact factors...")
    journals = set(df["journal"].str.strip().unique())
    if_map = fetch_and_cache(journals, email=email)
    df["impact_factor_2yr"] = df["journal"].map(lambda j: if_map.get(j.strip(), ""))

    df = df.reindex(columns=columns)
    df.to_csv(csv_path, index=False)
    print(f"Wrote {len(df)} records to {csv_path}")

    if args.email_results:
        send_results_email(args, csv_path, original_query)


if __name__ == "__main__":
    main()
