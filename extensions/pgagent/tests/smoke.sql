CREATE EXTENSION pgagent;
SELECT 'extversion=' || extversion FROM pg_extension WHERE extname = 'pgagent';
SELECT 'schema_version=' || pgagent.pgagent_schema_version();
SELECT 'jobclass_count=' || count(*) FROM pgagent.pga_jobclass;
SELECT 'leap_2024=' || pgagent.pga_is_leap_year(2024::int2);
SELECT 'leap_2025=' || pgagent.pga_is_leap_year(2025::int2);

WITH
  job AS (
    INSERT INTO pgagent.pga_job (jobjclid, jobname, jobdesc, jobenabled, jobhostagent)
    SELECT jclid, 'smoke_job', 'candidate smoke test', true, ''
      FROM pgagent.pga_jobclass
     WHERE jclname = 'Routine Maintenance'
    RETURNING jobid
  ),
  step AS (
    INSERT INTO pgagent.pga_jobstep (
      jstjobid, jstname, jstdesc, jstenabled, jstkind, jstonerror,
      jstcode, jstdbname, jstconnstr
    )
    SELECT job.jobid, 'smoke_step', '', true, 's', 'f',
           'SELECT 1;', 'postgres', ''
      FROM job
  )
INSERT INTO pgagent.pga_schedule (
  jscjobid, jscname, jscdesc,
  jscminutes, jschours, jscweekdays, jscmonthdays, jscmonths,
  jscenabled, jscstart, jscend
)
SELECT
  job.jobid, 'smoke_schedule', '',
  array_fill(true, ARRAY[60]),
  array_fill(true, ARRAY[24]),
  array_fill(true, ARRAY[7]),
  array_fill(true, ARRAY[32]),
  array_fill(true, ARRAY[12]),
  true, '2020-01-01 00:00:00+00', '2099-12-31 00:00:00+00'
FROM job;

SELECT 'jobnextrun_computed=' || (jobnextrun IS NOT NULL AND jobnextrun > now())
  FROM pgagent.pga_job
 WHERE jobname = 'smoke_job';
