#!/usr/bin/env python3
"""Prepare or validate a three-stage citation worksheet. No network or manuscript edits."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from pathlib import Path
import re
import sys


PAIRS = ["id", "location", "reference", "claim", "reported_numbers"]
STAGES = ("PubMed", "Scite", "Publisher")
CHECKS = PAIRS + ["stage", "access", "source", "locator", "identity", "numbers",
                  "observed", "support", "evidence", "notices", "date"]
OPTIONS = {
    "access": {"full_text", "excerpt", "abstract", "metadata", "not_found", "unavailable"},
    "identity": {"match", "metadata_error", "wrong_work", "unverified"},
    "numbers": {"match", "rounded", "derived", "mismatch", "unverified", "na"},
    "support": {"supported", "partial", "contradicted", "unsupported", "unverified", "na"},
}


def read(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if not reader.fieldnames or sorted(reader.fieldnames) != sorted(fields):
            raise ValueError(f"{path.name} needs columns {','.join(fields)}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name} line {reader.line_num} has the wrong field count")
            yield {k: v.strip() for k, v in row.items()}


def inventory(path):
    pairs = {}
    for row in read(path, PAIRS):
        key = row["id"]
        if not all(row.values()) or key in pairs:
            raise ValueError(f"Missing inventory data or duplicate ID {key!r}")
        if row["claim"] == "na" and row["reported_numbers"] != "na":
            raise ValueError(f"{key} has numbers without a claim")
        pairs[key] = row
    if not pairs:
        raise ValueError("Empty inventory")
    return pairs


def prepare(pairs, path):
    with path.open("x", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=CHECKS)
        writer.writeheader()
        for pair in pairs.values():
            for stage in STAGES:
                row = dict(pair, stage=stage)
                if pair["reported_numbers"] == "na":
                    row["numbers"] = "na"
                if pair["claim"] == "na":
                    row["support"] = "na"
                writer.writerow(row)


def assess(row):
    for field, options in OPTIONS.items():
        if row[field] not in options:
            yield f"invalid {field} {row[field]!r}"
    for field in ("source", "locator", "evidence", "notices"):
        if not row[field] or row[field] == "na":
            yield f"missing {field}"
    try:
        if date.fromisoformat(row["date"]).isoformat() != row["date"]:
            raise ValueError
    except ValueError:
        yield "use YYYY-MM-DD for date"

    absent = row["access"] in {"unavailable", "not_found"}
    if absent and row["identity"] != "unverified":
        yield "missing record requires unverified identity"
    if not absent and not re.match(r"(?i)^(?:https?://[^\s/]+|10\.\d{4,9}/\S+)", row["source"]):
        yield "provide a record link or DOI"
    indirect = (absent or row["access"] == "metadata" or
                row["identity"] in {"wrong_work", "unverified"})
    for field, original in (("numbers", "reported_numbers"), ("support", "claim")):
        if (row[field] == "na") != (row[original] == "na"):
            yield f"{field} uses na inconsistently with {original}"
        if indirect and row[field] not in {"unverified", "na"}:
            yield f"{field} requires direct evidence from the intended work"
    if row["numbers"] not in {"na", "unverified"} and not re.search(r"\d", row["observed"]):
        yield "record the source numbers in observed"
    if row["support"] == "unsupported" and row["access"] != "full_text":
        yield "insufficient access to infer lack of support from silence"


def validate(pairs, rows):
    seen = defaultdict(list)
    errors = []
    for row in rows:
        key, stage = row["id"], row["stage"]
        tag = f"{key} / {stage}"
        if key not in pairs or stage not in STAGES:
            errors.append(f"{tag} is outside the inventory or stage list")
            continue
        if any(row[k] != pairs[key][k] for k in PAIRS):
            errors.append(f"{tag} differs from the original inventory")
        seen[key].append(stage)
        errors.extend(f"{tag} {error}" for error in assess(row))
    for key in pairs:
        if tuple(seen[key]) != STAGES:
            errors.append(f"{key} needs PubMed, Scite, Publisher in order, found {seen[key]}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["init", "check"])
    parser.add_argument("pairs", type=Path)
    parser.add_argument("checks", type=Path)
    args = parser.parse_args()
    try:
        pairs = inventory(args.pairs)
        if args.operation == "init":
            prepare(pairs, args.checks)
            print(f"Created {len(pairs) * len(STAGES)} rows in {args.checks}")
            return 0
        rows = list(read(args.checks, CHECKS))
        errors = validate(pairs, rows)
        if errors:
            for error in errors:
                print(error, file=sys.stderr)
            return 1
        print(f"Worksheet consistent for {len(pairs)} pairs. Evidence still requires review.")
        for stage in STAGES:
            subset = [row for row in rows if row["stage"] == stage]
            print(stage, {field: dict(Counter(row[field] for row in subset)) for field in OPTIONS})
        return 0
    except (OSError, ValueError, csv.Error) as exc:
        print(exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
