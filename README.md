# Manufacturing Data Platform Support

A simulated production line has a reporting gap. Are units failing tests, or are their results missing? This project reconciles the planned units with the incoming event stream, finds the affected shift and tests a targeted recovery.

**[Incident report and UAT cases](RUNBOOK.md)** · **[Shift comparison](operations.csv)** · **[Incident register](incidents.csv)** · **[PostgreSQL audit](postgres.sql)**

## Findings

| Measure | Before replay | After replay |
|---|---:|---:|
| Missing events | 200 | 0 |
| Line B night shift exception rate | 11.4% | 1.4% |
| Units with any data issue | 368 | 168 |
| Duplicate unit IDs | 120 | 120 |
| Blank results | 48 | 48 |

The feed contained **11,920 events for 12,000 expected units**. Counting rows alone suggests a shortfall of 80. The SQL audit found that 120 extra rows hid part of the gap. All 200 missing events came from Line B at night. A second replay inserted zero records. The duplicate IDs and blank results remain open for separate follow-up.

## How it works

1. Python generates the station records and simulates a delivery failure. SQLite ranks events by arrival time and joins them to the expected units.
2. PostgreSQL runs the same audit locally through PGlite. An automated check compares all six line and shift groups.
3. The recovery query copies only missing station records. The dashboard compares both snapshots. Bash groups the initial exceptions by line, shift and symptom.
4. A read-only MCP tool classifies example tickets, retrieves incident details and sends unclear requests for human review.

All records, team assignments and incidents are synthetic. This AI-assisted portfolio project uses no employer data.


## Start here
Download the repository from **Code > Download ZIP**, extract it and open [Dashboard.html](Dashboard.html) locally. No server is required. Choose B and Night. Compare 228 affected units before replay with 28 after. Reset both filters to All to see the full plant. Read RUNBOOK.md for the investigation, requirements and acceptance cases.

## Reproduce the analysis
Use a terminal in this extracted directory. Python 3.9+ needs no packages. Run with assertions enabled. Node.js 22+ and npm are required only for the integrations. The commands below regenerate local demo files.

    python analyze.py
    python report.py
    bash triage.sh
    npm ci --ignore-scripts
    node verify.mjs
    node dashboard-test.mjs
    node test.mjs
    node assistant.mjs "station reported the same event twice"

On Windows, use Git Bash for the shell step. The local verification runs PostgreSQL through PGlite in memory. It compares the six shift-level groups with SQLite after deduplicating a repeated transport packet by event ID. Two different event IDs for the same unit remain visible as a business-level duplicate. No external database, AI account or key is required.

## Files and controls
- analyze.py generates expected units, station records and the event feed. checks.sql classifies each unit. The generated fixture.json is the pre-recovery integration input. Run python analyze.py before node verify.mjs. audit.log and exceptions.csv contain pre-recovery anomalies.
- line_report.csv and recovery.csv are snapshots. operations.csv combines both. Compare stages separately to avoid double-counting. Rate is a fraction, exception_pct is in percentage points.
- incidents.csv groups issues by owner. IDs and owner labels are simulated. Run analyze.py before starting the MCP server so it reads the current snapshot.
- server.mjs exposes a read-only triage tool over stdio. assistant.mjs calls it. A small multinomial Naive Bayes classifier uses hand-written examples, equal priors, add-one smoothing and a log-score margin of 0.4. It returns a suggested owner and next action or asks for review. The four smoke tests do not measure real-world accuracy. The tool cannot modify records. To connect an MCP host, use node as the command with the absolute path to server.mjs as the sole argument.
- Optional Kafka test: on a disposable local broker, set KAFKA_BROKER to its host and port and run node verify.mjs --kafka. It creates a unique single-partition topic, publishes the fixture, consumes it and checks PostgreSQL results. The topic remains for inspection. No live broker was used in the local checks.

## Reporting options
The offline HTML dashboard is ready to view. The following are source files for separate applications and require host validation.

1. Power BI Desktop with project support. Open PowerBI/Audit.pbip and refresh. The embedded Power Query table holds the twelve snapshot rows. Use python report.py to rebuild this project after regenerating the CSV. The script replaces the generated files, so save any manual changes separately. Compare affected units, missing events, duplicates and blanks by line and shift. If the project format is incompatible, import operations.csv through Operations.pq, create a Line & " / " & Shift group in Power Query, and chart each count by group with Stage as legend.
2. Excel with Power Query and Office Scripts. In a fresh workbook create a blank query named Operations. Paste Operations.pq into Advanced Editor, changing the example path to the extracted operations.csv. Load it as a table named Operations. Paste excel.ts into Automate > New Script and run once. On Review, change H4 and H5 to select the line and shift. XLOOKUP returns the rates for both stages. Compare the PivotTable columns separately. Refresh the query, then the pivot, after any data changes.
3. Local checks covered report data, dashboard calculation and filter logic, shell output, PostgreSQL, SQLite, MCP and the TypeScript syntax. No Excel or Power BI desktop rendering, Linux deployment or production acceptance is claimed.

