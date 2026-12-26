# Manufacturing Data Platform Support

A factory expected 12,000 test results and received 11,920 events. The apparent shortfall was 80, but **200 results were missing**. Duplicate events for 120 units masked the rest of the gap.

[View the shift comparison](data/shift_comparison.csv) · [Read the incident report](docs/incident_runbook.md) · [Inspect the SQL](sql/postgres_audit.sql)

## What happened on Line B?

All 200 missing results belonged to the night shift on Line B. The station had recorded them, but a simulated delivery fault kept them out of the reporting feed. Replaying only the missing results brought that shift back to the same exception rate as the other five groups.

| Metric | Before replay | After replay |
|---|---:|---:|
| Line B night shift exception rate | 11.4% | 1.4% |
| Missing results across all shifts | 200 | 0 |
| Duplicate unit IDs | 120 | 120 |
| Blank results | 48 | 48 |
| Total units with data issues | 368 | 168 |

A second replay inserted zero rows. The [incident register](data/incident_register.csv) tracks the two remaining issues. A recorded test failure counts as valid data.

## Explore the dashboard

Download and extract the [project ZIP](https://github.com/abhishek221601-spec/manufacturing-data-platform-support/archive/refs/heads/main.zip). Open [reports/dashboard.html](reports/dashboard.html) in a browser. Select **Line B** and **Night** to compare the 228 affected units before recovery with the 28 that remained afterward.

## Reproduce the results

Run these commands from the repository root with Python 3.9 or later. Both scripts use the standard library. The second rebuilds the HTML and Power BI reports.

~~~sh
python src/reconcile_events.py
python src/build_reports.py
~~~

Use Node.js 22 or later and npm for the cross-database checks, dashboard tests and read-only MCP ticket classifier. The first Python command above creates the test fixture.

~~~sh
npm ci --ignore-scripts
npm test
npm run triage -- "Station reported the same event twice"
~~~

The PostgreSQL test uses PGlite locally and compares all six groups against SQLite. The sample ticket should return **INC-02** and suggest checking retry keys. Ambiguous tickets go to human review.

To group exceptions by line, shift and symptom, run `bash scripts/summarize_logs.sh` in Bash or Git Bash.

## Project guide

| Folder | Contents |
|---|---|
| [src](src) | Event reconciliation, recovery, report generation and MCP triage |
| [sql](sql) | SQLite and PostgreSQL audit queries |
| [data](data) | Incident register, exceptions and before-and-after snapshots |
| [reports](reports) | Browser dashboard, Power BI project and Excel scripts |
| [scripts](scripts) | Bash log summary |
| [tests](tests) | Database, dashboard and ticket classification checks |
| [docs](docs) | [Recovery and acceptance tests](docs/incident_runbook.md) and [optional integrations](docs/integrations.md) |

This AI-assisted portfolio simulation uses synthetic data. The team assignments and incidents are fictional.
