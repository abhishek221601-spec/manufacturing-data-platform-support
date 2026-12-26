-- The fixture has mutually exclusive defects. Count each unit once.
CREATE VIEW audit AS
WITH ranked AS (
 SELECT unit, received, result,
        COUNT(*) OVER (PARTITION BY unit) AS copies,
        ROW_NUMBER() OVER (PARTITION BY unit ORDER BY received DESC, rowid DESC) AS rn
 FROM events
)
SELECT e.unit, e.line, e.shift, r.received, r.result,
       CASE WHEN r.unit IS NULL THEN 'Missing event'
            WHEN r.copies > 1 THEN 'Duplicate event'
            WHEN r.result IS NULL THEN 'Blank result'
            ELSE 'OK' END AS issue
FROM expected e LEFT JOIN ranked r ON e.unit=r.unit AND r.rn=1;

CREATE VIEW report AS
SELECT line, shift, COUNT(*) AS expected_units,
 SUM(issue='Missing event') AS missing,
 SUM(issue='Duplicate event') AS duplicates,
 SUM(issue='Blank result') AS blanks,
 SUM(issue='OK') AS valid,
 ROUND(100.0*SUM(issue!='OK')/COUNT(*),2) AS exception_pct
FROM audit GROUP BY line,shift;
