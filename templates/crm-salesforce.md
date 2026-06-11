# Template — CRM / Salesforce export

How a scored sweep becomes a clean import into Salesforce (or any CRM). The script
`scripts/to_salesforce_csv.py` does the mapping; this file documents it so you can adapt to your org.

## Field mapping (sweep → Salesforce **Lead** object)

| Your sweep field | Salesforce Lead field | Notes |
|---|---|---|
| company | `Company` | required by Salesforce |
| last | `LastName` | required; if you only have a full name, split on the last space |
| first | `FirstName` | |
| title | `Title` | |
| industry | `Industry` | a Salesforce picklist — keep to its values where you can |
| — | `LeadSource` | set to `Client-Sourcing Sweep` (so you can report on this channel) |
| tier | `Rating` | A → `Hot`, B → `Warm`, C/KILL → `Cold` |
| — | `Status` | set to `Open - Not Contacted` |
| signal + pain + wedge | `Description` | one readable paragraph |
| score | `Score__c` | **custom** number field (create once, see below) |
| tier | `Tier__c` | **custom** text field |
| signal | `Signal__c` | **custom** text field |
| channel | `Channel__c` | **custom** text field |
| next_action | `Next_Action__c` | **custom** text field |

Standard fields import with no setup. The five `__c` custom fields are optional — if you skip
creating them, delete those columns and you still get a clean standard-field import.

## One-time setup (custom fields)

In **Setup → Object Manager → Lead → Fields & Relationships → New**, add:

- `Score__c` — Number(3,0)
- `Tier__c` — Text(4)
- `Signal__c` — Text(255)
- `Channel__c` — Text(80)
- `Next_Action__c` — Text(255)

## Importing

1. Generate the CSV: `python3 scripts/to_salesforce_csv.py leads.input.csv -o leads.salesforce.csv`
2. **Setup → Data Import Wizard → Leads → Add new records.**
3. Map **CSV Header = Salesforce field** (the headers already match the API names, so it auto-maps).
4. Set the matching/dedupe rule (by Company + LastName is sensible) and run.

> Works the same for HubSpot (import as Contacts/Companies), Pipedrive, or Affinity — the column
> headers are plain, so any CRM's import mapper picks them up. Salesforce is just the strictest, so
> if it imports there it imports anywhere.

## Privacy

The export carries names and titles of real people. Treat it as a private working file — it's
git-ignored by default (`*.salesforce.csv` and `pipeline.csv` in `.gitignore`). Never commit a real
prospect list to a public repo.
