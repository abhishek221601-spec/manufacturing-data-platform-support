CREATE TEMP TABLE expected(unit int primary key,line text,shift text);
CREATE TEMP TABLE events(id serial primary key,unit int, received timestamp,result text);
-- The fixture has mutually exclusive defects. Count each unit once.
CREATE TEMP VIEW audit AS
WITH ranked AS (
 SELECT unit, received, result,
        COUNT(*) OVER (PARTITION BY unit) AS copies,
        ROW_NUMBER() OVER (PARTITION BY unit ORDER BY received DESC, id DESC) AS rn
 FROM events
)
SELECT e.unit, e.line, e.shift, r.received, r.result,
       CASE WHEN r.unit IS NULL THEN 'Missing event'
            WHEN r.copies > 1 THEN 'Duplicate event'
            WHEN r.result IS NULL THEN 'Blank result'
            ELSE 'OK' END AS issue
FROM expected e LEFT JOIN ranked r ON e.unit=r.unit AND r.rn=1;

CREATE TEMP VIEW report AS
SELECT line, shift, COUNT(*) AS expected_units,
 COUNT(*) FILTER (WHERE issue='Missing event') AS missing,
 COUNT(*) FILTER (WHERE issue='Duplicate event') AS duplicates,
 COUNT(*) FILTER (WHERE issue='Blank result') AS blanks,
 COUNT(*) FILTER (WHERE issue='OK') AS valid,
 ROUND(100.0*COUNT(*) FILTER (WHERE issue!='OK')/COUNT(*),2) AS exception_pct
FROM audit GROUP BY line,shift;
