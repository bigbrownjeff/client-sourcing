#!/usr/bin/env python3
"""
network_pass.py — score leads by LinkedIn network closeness. Pure stdlib.

Reads your LinkedIn Connections export (Settings & Privacy -> Data privacy ->
"Get a copy of your data" -> Connections) and a leads CSV (must have a
`company` column). Outputs closeness + a network-path note per lead.

PRIVACY RULES (enforced here, mirrored in SKILL.md):
  * The Email Address column is DROPPED at ingest and never read, stored, or printed.
  * Output contains names + titles only — treat it as private; never commit it,
    never paste it into outreach, and NEVER add real network data to this repo.
  * Connections.csv itself is gitignored. Keep it out of any repo.

Closeness rubric (0-6, capped):
  1st-degree whose title matches the buyer keywords ... 5.0
  1st-degree senior (VP+/Director/founder) inside ..... 3.0
  1st-degree junior inside ............................ 1.5
  (2nd-degree cannot be derived from the export — collect it manually or via a
   human-supervised browser pass, then supply --second-degree, a CSV with
   columns: company,closeness,path. Typical values: C-suite 1.5, present 1.0,
   +0.5 dense. The export only knows your 1st-degree graph.
   NAME IT *.local.csv (e.g. second-degree.local.csv) — that suffix is gitignored.)

Final rank elsewhere: score * (1 + closeness/4)  (see lead_score.py --closeness)

Usage:
  python3 network_pass.py --connections Connections.csv --leads leads.csv \
      [--buyer-keywords "enrollment,marketing ops"] [--second-degree second-degree.local.csv]

Company matching is conservative: normalized exact match, else containment with
length >= 5 — every containment match is flagged VERIFY (e.g. "Pace" vs "SpaceX"
must never silently match). Human-verify every path before outreach.
"""
from __future__ import annotations
import argparse, csv, re, sys

SENIOR = ("chief","ceo","cto","cio","ciso","cmo","cfo","coo","founder","co-founder","owner",
          "president","vp","vice president","svp","evp","head of","director","general manager",
          "managing director","partner","principal")

def norm(s: str) -> str:
    s = re.sub(r"[^a-z0-9 ]", " ", (s or "").lower())
    s = re.sub(r"\b(inc|llc|ltd|corp|corporation|group|co|company|the)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def read_connections(path: str):
    lines = open(path, encoding="utf-8-sig").read().splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if l.startswith("First Name"))
    except StopIteration:
        sys.exit("not a LinkedIn Connections export (no 'First Name' header)")
    out = []
    for r in csv.DictReader(lines[start:]):
        for col in ("Email Address", "URL", "Connected On"):  # privacy: dropped at ingest, never used
            r.pop(col, None)
        if r.get("Company") or r.get("Position"):
            out.append(r)
    return out

def match(company_norm: str, conn_company_norm: str):
    if not company_norm or not conn_company_norm:
        return None
    if company_norm == conn_company_norm:
        return "exact"
    if len(conn_company_norm) >= 5 and (conn_company_norm in company_norm or company_norm in conn_company_norm):
        return "verify"
    return None

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--connections", required=True)
    p.add_argument("--leads", required=True)
    p.add_argument("--buyer-keywords", default="", help="comma-separated title fragments that mark THE buyer")
    p.add_argument("--second-degree", help="optional manually-collected CSV: company,closeness,path")
    p.add_argument("--out", default="network.local.csv")
    a = p.parse_args()
    if not a.out.endswith(".local.csv"):
        sys.exit(f"refusing to write '{a.out}': output contains real names/titles (PII). "
                 "Use a *.local.csv name — that suffix is gitignored (see SKILL.md guardrails).")

    conns = read_connections(a.connections)
    buyer_kw = [k.strip().lower() for k in a.buyer_keywords.split(",") if k.strip()]
    leads = list(csv.DictReader(open(a.leads, newline="", encoding="utf-8")))
    second = {}
    if a.second_degree:
        for r in csv.DictReader(open(a.second_degree, newline="", encoding="utf-8")):
            second[norm(r["company"])] = (float(r["closeness"]), r.get("path", "2nd-degree (manual)"))

    rows = []
    for lead in leads:
        co, co_n = lead["company"], norm(lead["company"])
        closeness, paths = 0.0, []
        for c in conns:
            m = match(co_n, norm(c.get("Company", "")))
            if not m:
                continue
            title = (c.get("Position") or "").lower()
            name = f"{c.get('First Name','')} {c.get('Last Name','')}".strip()
            if buyer_kw and any(k in title for k in buyer_kw):
                pts, label = 5.0, "1st (buyer)"
            elif any(s in title for s in SENIOR):
                pts, label = 3.0, "1st (senior)"
            else:
                pts, label = 1.5, "1st"
            closeness = max(closeness, pts)
            paths.append(f"{label}: {name} — {c.get('Position','')}" + (" [VERIFY match]" if m == "verify" else ""))
        if co_n in second:
            pts2, path2 = second[co_n]
            closeness = min(6.0, max(closeness, 0) + pts2) if paths else max(closeness, pts2)
            paths.append(path2)
        rows.append({"company": co, "closeness": round(min(closeness, 6.0), 1),
                     "network_path": " | ".join(paths) or "—"})

    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["company", "closeness", "network_path"])
        w.writeheader(); w.writerows(rows)
    hit = sum(1 for r in rows if r["closeness"] > 0)
    print(f"{len(rows)} leads scored; {hit} with a network path -> {a.out}")
    print("Reminder: VERIFY-flagged matches and all paths need a human check before outreach. Output is private.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
