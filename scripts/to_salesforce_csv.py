#!/usr/bin/env python3
"""
(An `email` input column is accepted but never exported.)
to_salesforce_csv.py — turn a scored sweep into a Salesforce-importable Lead CSV.

Reads a sweep CSV (the format in examples/leads.input.csv) and writes a CSV whose headers
are Salesforce Lead API names, so the Data Import Wizard auto-maps them. Pure stdlib.

Input columns (header row, any order; extras ignored):
  company, first, last, title, industry, signal, pain, wedge, channel, score, tier, next_action, email

Usage:
  python3 to_salesforce_csv.py leads.input.csv                 # writes <input>.salesforce.csv
  python3 to_salesforce_csv.py leads.input.csv -o out.csv      # explicit output
  python3 to_salesforce_csv.py leads.input.csv --no-custom     # standard fields only (no __c)

See templates/crm-salesforce.md for the field mapping and the one-time custom-field setup.
"""
from __future__ import annotations
import argparse
import csv
import os
import sys

# tier -> Salesforce standard Rating picklist
RATING = {"A": "Hot", "B": "Warm", "C": "Cold", "KILL": "Cold"}

STANDARD = ["Company", "FirstName", "LastName", "Title", "Industry",
            "LeadSource", "Rating", "Status", "Description"]
CUSTOM = ["Score__c", "Tier__c", "Signal__c", "Channel__c", "Next_Action__c"]


def split_name(row: dict) -> tuple[str, str]:
    first = (row.get("first") or "").strip()
    last = (row.get("last") or "").strip()
    if last:
        return first, last
    # fall back to splitting a single "person"/"name" field on the last space
    full = (row.get("person") or row.get("name") or "").strip()
    if not full:
        return first, "(unknown)"          # Salesforce requires LastName
    parts = full.split()
    return " ".join(parts[:-1]), parts[-1]


def to_lead(row: dict, with_custom: bool) -> dict:
    first, last = split_name(row)
    tier = (row.get("tier") or "").strip().upper()
    signal = (row.get("signal") or "").strip()
    pain = (row.get("pain") or "").strip()
    wedge = (row.get("wedge") or "").strip()
    desc_bits = [b for b in (signal, f"Pain: {pain}" if pain else "",
                             f"Wedge: {wedge}" if wedge else "") if b]
    lead = {
        "Company": (row.get("company") or "").strip(),
        "FirstName": first,
        "LastName": last,
        "Title": (row.get("title") or "").strip(),
        "Industry": (row.get("industry") or "").strip(),
        "LeadSource": "Client-Sourcing Sweep",
        "Rating": RATING.get(tier, ""),
        "Status": "Open - Not Contacted",
        "Description": " — ".join(desc_bits),
    }
    if with_custom:
        lead.update({
            "Score__c": (row.get("score") or "").strip(),
            "Tier__c": tier,
            "Signal__c": signal,
            "Channel__c": (row.get("channel") or "").strip(),
            "Next_Action__c": (row.get("next_action") or "").strip(),
        })
    return lead


def main() -> int:
    p = argparse.ArgumentParser(description="Sweep CSV -> Salesforce Lead CSV.")
    p.add_argument("input", help="path to the sweep CSV")
    p.add_argument("-o", "--output", help="output path (default: <input>.salesforce.csv)")
    p.add_argument("--no-custom", action="store_true", help="standard Lead fields only")
    a = p.parse_args()

    if not os.path.exists(a.input):
        print(f"input not found: {a.input}", file=sys.stderr)
        return 1

    out = a.output or (os.path.splitext(a.input)[0] + ".salesforce.csv")
    norm_out = os.path.normpath(out).replace(os.sep, "/")
    if norm_out.startswith("examples/") or "/examples/" in f"/{norm_out}":
        print("refusing to write into examples/: that path is committed to a public repo. "
              "Real prospect exports are private — write elsewhere (gitignored as *.salesforce.csv).",
              file=sys.stderr)
        return 1
    cols = STANDARD + ([] if a.no_custom else CUSTOM)

    with open(a.input, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    leads = [to_lead(r, not a.no_custom) for r in rows if (r.get("company") or "").strip()]

    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(leads)

    print(f"wrote {len(leads)} leads -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
