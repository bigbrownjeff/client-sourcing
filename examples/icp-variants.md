# Worked example — same leads, two positionings, different pipeline

The point of this example: **your ICP is an input, not a constant.** Feed the same three leads through
two different positionings and the ranking reorders — including one lead that's an A-tier "go" under
one practice and an auto-`KILL` under the other. All numbers below are produced by
`scripts/lead_score.py` (weights: fit 30% · budget 20% · timing 25% · edge 25%; hard gates on fit/budget).

## The three leads (all fictional)

- **NorthLoop Health** — Series B telehealth, $40M, scaling a HIPAA AI clinician.
- **Falcon Credit** — fintech, Series B, new model-risk mandate on AI underwriting.
- **Tidewater Retail** — Series C marketplace, new CMO, post-iOS measurement pain.

Budget and timing are roughly equal across all three (all recently funded, all moving now). What
changes between the two runs is **fit** and **edge** — because those are judged *against the practice's
ICP and receipts*, which is exactly the input we're varying.

## Lens A — a privacy & AI-governance practice

| Lead | fit | budget | timing | edge | **Score** | Tier |
|---|:--:|:--:|:--:|:--:|:--:|:--:|
| NorthLoop Health | 5 | 5 | 4 | 5 | **95** | A |
| Falcon Credit | 5 | 5 | 4 | 4 | **90** | A |
| Tidewater Retail | 3 | 5 | 4 | 2 | **68** | B |

Healthcare-AI privacy and model-fairness are dead center; the marketplace measurement lead is real
but off-thesis, so it drops to a "warm it up" B.

## Lens B — a growth & marketing-analytics practice

| Lead | fit | budget | timing | edge | **Score** | Tier |
|---|:--:|:--:|:--:|:--:|:--:|:--:|
| Tidewater Retail | 5 | 5 | 5 | 4 | **95** | A |
| NorthLoop Health | 3 | 5 | 4 | 2 | **68** | B |
| Falcon Credit | 2 | 5 | 4 | 2 | **62** | KILL |

Now the measurement lead is the whole pitch. NorthLoop slides to a B, and Falcon trips the **fit gate**
(fit ≤ 2 → `KILL` regardless of the 62) — because fintech underwriting isn't something a marketing
practice should be spending a value-first artifact on.

## The reorder, side by side

| Lead | Lens A | Lens B | What moved |
|---|:--:|:--:|---|
| NorthLoop Health | **95 · A** | 68 · B | #1 → mid-pack |
| Falcon Credit | **90 · A** | 62 · **KILL** | go → don't-bother |
| Tidewater Retail | 68 · B | **95 · A** | warm → #1 |

Same companies, same week, same raises. The pipeline is different because the *practice* is different.
The lesson: dial in `references/positioning.md` first — the scorer only ever reflects the ICP you give it.

## Reproduce it

```bash
# Lens A
printf 'company,fit,budget,timing,edge\nNorthLoop Health,5,5,4,5\nFalcon Credit,5,5,4,4\nTidewater Retail,3,5,4,2\n' > /tmp/lensA.csv
python3 scripts/lead_score.py --csv /tmp/lensA.csv

# Lens B
printf 'company,fit,budget,timing,edge\nTidewater Retail,5,5,5,4\nNorthLoop Health,3,5,4,2\nFalcon Credit,2,5,4,2\n' > /tmp/lensB.csv
python3 scripts/lead_score.py --csv /tmp/lensB.csv
```

The Lens-A run is captured two ways: `examples/leads.scored.csv` (scorer columns, for
`lead_score.py --csv`) and `examples/leads.input.csv` (richer columns, for `to_salesforce_csv.py`,
which produces `examples/leads.salesforce.csv`). It's also rendered as `templates/digest.html` and
`templates/salesforce-view.html`.
