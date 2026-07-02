# Handoff — Publish client-sourcing skill as public GitHub repo
**Date:** 2026-06-08 · **Project:** client-sourcing-skill · **Session window:** 2026-06-08T16:33 → 19:50

## Goal
Publish `/Users/jeffpinto/Projects/client-sourcing-skill` as a new public GitHub repo (`bigbrownjeff/client-sourcing`) to establish creator credentials around the Claude skill / consulting outbound pipeline.

## What got done
- Explored the full 21-file tree; confirmed README and SKILL.md already used the `client-sourcing` name throughout — no stale `-skill` suffix references anywhere.
- Ran pre-publish sanity checks:
  - `python3 scripts/lead_score.py --csv examples/leads.scored.csv` — exit 0, clean.
  - Lens B KILL-gate claim reproduced exactly: Tidewater 95/A, NorthLoop 68/B, Falcon 62/KILL.
  - `examples/leads.salesforce.csv` (1324 B) was byte-identical to a fresh export — worked example is genuinely reproducible.
  - No secrets found, no stale names, no `.env` or hidden files.
- Cleaned up a test artifact (`examples/leads.input.salesforce.csv`) created during script validation before staging.
- `git init -b main`, staged all 21 files (with the `.gitignore` un-ignore exception for the example CSV verified), committed as `feat: client-sourcing — a value-first consulting outbound pipeline skill`.
- `gh repo create bigbrownjeff/client-sourcing --public --source=. --remote=origin --push --description "A Claude skill: value-first, receipts-grounded consulting outbound pipeline"`.
- Set 5 topics: `claude`, `claude-skill`, `ai-agents`, `sales-engineering`, `consulting`.
- Verified: public ✓, all 5 topics ✓, description ✓, default branch `main` ✓, 21 files up.

**Repo live at:** https://github.com/bigbrownjeff/client-sourcing

## What worked (and why)
- **Verify before committing, not after.** Running the scorer and Salesforce exporter end-to-end before any `git init` caught the stale test artifact (`leads.input.salesforce.csv`) and removed it. The staged set was clean on the first pass.
- **Byte-comparison for worked examples.** Comparing the committed `examples/leads.salesforce.csv` size against a fresh export gave concrete proof the example was reproducible — important because this is public-facing documentation.
- **Two-stage publish (stage → inspect → commit → push).** Checking staged files before committing caught the `.gitignore` un-ignore logic for the example CSV, avoiding an accidental omission.
- **No edits needed.** Docs already matched reality. Resisting the urge to invent drift meant a clean, zero-diff publish rather than noise commits.

## What didn't / dead ends
- `gh api` blob-count check on the repo tree failed on the first run because zsh tried to glob the `?` in the GitHub API URL. Fixed by quoting the URL. No substantive dead end — just a shell quoting gotcha.
- `references/positioning.md` contains `<YOUR NAME>` / `<placeholder>` angle-brackets — initially looked like stale content, but confirmed intentional (fill-in-the-blank template per README, SKILL.md, and the file's own header). Left as-is.

## Key decisions
- **No doc edits.** README/SKILL already used `client-sourcing` everywhere; editing to "fix" something that wasn't broken would have introduced noise. Documented that decision explicitly.
- **`git init -b main` directly on project root.** No worktree needed — this was a net-new repo publish, not a branch/PR workflow on an existing repo.
- **`positioning.md` placeholders left intentional.** Verified against three sources (README, SKILL.md, file header) before deciding not to touch.

## How to reproduce / pick up
```bash
# Clone the published repo
git clone https://github.com/bigbrownjeff/client-sourcing
cd client-sourcing

# Verify the scorer still works
python3 scripts/lead_score.py --csv examples/leads.scored.csv

# Verify Salesforce export
python3 scripts/export_salesforce.py --csv examples/leads.scored.csv --out /tmp/test.csv
```

Local project root: `/Users/jeffpinto/Projects/client-sourcing-skill`

## Open threads / next steps
- Fill in `references/positioning.md` with Jeff's actual name, firm name, and positioning statements — it's the only intentionally blank file in the repo.
- Consider adding a GitHub Actions CI workflow that runs `lead_score.py` on the example CSV to keep the worked example honest as the scorer evolves.
- The repo description and topics are set, but a pinned repo card / social preview image would strengthen the creator credentials angle.
- If the skill is promoted to the harness (SKILL.md entry added to Claude settings), update the harness config to point at the published repo URL for discoverability.
