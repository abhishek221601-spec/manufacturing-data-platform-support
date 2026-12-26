# INC-01 · Missing night shift results

## Simulated stakeholder brief
Line B night reporting missed 200 of 2,000 results. Targeted recovery restored the records. There are still 20 duplicate IDs and 8 blank results on that shift. Hold final yield reporting until those exceptions have been reviewed. A recorded FAIL is valid test data.

## Requirements
- The shift lead needs one row per expected unit and the ability to compare every line and shift before and after a repair.
- The data engineer needs a list of affected unit IDs, a repeatable recovery step and proof that repeat execution adds no rows.
- The support lead needs owners, open counts, next actions and human review for ambiguous tickets. These are scenario assumptions, not customer interviews.

## Root cause and evidence
A simulated delivery filter suppresses Line B night events for unit IDs ending in 1 after the station records them. All other groups have 28 exceptions out of 2,000. The additional 200 omissions explain the full 10 percentage point gap. The known cause comes from the fixture code. In a live investigation, shift-level concentrations alone would not prove where delivery failed.

## Standard operating procedure
1. Confirm the shift boundary and unit key. This fixture uses 12-hour shifts starting at 06:00 and 18:00 and one expected result per unit.
2. Run `bash scripts/summarize_logs.sh`, compare the missing unit IDs with the station source and check delivery acknowledgments. If the station has no reading, route to the station owner. Never synthesize a passing result.
3. Preserve the initial exceptions. Replay only confirmed station records without matching events in a staging copy. The single-writer demo uses a transaction and NOT EXISTS. Concurrent production writers would require additional safeguards.
4. Check counts, run a second replay, compare the five unaffected groups, and reopen the incident if any records are still missing. If validation fails, discard the staging copy and preserve the original for investigation.
5. Send the brief to the shift lead for review in the scenario. Route duplicates to integration support and blanks to the station team. Record decisions before releasing yield. Monitor the next shift for any missing unit and compare with station totals at shift close.

## Acceptance plan
| Case | Action | Expected result | Evidence |
|---|---|---|---|
| 01 | Run `python src/reconcile_events.py` | 12,000 units, 368 affected, 200 missing, 120 duplicates, 48 blanks | Automated assertions |
| 02 | Run replay twice | First inserts 200, second inserts 0, every shift has 28 residual issues | Automated assertions |
| 03 | Check recorded FAIL | A complete failure result can be valid data | Automated assertion |
| 04 | Run `node tests/postgres.test.mjs` | Six PostgreSQL rows match SQLite after a repeated transport packet | Automated comparison |
| 05 | Run `node tests/dashboard.test.mjs` | All lines 368 to 168, B night 11.4% to 1.4% | Automated logic check |
| 06 | Run `node tests/triage.test.mjs` | Three symptoms map to their incidents, vague ticket requests review | MCP client checks |
| 07 | Refresh Excel and Power BI | B night 228 to 28. A day 28 to 28 | Manual, pending |
| 08 | Run broker mode | 11,920 unique event IDs and six matching groups | Live integration, pending |

These are developer checks and proposed user acceptance tests. No external sign-off has taken place.
