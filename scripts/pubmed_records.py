#!/usr/bin/env python3
"""Read PubMed article records by PMID. Output JSON without assigning verdicts."""

import argparse
import json
import re
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen
import xml.etree.ElementTree as ET


EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"


def text(node):
    return "" if node is None else "".join(node.itertext()).strip()


def fields(node, keys):
    return {key: text(node.find(key)) for key in keys if text(node.find(key))}


def parse(xml):
    root = ET.fromstring(xml)
    if root.tag != "PubmedArticleSet" or root.find("ERROR") is not None:
        raise ValueError(text(root.find("ERROR")) or "Unexpected response from PubMed")
    records = {}
    for record in root.findall("PubmedArticle"):
        entry = record.find("MedlineCitation")
        if entry is None or entry.find("Article") is None:
            continue
        article = entry.find("Article")
        pmid = text(entry.find("PMID"))
        authors = article.findall("AuthorList/Author")
        records[pmid] = {
            "pmid": pmid,
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            "identifiers": {n.get("IdType"): text(n)
                            for n in record.findall("PubmedData/ArticleIdList/ArticleId")},
            "title": text(article.find("ArticleTitle")),
            "authors": [fields(a, ("LastName", "ForeName", "Initials", "Suffix",
                                   "CollectiveName")) for a in authors],
            "journal": text(article.find("Journal/Title")),
            "issue": fields(article, ("Journal/JournalIssue/Volume",
                                      "Journal/JournalIssue/Issue", "Pagination/MedlinePgn")),
            "issue_date": fields(article, ["Journal/JournalIssue/PubDate/" + k
                                           for k in ("Year", "Month", "Day", "MedlineDate")]),
            "article_dates": [dict(fields(n, ("Year", "Month", "Day")), type=n.get("DateType"))
                              for n in article.findall("ArticleDate")],
            "publication_types": [text(n) for n in article.findall("PublicationTypeList/PublicationType")],
            "abstract": [{"label": n.get("Label"), "text": text(n)}
                         for n in article.findall("Abstract/AbstractText")],
            "linked_records": [dict(fields(n, ("PMID", "RefSource", "Note")), type=n.get("RefType"))
                               for n in entry.findall("CommentsCorrectionsList/CommentsCorrections")],
        }
    return records


def fetch(ids):
    query = urlencode({"db": "pubmed", "retmode": "xml", "id": ",".join(ids),
                       "tool": "auto_research"})
    with urlopen(EFETCH + "?" + query, timeout=30) as response:
        return response.read()


def collect(ids, get=fetch):
    records, errors = {}, []
    for i in range(0, len(ids), 50):
        batch = ids[i:i + 50]
        if i:
            time.sleep(0.4)
        try:
            result = parse(get(batch))
            records.update({k: v for k, v in result.items() if k in batch})
        except (OSError, ValueError, ET.ParseError) as exc:
            errors.append({"pmids": batch, "error": str(exc)})
    return {"records": [records[k] for k in ids if k in records],
            "missing_pmids": [k for k in ids if k not in records], "errors": errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pmids", metavar="PMID", nargs="+")
    args = parser.parse_args()
    if any(not re.fullmatch(r"[1-9][0-9]*", value) for value in args.pmids):
        parser.error("Provide space-separated numeric PubMed IDs only.")
    result = collect(list(dict.fromkeys(args.pmids)))
    json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
    print()
    return 1 if result["missing_pmids"] or result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
