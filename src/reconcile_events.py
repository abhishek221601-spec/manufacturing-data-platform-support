"""Run with Python 3.9+ using only the standard library."""
from pathlib import Path
import csv
import sqlite3
from datetime import datetime, timedelta

project = Path(__file__).resolve().parents[1]
root = project / "data"
root.mkdir(exist_ok=True)
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE expected(unit INTEGER PRIMARY KEY, line TEXT, shift TEXT);
CREATE TABLE events(unit INTEGER, received TEXT, result TEXT);
""")
start = datetime(2026, 10, 1, 6)
station=[]
for i in range(12000):
    line = "ABC"[i % 3]
    shift = "Day" if i % 1200 < 600 else "Night"
    t = start + timedelta(minutes=i*1.2)
    db.execute("INSERT INTO expected VALUES (?,?,?)", (i,line,shift))
    result = None if i % 250 == 0 else ("FAIL" if i % 17 == 0 else "PASS")
    station.append((i,str(t),result))
    if line == "B" and shift == "Night" and i % 10 == 1:
        continue
    db.execute("INSERT INTO events VALUES (?,?,?)",(i,str(t),result))
    if i % 100 == 3:
        db.execute("INSERT INTO events VALUES (?,?,?)",(i,str(t+timedelta(seconds=5)),result))
db.executescript((project / "sql" / "sqlite_audit.sql").read_text())
def export(name,query):
    cursor = db.execute(query)
    rows = cursor.fetchall()
    with (root/name).open("w",newline="",encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([col[0] for col in cursor.description])
        w.writerows(rows)
    return rows
issues = export("unit_exceptions.csv","SELECT * FROM audit WHERE issue <> 'OK' ORDER BY unit")
summary = export("before_replay.csv","SELECT * FROM report ORDER BY line,shift")
assert sum(r[2] for r in summary)==12000
assert len(issues)==368
assert [(r[0],r[1],r[3]) for r in summary if r[3]]==[("B","Night",200)]
assert sum(r[4] for r in summary)==120 and sum(r[5] for r in summary)==48
assert all(r[2]==sum(r[3:7]) for r in summary)
print("Checks passed.",summary)

import json
baseline = list(db.execute("select * from events order by rowid"))
assert len(baseline) == 11920 and len(summary) == 6
payload = dict(expected=list(db.execute("select * from expected")), events=baseline, report=summary)
(root/"fixture.json").write_text(json.dumps(payload))
with (root/"exceptions.log").open("w") as log:
    for unit,line,shift,_,_,issue in issues:
        print(unit,line,shift,issue.replace(" ","_"),file=log)
db.execute("CREATE TABLE station(unit INTEGER PRIMARY KEY, received TEXT, result TEXT)")
db.executemany("insert into station values(?,?,?)",station)
def replay():
    with db:
        return db.execute("""insert into events
        select * from station s where not exists
        (select 1 from events e where e.unit=s.unit)""").rowcount
first = replay()
second = replay()
assert (first,second)==(200,0)
after=export("after_replay.csv","select * from report order by line,shift")
assert all(tuple(r[3:])==(0,20,8,1972,1.4) for r in after)
assert db.execute("select count(*) from audit where result='FAIL' and issue='OK'").fetchone()[0]>0
with (root/"shift_comparison.csv").open("w",newline="") as f:
    w=csv.writer(f)
    w.writerow("Stage Line Shift Expected Missing Duplicates Blanks Valid Exceptions Rate".split())
    for stage,rows in [('Before',summary),('After',after)]:
        for line,shift,n,m,d,b,v,pct in rows:
            w.writerow([stage,line,shift,n,m,d,b,v,n-v,(n-v)/n])
with (root/"incident_register.csv").open("w",newline="") as f:
    w=csv.writer(f)
    w.writerow(['ID','Issue','Owner','Before','After','State','Next step'])
    for j,(issue,owner,action) in enumerate([('Missing event','Data engineering','Monitor next shift'),('Duplicate event','Integration team','Compare retry keys'),('Blank result','Station team','Verify source readings')]):
        count=sum(r[3+j] for r in after)
        w.writerow([f'INC-{j+1:02}',issue,owner,sum(r[3+j] for r in summary),count,'Open' if count else 'Resolved',action])
print("Replay inserted",first,"then",second,"rows. Remaining exceptions:",sum(r[2]-r[6] for r in after))
