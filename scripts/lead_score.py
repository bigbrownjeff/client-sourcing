#!/usr/bin/env python3
"""
lead_score.py — qualify a consulting lead against the ICP.

Scores four axes 0-5 and returns a weighted 0-100 score plus a tier and a
recommended next action. Pure stdlib, no dependencies.

Axes:
  fit     How well the company/role matches the ICP (segment, domain, problem shape).
  budget  Likelihood they can pay a senior rate (stage, funding, company size).
  timing  How acute the trigger is right now (just raised, just lost a leader, launch).
  edge    How uniquely *you* are the answer vs. a generic consultant (your receipts hit).

Weights reflect outbound reality: timing and edge break ties, fit gates everything,
budget keeps you from chasing the unfundable.

Usage:
  # interactive
  python3 lead_score.py

  # one-shot
  python3 lead_score.py --fit 5 --budget 4 --timing 5 --edge 5 \
      --company "Acme" --note "Series B, new CDO, PII exposure"

  # batch from CSV with columns: company,fit,budget,timing,edge,note
  python3 lead_score.py --csv leads.csv
"""
from __future__ import annotations
import argparse
import csv
import sys

WEIGHTS = {"fit": 0.30, "budget": 0.20, "timing": 0.25, "edge": 0.25}
MAX_PER_AXIS = 5


def score(fit: float, budget: float, timing: float, edge: float) -> float:
    axes = {"fit": fit, "budget": budget, "timing": timing, "edge": edge}
    for name, v in axes.items():
        if not (0 <= v <= MAX_PER_AXIS):
            raise ValueError(f"{name} must be 0..{MAX_PER_AXIS}, got {v}")
    raw = sum(WEIGHTS[a] * v for a, v in axes.items())  # 0..5
    return round(raw / MAX_PER_AXIS * 100, 1)           # 0..100


def tier(total: float, fit: float, budget: float) -> tuple[str, str]:
    """Return (tier, recommended action). Hard gates override the raw score."""
    if fit <= 2:
        return "KILL", "Off-ICP. Don't spend a value artifact. Archive."
    if budget <= 1:
        return "KILL", "Can't pay a senior rate. Park until a funding/stage signal changes."
    if total >= 75:
        return "A", "Make the value-first artifact, then a personalized direct touch this week."
    if total >= 50:
        return "B", "Warm it up: find a mutual for an intro, or wait for a sharper trigger."
    return "C", "Low priority. Add to nurture; re-score only on a fresh signal."


def render(company: str, fit, budget, timing, edge, note: str) -> str:
    total = score(fit, budget, timing, edge)
    t, action = tier(total, fit, budget)
    head = f"{company or '(unnamed lead)'} — {total}/100  [{t}]"
    bar = f"  fit {fit}  budget {budget}  timing {timing}  edge {edge}"
    line = f"  → {action}"
    extra = f"  note: {note}" if note else ""
    return "\n".join([head, bar, line] + ([extra] if extra else []))


def run_csv(path: str) -> int:
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            try:
                total = score(float(r["fit"]), float(r["budget"]),
                              float(r["timing"]), float(r["edge"]))
                t, action = tier(total, float(r["fit"]), float(r["budget"]))
            except (KeyError, ValueError) as e:
                print(f"skip row {r.get('company','?')}: {e}", file=sys.stderr)
                continue
            rows.append((total, t, r.get("company", ""), action, r.get("note", "")))
    rows.sort(reverse=True)  # highest score first
    print(f"{'SCORE':>6}  {'TIER':<4}  {'COMPANY':<28}  ACTION")
    print("-" * 96)
    for total, t, company, action, note in rows:
        print(f"{total:>6}  {t:<4}  {company[:28]:<28}  {action}")
    return 0


def prompt(label: str) -> float:
    while True:
        try:
            return float(input(f"{label} (0-5): ").strip())
        except ValueError:
            print("  enter a number 0-5")


def main() -> int:
    p = argparse.ArgumentParser(description="Qualify a consulting lead against the ICP.")
    p.add_argument("--fit", type=float)
    p.add_argument("--budget", type=float)
    p.add_argument("--timing", type=float)
    p.add_argument("--edge", type=float)
    p.add_argument("--company", default="")
    p.add_argument("--note", default="")
    p.add_argument("--csv", help="batch-score a CSV (company,fit,budget,timing,edge,note)")
    a = p.parse_args()

    if a.csv:
        return run_csv(a.csv)

    if None in (a.fit, a.budget, a.timing, a.edge):
        print("Score 0 (no) to 5 (perfect). See references/positioning.md for the ICP.\n")
        a.company = a.company or input("Company/lead: ").strip()
        a.fit = a.fit if a.fit is not None else prompt("fit    (ICP match)")
        a.budget = a.budget if a.budget is not None else prompt("budget (can pay senior rate)")
        a.timing = a.timing if a.timing is not None else prompt("timing (trigger acuteness)")
        a.edge = a.edge if a.edge is not None else prompt("edge   (only-you fit)")
        a.note = a.note or input("note (optional): ").strip()
        print()

    print(render(a.company, a.fit, a.budget, a.timing, a.edge, a.note))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
