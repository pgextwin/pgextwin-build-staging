"""Differential canary harness for RUM PG16 (Real Index Scan vs Real Seq Scan + exact Sort).

Implements the acceptance gates specified in #536 and #533 section 4 inside a
disposable database and separate schema, without touching any upstream sql/*
or expected/* fixture files.
"""
import ctypes
import json
import os
import re
import subprocess
import time
from pathlib import Path

MARK_IDX_EXP = "---CANARY_IDX_EXPLAIN---"
MARK_IDX_ROW = "---CANARY_IDX_ROWS---"
MARK_SEQ_EXP = "---CANARY_SEQ_EXPLAIN---"
MARK_SEQ_ROW = "---CANARY_SEQ_ROWS---"
MARK_END = "---CANARY_END---"

SETUP_SQL = r"""
SET client_min_messages = warning;
CREATE EXTENSION rum;
CREATE SCHEMA canary;
SET search_path = canary, public;

-- Exact PGPRO-1175 operator class shape from original sql/rum_validate.sql:35-50
-- (unmodified upstream fixture itself stays untouched in fixtures/sql/).
CREATE OPERATOR CLASS canary.rum_tsvector_norm_ops
FOR TYPE tsvector USING rum
AS
    OPERATOR        1       @@ (tsvector, tsquery),
    OPERATOR        2       <=> (tsvector, rum_distance_query) FOR ORDER BY pg_catalog.float_ops,
    FUNCTION        1       gin_cmp_tslexeme(text, text),
    FUNCTION        2       rum_extract_tsvector(tsvector,internal,internal,internal,internal),
    FUNCTION        3       rum_extract_tsquery(tsquery,internal,smallint,internal,internal,internal,internal),
    FUNCTION        4       rum_tsquery_consistent(internal,smallint,tsvector,int,internal,internal,internal,internal),
    FUNCTION        5       gin_cmp_prefix(text,text,smallint,internal),
    FUNCTION        6       rum_tsvector_config(internal),
    FUNCTION        7       rum_tsquery_pre_consistent(internal,smallint,tsvector,int,internal,internal,internal,internal),
    FUNCTION        8       rum_tsquery_distance(internal,smallint,tsvector,int,internal,internal,internal,internal,internal),
    FUNCTION        10      rum_ts_join_pos(internal, internal),
    STORAGE         text;

-- 1. Main deterministic multi-row table (best-ranked rows deliberately at higher id/TID;
--    diverse document lengths, repeated lexemes, weights, ties, empty & NULL vectors).
CREATE TABLE canary.docs (
    id int NOT NULL,
    tag text NOT NULL,
    score_f8 float8 NOT NULL,
    a tsvector
);

-- Rows inserted in deliberate anti-rank TID order so TID order != rank order,
-- and with short vs very long filler documents so methods 0,1,2,4,8,16,32 re-rank rows.
INSERT INTO canary.docs (id, tag, score_f8, a) VALUES
    (1,  'drop', 99.0,  NULL),
    (2,  'keep', 88.0,  ''::tsvector),
    (3,  'keep', 77.0,  to_tsvector('pg_catalog.english', 'unrelated zebra yak walrus')),
    (4,  'drop', 10.0,  to_tsvector('pg_catalog.english', 'alpha ' || repeat('fillerword ', 120) || 'delta')),
    (5,  'keep', 25.0,  to_tsvector('pg_catalog.english', 'alpha beta ' || repeat('noise ', 80) || 'omega')),
    (6,  'keep', 10.0,  to_tsvector('pg_catalog.english', 'alpha ' || repeat('unique1 unique2 unique3 unique4 unique5 ', 25))),
    (7,  'drop', 15.0,  to_tsvector('pg_catalog.english', 'beta gamma delta')),
    (8,  'keep', 5.0,   to_tsvector('pg_catalog.english', 'alpha alpha beta ' || repeat('pad ', 40))),
    (9,  'keep', 10.0,  to_tsvector('pg_catalog.english', 'alpha alpha alpha ' || repeat('filler ', 90))),
    (10, 'keep', 20.0,  setweight(to_tsvector('pg_catalog.english', 'alpha'), 'D') || setweight(to_tsvector('pg_catalog.english', 'beta gamma'), 'C')),
    (11, 'keep', 10.0,  to_tsvector('pg_catalog.english', 'alpha beta gamma')),
    (12, 'drop', 12.0,  to_tsvector('pg_catalog.english', 'alpha gamma ' || repeat('longtail ', 60))),
    -- Deliberate exact tie group (ids 13, 14, 15, 16 have identical tsvector, different tag & score_f8)
    (13, 'tie_c', 30.0, to_tsvector('pg_catalog.english', 'alpha beta delta tiegroup')),
    (14, 'tie_a', 10.0, to_tsvector('pg_catalog.english', 'alpha beta delta tiegroup')),
    (15, 'tie_b', 10.0, to_tsvector('pg_catalog.english', 'alpha beta delta tiegroup')),
    (16, 'tie_a', 2.0,  to_tsvector('pg_catalog.english', 'alpha beta delta tiegroup')),
    -- Diverse unique-word counts vs total-word counts (separates method 2 vs 8 vs 16 vs 32)
    (17, 'keep', 14.0,  to_tsvector('pg_catalog.english', 'alpha alpha alpha alpha ' || repeat('same ', 50))),
    (18, 'keep', 11.0,  to_tsvector('pg_catalog.english', 'alpha ' || (SELECT string_agg('u' || g::text, ' ') FROM generate_series(1, 55) g))),
    (19, 'keep', 9.0,   to_tsvector('pg_catalog.english', 'alpha beta alpha beta')),
    (20, 'drop', 8.0,   to_tsvector('pg_catalog.english', 'alpine alpha omega beta')),
    (21, 'keep', 10.5,  setweight(to_tsvector('pg_catalog.english', 'alpha beta'), 'A') || setweight(to_tsvector('pg_catalog.english', 'gamma'), 'B')),
    (22, 'keep', 10.2,  to_tsvector('pg_catalog.english', 'alpha beta alpha beta alpha beta')),
    (23, 'keep', 1.0,   setweight(to_tsvector('pg_catalog.english', 'alpha alpha alpha beta'), 'A')),
    (24, 'keep', 10.0,  to_tsvector('pg_catalog.english', 'alpha beta')),
    (25, 'keep', 50.0,  to_tsvector('pg_catalog.english', 'gamma gamma gamma')),
    (26, 'keep', 40.0,  to_tsvector('pg_catalog.english', 'alpine alps alpha')),
    (27, 'drop', 35.0,  to_tsvector('pg_catalog.english', 'alpha beta omega')),
    (28, 'keep', 10.0,  to_tsvector('pg_catalog.english', 'alpha ' || repeat('x ', 15) || 'beta')),
    (29, 'keep', 10.0,  to_tsvector('pg_catalog.english', 'beta alpha')),
    (30, 'keep', 10.0,  setweight(to_tsvector('pg_catalog.english', 'alpha alpha alpha alpha alpha'), 'A'));

-- Additional synthetic rows (ids 31..60) with varied lengths and positions
INSERT INTO canary.docs (id, tag, score_f8, a)
SELECT
    30 + g,
    CASE WHEN g % 3 = 0 THEN 'drop' ELSE 'keep' END,
    ((g * 7) % 23)::float8,
    CASE
        WHEN g % 10 = 0 THEN ''::tsvector
        WHEN g % 10 = 5 THEN NULL
        WHEN g % 4 = 0 THEN to_tsvector('pg_catalog.english', 'alpha ' || repeat('w' || g::text || ' ', 1 + (g % 25)) || 'beta')
        WHEN g % 4 = 1 THEN to_tsvector('pg_catalog.english', 'alpha gamma ' || repeat('dup ', g * 2))
        WHEN g % 4 = 2 THEN to_tsvector('pg_catalog.english', 'beta delta ' || repeat('z ', g))
        ELSE to_tsvector('pg_catalog.english', repeat('alpha ', 1 + (g % 5)) || 'beta gamma')
    END
FROM generate_series(1, 30) g;

CREATE INDEX rum_norm_idx ON canary.docs USING rum (a canary.rum_tsvector_norm_ops);

-- 2. Multi-column plain index where target tsvector column is attno = 2 (NOT attno = 1!),
--    mixing float8 (rum_float8_ops <=>) and float4 (rum_tsvector_norm_ops <=>).
CREATE TABLE canary.docs_multi AS SELECT id, tag, score_f8, a FROM canary.docs;
CREATE INDEX rum_multi_idx ON canary.docs_multi USING rum (score_f8 rum_float8_ops, a canary.rum_tsvector_norm_ops);

-- 3. Scale table (2,000 rows) for posting-tree coverage, nonzero rum_fuzzy_search_limit,
--    and bounded LIMIT 1 resource/queue observation.
CREATE TABLE canary.docs_scale (
    id int NOT NULL,
    tag text NOT NULL,
    a tsvector
);
INSERT INTO canary.docs_scale (id, tag, a)
SELECT
    g,
    CASE WHEN g % 5 = 0 THEN 'keep' ELSE 'other' END,
    CASE
        WHEN g = 1997 THEN setweight(to_tsvector('pg_catalog.english', 'alpha alpha alpha alpha alpha alpha'), 'A')
        WHEN g = 1998 THEN to_tsvector('pg_catalog.english', 'alpha beta')
        WHEN g % 50 = 0 THEN NULL
        WHEN g % 50 = 25 THEN ''::tsvector
        WHEN g % 3 = 0 THEN to_tsvector('pg_catalog.english', 'alpha ' || repeat('filler ', 5 + (g % 30)) || 'beta')
        WHEN g % 3 = 1 THEN to_tsvector('pg_catalog.english', 'alpha gamma ' || repeat('term' || (g % 17)::text || ' ', 3 + (g % 12)))
        ELSE to_tsvector('pg_catalog.english', 'unrelated ' || repeat('noise ', 1 + (g % 10)))
    END
FROM generate_series(1, 2000) g;
CREATE INDEX rum_scale_norm_idx ON canary.docs_scale USING rum (a canary.rum_tsvector_norm_ops);

-- 4. MVCC / HOT table with fillfactor=70 to encourage HOT updates on payload.
CREATE TABLE canary.docs_mvcc (
    id int NOT NULL,
    payload text NOT NULL,
    a tsvector
) WITH (fillfactor = 70);
INSERT INTO canary.docs_mvcc (id, payload, a)
SELECT id, tag || '_v0', a FROM canary.docs WHERE id <= 30;
CREATE INDEX rum_mvcc_norm_idx ON canary.docs_mvcc USING rum (a canary.rum_tsvector_norm_ops);

-- 5. Unaffected stock opclasses table (tsvector, tsvector_hash, timestamp, timestamptz,
--    inet, cidr, text, varchar, anyarray).
CREATE TABLE canary.stock_tbl (
    id int NOT NULL,
    tsv tsvector,
    ts timestamp,
    tstz timestamptz,
    ip inet,
    net cidr,
    txt text,
    vch varchar(64),
    arr int4[]
);
INSERT INTO canary.stock_tbl (id, tsv, ts, tstz, ip, net, txt, vch, arr) VALUES
    (1, to_tsvector('pg_catalog.english', 'alpha beta gamma'), '2026-01-01 00:00:00', '2026-01-01 00:00:00+00', '10.0.0.1', '10.0.0.0/24', 'apple', 'apple', ARRAY[1,2,3]),
    (2, to_tsvector('pg_catalog.english', 'alpha alpha delta'), '2026-01-05 12:00:00', '2026-01-05 12:00:00+00', '10.0.1.5', '10.0.1.0/24', 'apricot', 'apricot', ARRAY[2,3,4]),
    (3, to_tsvector('pg_catalog.english', 'beta gamma epsilon'), '2026-01-02 06:00:00', '2026-01-02 06:00:00+00', '192.168.1.9', '192.168.1.0/24', 'banana', 'banana', ARRAY[5,6]),
    (4, to_tsvector('pg_catalog.english', 'alpha beta alpha'), '2026-01-03 03:00:00', '2026-01-03 03:00:00+00', '10.0.0.2', '10.0.0.0/24', 'cherry', 'cherry', ARRAY[1,3,5]),
    (5, ''::tsvector, '2026-01-10 00:00:00', '2026-01-10 00:00:00+00', '172.16.0.1', '172.16.0.0/16', 'date', 'date', ARRAY[]::int4[]),
    (6, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL);

CREATE INDEX stock_tsv_idx ON canary.stock_tbl USING rum (tsv rum_tsvector_ops);
CREATE INDEX stock_tsvh_idx ON canary.stock_tbl USING rum (tsv rum_tsvector_hash_ops);
CREATE INDEX stock_ts_idx ON canary.stock_tbl USING rum (ts rum_timestamp_ops);
CREATE INDEX stock_tstz_idx ON canary.stock_tbl USING rum (tstz rum_timestamptz_ops);
CREATE INDEX stock_inet_idx ON canary.stock_tbl USING rum (ip rum_inet_ops);
CREATE INDEX stock_cidr_idx ON canary.stock_tbl USING rum (net rum_cidr_ops);
CREATE INDEX stock_text_idx ON canary.stock_tbl USING rum (txt rum_text_ops);
CREATE INDEX stock_vch_idx ON canary.stock_tbl USING rum (vch rum_varchar_ops);
CREATE INDEX stock_arr_idx ON canary.stock_tbl USING rum (arr rum_anyarray_ops);

ANALYZE canary.docs;
ANALYZE canary.docs_multi;
ANALYZE canary.docs_scale;
ANALYZE canary.docs_mvcc;
ANALYZE canary.stock_tbl;
"""


def _walk_plan(node, out):
    if not isinstance(node, dict):
        return
    out.append(
        {
            "nodeType": node.get("Node Type"),
            "indexName": node.get("Index Name"),
            "relationName": node.get("Relation Name"),
            "orderBy": node.get("Order By"),
            "indexCond": node.get("Index Cond"),
            "filter": node.get("Filter"),
            "actualRows": node.get("Actual Rows"),
            "actualLoops": node.get("Actual Loops"),
            "rowsRemovedByIndexRecheck": node.get("Rows Removed by Index Recheck"),
            "rowsRemovedByFilter": node.get("Rows Removed by Filter"),
            "sharedHitBlocks": node.get("Shared Hit Blocks"),
            "sharedReadBlocks": node.get("Shared Read Blocks"),
            "sortMethod": node.get("Sort Method"),
            "sortSpaceUsed": node.get("Sort Space Used"),
            "sortSpaceType": node.get("Sort Space Type"),
        }
    )
    for child in node.get("Plans", []) or []:
        _walk_plan(child, out)


def _parse_explain(lines):
    raw = "\n".join(lines).strip()
    if not raw:
        return None, []
    doc = json.loads(raw)
    top = doc[0] if isinstance(doc, list) and doc else doc
    nodes = []
    _walk_plan(top.get("Plan"), nodes)
    summary = {
        "executionTimeMs": top.get("Execution Time"),
        "planningTimeMs": top.get("Planning Time"),
        "nodes": nodes,
    }
    return summary, nodes


def _get_process_memory_bytes(pid: int):
    """Read Windows process WorkingSetSize and PeakWorkingSetSize via psapi.dll."""
    if os.name != "nt" or not pid:
        return None
    try:
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000

        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_uint32),
                ("PageFaultCount", ctypes.c_uint32),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        kernel32 = ctypes.windll.kernel32
        psapi = ctypes.windll.psapi
        h = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
        if not h:
            return None
        try:
            pmc = PROCESS_MEMORY_COUNTERS()
            pmc.cb = ctypes.sizeof(pmc)
            ok = psapi.GetProcessMemoryInfo(h, ctypes.byref(pmc), pmc.cb)
            if not ok:
                return None
            return {
                "workingSetBytes": int(pmc.WorkingSetSize),
                "peakWorkingSetBytes": int(pmc.PeakWorkingSetSize),
                "pagefileBytes": int(pmc.PagefileUsage),
                "peakPagefileBytes": int(pmc.PeakPagefileUsage),
            }
        finally:
            kernel32.CloseHandle(h)
    except Exception:
        return None


class CanaryRunner:
    def __init__(self, psql_exe, base_args, env, cwd, postmaster_pid=0):
        self.psql_exe = str(psql_exe)
        self.base_args = list(base_args)
        self.env = dict(env)
        self.cwd = cwd
        self.postmaster_pid = postmaster_pid
        self.groups = {}
        self.total_cases = 0
        self.passed_cases = 0
        self.failed_cases = 0

    def _run_sql(self, sql: str, timeout: int = 60, allow_error: bool = False):
        r = subprocess.run(
            [self.psql_exe, *self.base_args],
            input=sql,
            env=self.env,
            cwd=self.cwd,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        if not allow_error and r.returncode != 0:
            raise RuntimeError(f"PSQL_EXIT_{r.returncode}: {r.stderr.strip()[:240]}")
        return r

    def _split_sections(self, stdout: str):
        markers = [MARK_IDX_EXP, MARK_IDX_ROW, MARK_SEQ_EXP, MARK_SEQ_ROW, MARK_END]
        sections = {m: [] for m in markers[:-1]}
        cur = None
        for line in stdout.splitlines():
            if line in sections:
                cur = line
            elif line == MARK_END:
                cur = None
            elif cur is not None:
                sections[cur].append(line)
        return sections

    def _record(self, group: str, case_id: str, ok: bool, detail: dict):
        self.groups.setdefault(group, {"passed": 0, "failed": 0, "cases": []})
        self.total_cases += 1
        if ok:
            self.passed_cases += 1
            self.groups[group]["passed"] += 1
        else:
            self.failed_cases += 1
            self.groups[group]["failed"] += 1
        entry = {"case": case_id, "passed": ok, **detail}
        self.groups[group]["cases"].append(entry)
        return entry

    def run_pair(
        self,
        group: str,
        case_id: str,
        query: str,
        *,
        expected_index: str = "rum_norm_idx",
        expected_relation: str = "docs",
        require_index_scan: bool = True,
        require_order_by_in_index: bool = True,
        require_seq_scan: bool = True,
        idx_pre_sql: str = "",
        min_loops: int = 1,
        extra_check=None,
    ):
        """Run Index Scan vs Seq Scan + exact Sort inside ONE REPEATABLE READ snapshot."""
        script = "\n".join(
            [
                r"\pset format unaligned",
                r"\pset tuples_only on",
                r"\pset fieldsep '|'",
                r"\pset null '__NULL__'",
                "SET search_path = canary, public;",
                "BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ;",
                "SET LOCAL enable_seqscan = off;",
                "SET LOCAL enable_bitmapscan = off;",
                "SET LOCAL enable_indexscan = on;",
                "SET LOCAL enable_indexonlyscan = off;",
                idx_pre_sql,
                f"SELECT '{MARK_IDX_EXP}';",
                f"EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) {query};",
                f"SELECT '{MARK_IDX_ROW}';",
                f"{query};",
                "SET LOCAL enable_seqscan = on;",
                "SET LOCAL enable_bitmapscan = off;",
                "SET LOCAL enable_indexscan = off;",
                "SET LOCAL enable_indexonlyscan = off;",
                "SET LOCAL rum_fuzzy_search_limit = 0;",
                f"SELECT '{MARK_SEQ_EXP}';",
                f"EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) {query};",
                f"SELECT '{MARK_SEQ_ROW}';",
                f"{query};",
                f"SELECT '{MARK_END}';",
                "ROLLBACK;",
            ]
        )
        t0 = time.monotonic()
        r = self._run_sql(script, allow_error=True)
        elapsed_ms = round((time.monotonic() - t0) * 1000.0, 2)
        if r.returncode != 0:
            err_line = (r.stderr.strip().splitlines() or ["UNKNOWN_ERROR"])[0][:200]
            self._record(
                group,
                case_id,
                False,
                {"failureReason": "SQL_EXECUTION_ERROR", "errorHead": err_line, "elapsedMs": elapsed_ms},
            )
            return None, None

        sec = self._split_sections(r.stdout)
        idx_plan, idx_nodes = _parse_explain(sec[MARK_IDX_EXP])
        seq_plan, seq_nodes = _parse_explain(sec[MARK_SEQ_EXP])
        idx_rows = sec[MARK_IDX_ROW]
        seq_rows = sec[MARK_SEQ_ROW]

        idx_scan_nodes = [
            n
            for n in idx_nodes
            if n["nodeType"] == "Index Scan"
            and (expected_index is None or n["indexName"] == expected_index)
        ]
        idx_has_seq_fallback = any(
            n["nodeType"] == "Seq Scan" and n["relationName"] == expected_relation
            for n in idx_nodes
        )
        idx_has_order_by = any(
            bool(n.get("orderBy")) and "<=>" in str(n.get("orderBy")) for n in idx_scan_nodes
        )
        idx_max_loops = max((n.get("actualLoops") or 0 for n in idx_scan_nodes), default=0)
        seq_has_seq_scan = any(
            n["nodeType"] == "Seq Scan" and n["relationName"] == expected_relation
            for n in seq_nodes
        )
        seq_has_index_scan = any(
            n["nodeType"] in ("Index Scan", "Bitmap Index Scan")
            and n["relationName"] == expected_relation
            for n in seq_nodes
        )

        reasons = []
        if require_index_scan and not idx_scan_nodes:
            reasons.append("INDEX_SCAN_NOT_USED")
        if require_index_scan and idx_has_seq_fallback:
            reasons.append("PLANNER_FELL_BACK_TO_SEQSCAN")
        if require_order_by_in_index and not idx_has_order_by:
            reasons.append("INDEX_ORDER_BY_NOT_USED")
        if min_loops > 1 and idx_max_loops < min_loops:
            reasons.append(f"INDEX_LOOPS_LT_{min_loops}")
        if require_seq_scan and (not seq_has_seq_scan or seq_has_index_scan):
            reasons.append("ORACLE_NOT_SEQ_SCAN")

        exact_match = idx_rows == seq_rows
        if not exact_match:
            reasons.append("RESULT_MISMATCH")

        extra_meta = {}
        if extra_check is not None:
            ok_extra, extra_reason, extra_meta = extra_check(idx_rows, seq_rows, idx_nodes, seq_nodes)
            if not ok_extra:
                reasons.append(extra_reason)

        first_diff = None
        if not exact_match:
            for i in range(min(len(idx_rows), len(seq_rows))):
                if idx_rows[i] != seq_rows[i]:
                    first_diff = {"rowOrdinal": i, "indexRow": idx_rows[i][:120], "oracleRow": seq_rows[i][:120]}
                    break
            if first_diff is None:
                first_diff = {"rowOrdinal": min(len(idx_rows), len(seq_rows)), "indexCount": len(idx_rows), "oracleCount": len(seq_rows)}

        recheck_removed = sum((n.get("rowsRemovedByIndexRecheck") or 0) for n in idx_scan_nodes)
        detail = {
            "indexRowCount": len(idx_rows),
            "oracleRowCount": len(seq_rows),
            "exactMatch": exact_match,
            "indexScanUsed": bool(idx_scan_nodes),
            "indexOrderByUsed": idx_has_order_by,
            "indexMaxLoops": idx_max_loops,
            "oracleSeqScanUsed": seq_has_seq_scan and not seq_has_index_scan,
            "rowsRemovedByIndexRecheck": recheck_removed,
            "indexExecMs": idx_plan.get("executionTimeMs") if idx_plan else None,
            "oracleExecMs": seq_plan.get("executionTimeMs") if seq_plan else None,
            "elapsedMs": elapsed_ms,
        }
        if first_diff is not None:
            detail["firstDiff"] = first_diff
        if reasons:
            detail["failureReasons"] = reasons
        if extra_meta:
            detail.update(extra_meta)

        self._record(group, case_id, len(reasons) == 0, detail)
        return idx_rows, seq_rows

    def run_error_pair(self, group: str, case_id: str, query: str, expected_sqlstate: str = "XX000"):
        """Compare real error SQLSTATE between Index Scan and Seq Scan."""
        def probe_one(use_index: bool):
            gucs = (
                "SET LOCAL enable_seqscan = off; SET LOCAL enable_bitmapscan = off; SET LOCAL enable_indexscan = on;"
                if use_index
                else "SET LOCAL enable_seqscan = on; SET LOCAL enable_bitmapscan = off; SET LOCAL enable_indexscan = off;"
            )
            sql = "\n".join(
                [
                    r"\set VERBOSITY verbose",
                    "SET search_path = canary, public;",
                    "BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ;",
                    gucs,
                    f"{query};",
                    "ROLLBACK;",
                ]
            )
            r = self._run_sql(sql, allow_error=True)
            m = re.search(r"ERROR:\s+([0-9A-Z]{5}):\s+([^\r\n]+)", r.stderr)
            return {
                "returncode": r.returncode,
                "sqlstate": m.group(1) if m else None,
                "message": m.group(2)[:120] if m else (r.stderr.strip()[:120] if r.returncode else None),
            }

        idx = probe_one(True)
        seq = probe_one(False)
        ok = (
            idx["returncode"] != 0
            and seq["returncode"] != 0
            and idx["sqlstate"] == expected_sqlstate
            and seq["sqlstate"] == expected_sqlstate
            and idx["message"] == seq["message"]
        )
        self._record(
            group,
            case_id,
            ok,
            {
                "expectedSqlstate": expected_sqlstate,
                "indexError": idx,
                "oracleError": seq,
                "matched": ok,
            },
        )

    def run_prepared_rescan(self):
        """Test real PREPARE / EXECUTE parameter changes including force_generic_plan + SK_ISNULL."""
        def exec_seq(use_index: bool):
            gucs = (
                "SET LOCAL enable_seqscan = off; SET LOCAL enable_bitmapscan = off; SET LOCAL enable_indexscan = on; SET LOCAL enable_indexonlyscan = off;"
                if use_index
                else "SET LOCAL enable_seqscan = on; SET LOCAL enable_bitmapscan = off; SET LOCAL enable_indexscan = off; SET LOCAL enable_indexonlyscan = off;"
            )
            sql = "\n".join(
                [
                    r"\pset format unaligned",
                    r"\pset tuples_only on",
                    r"\pset fieldsep '|'",
                    r"\pset null '__NULL__'",
                    "SET search_path = canary, public;",
                    "BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ;",
                    gucs,
                    "SET LOCAL plan_cache_mode = force_generic_plan;",
                    "PREPARE p_norm(tsquery, int) AS "
                    "SELECT id, (a <=> ROW($1, $2)::rum_distance_query)::text, "
                    "encode(float4send(a <=> ROW($1, $2)::rum_distance_query), 'hex') "
                    "FROM canary.docs WHERE a @@ $1 "
                    "ORDER BY a <=> ROW($1, $2)::rum_distance_query, id LIMIT 8;",
                    "PREPARE p_comp(rum_distance_query) AS "
                    "SELECT id, (a <=> $1)::text, encode(float4send(a <=> $1), 'hex') "
                    "FROM canary.docs ORDER BY a <=> $1, id LIMIT 8;",
                    "SELECT '---E1---';",
                    "EXECUTE p_norm(to_tsquery('pg_catalog.english', 'alpha'), 0);",
                    "SELECT '---E2---';",
                    "EXECUTE p_norm(to_tsquery('pg_catalog.english', 'alpha'), 2);",
                    "SELECT '---E3---';",
                    "EXECUTE p_norm(to_tsquery('pg_catalog.english', 'alpha | beta'), NULL);",
                    "SELECT '---E4---';",
                    "EXECUTE p_norm(to_tsquery('pg_catalog.english', 'alpha'), 16);",
                    "SELECT '---E5---';",
                    "EXECUTE p_comp(NULL::rum_distance_query);",
                    "SELECT '---E6---';",
                    "EXECUTE p_comp(ROW(to_tsquery('pg_catalog.english', 'alpha'), 8)::rum_distance_query);",
                    "DEALLOCATE p_norm;",
                    "DEALLOCATE p_comp;",
                    "ROLLBACK;",
                ]
            )
            r = self._run_sql(sql, allow_error=True)
            return r.returncode, r.stdout.splitlines(), r.stderr.strip()[:200]

        irc, irows, ierr = exec_seq(True)
        src, srows, serr = exec_seq(False)
        ok = irc == 0 and src == 0 and irows == srows
        self._record(
            "rescan_and_params",
            "prepared_rescan_generic_plan",
            ok,
            {
                "indexRc": irc,
                "oracleRc": src,
                "exactMatch": irows == srows,
                "lineCountIndex": len(irows),
                "lineCountOracle": len(srows),
                "indexErr": ierr if irc else None,
                "oracleErr": serr if src else None,
            },
        )

    def run_mvcc_hot_suite(self):
        """Exercise baseline, INSERT/HOT-UPDATE/non-HOT-UPDATE/DELETE, and VACUUM."""
        q = (
            "SELECT id, payload, (a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query), 'hex') "
            "FROM canary.docs_mvcc "
            "WHERE a @@ to_tsquery('pg_catalog.english', 'alpha') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query, id"
        )

        def check_unique_ids(idx_rows, seq_rows, _in, _sn):
            ids = [row.split("|", 1)[0] for row in idx_rows]
            return (len(ids) == len(set(ids)), "DUPLICATE_VISIBLE_ID", {"uniqueIdCount": len(set(ids))})

        self.run_pair(
            "mvcc_hot_duplicates",
            "mvcc_phase1_baseline",
            q,
            expected_index="rum_mvcc_norm_idx",
            expected_relation="docs_mvcc",
            extra_check=check_unique_ids,
        )

        mutate_sql = """
SET search_path = canary, public;
-- Non-indexed payload updates (HOT-eligible under fillfactor=70)
UPDATE canary.docs_mvcc SET payload = payload || '_hot1' WHERE id IN (6, 8, 9, 11, 14, 17, 19, 23);
UPDATE canary.docs_mvcc SET payload = payload || '_hot2' WHERE id IN (11, 19, 23);
-- Indexed column updates (non-HOT)
UPDATE canary.docs_mvcc SET a = setweight(to_tsvector('pg_catalog.english', 'alpha alpha alpha alpha'), 'A') WHERE id = 4;
UPDATE canary.docs_mvcc SET a = to_tsvector('pg_catalog.english', 'unrelated removed alpha_gone') WHERE id = 22;
-- Deletes
DELETE FROM canary.docs_mvcc WHERE id IN (5, 13, 24);
-- Fresh high-rank inserts
INSERT INTO canary.docs_mvcc (id, payload, a) VALUES
    (101, 'new_top', setweight(to_tsvector('pg_catalog.english', 'alpha alpha alpha alpha alpha alpha'), 'A')),
    (102, 'new_null', NULL),
    (103, 'new_empty', ''::tsvector);
"""
        self._run_sql(mutate_sql)
        self.run_pair(
            "mvcc_hot_duplicates",
            "mvcc_phase2_post_dml_hot",
            q,
            expected_index="rum_mvcc_norm_idx",
            expected_relation="docs_mvcc",
            extra_check=check_unique_ids,
        )

        self._run_sql("VACUUM ANALYZE canary.docs_mvcc;")
        self.run_pair(
            "mvcc_hot_duplicates",
            "mvcc_phase3_post_vacuum",
            q,
            expected_index="rum_mvcc_norm_idx",
            expected_relation="docs_mvcc",
            extra_check=check_unique_ids,
        )

    def run_cancellation_check(self):
        """Verify clean statement_timeout cancellation (57014) and recovery."""
        sql = "\n".join(
            [
                r"\set VERBOSITY verbose",
                "SET search_path = canary, public;",
                "BEGIN;",
                "SET LOCAL enable_seqscan = off; SET LOCAL enable_bitmapscan = off; SET LOCAL enable_indexscan = on;",
                "SET LOCAL statement_timeout = '100ms';",
                "SELECT pg_sleep(0.02), id FROM canary.docs_scale "
                "WHERE a @@ to_tsquery('pg_catalog.english', 'alpha') "
                "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query, id;",
                "ROLLBACK;",
            ]
        )
        r = self._run_sql(sql, allow_error=True)
        cancelled = r.returncode != 0 and ("57014" in r.stderr)
        follow = self._run_sql(
            "SET search_path = canary, public; SELECT count(*) FROM canary.docs;",
            allow_error=True,
        )
        recovered = follow.returncode == 0 and follow.stdout.strip() == "60"
        self._record(
            "resource_and_cancel",
            "statement_timeout_cancel_and_recovery",
            cancelled and recovered,
            {
                "cancelledWith57014": cancelled,
                "postCancelRecoveryOk": recovered,
            },
        )

    def run_all(self):
        self._run_sql(SETUP_SQL, timeout=120)

        # ---- Group 1: Candidate coverage & filter recheck ----
        self.run_pair(
            "candidate_coverage",
            "cov_no_qual_full",
            "SELECT id, (a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query), 'hex') "
            "FROM canary.docs "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query, id",
        )
        self.run_pair(
            "candidate_coverage",
            "cov_where_single",
            "SELECT id, (a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query), 'hex') "
            "FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'alpha') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query, id",
        )
        self.run_pair(
            "candidate_coverage",
            "cov_where_conjunct_or",
            "SELECT id, (a <=> ROW(to_tsquery('pg_catalog.english', 'alpha & (beta | gamma)'), 8)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha & (beta | gamma)'), 8)::rum_distance_query), 'hex') "
            "FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'alpha & (beta | gamma)') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha & (beta | gamma)'), 8)::rum_distance_query, id",
        )
        self.run_pair(
            "candidate_coverage",
            "cov_where_phrase",
            "SELECT id, (a <=> ROW(to_tsquery('pg_catalog.english', 'alpha <-> beta'), 4)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha <-> beta'), 4)::rum_distance_query), 'hex') "
            "FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'alpha <-> beta') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha <-> beta'), 4)::rum_distance_query, id",
        )
        self.run_pair(
            "candidate_coverage",
            "cov_where_prefix_neg",
            "SELECT id, (a <=> ROW(to_tsquery('pg_catalog.english', 'alp:* & !omega'), 16)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alp:* & !omega'), 16)::rum_distance_query), 'hex') "
            "FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'alp:* & !omega') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alp:* & !omega'), 16)::rum_distance_query, id",
        )
        self.run_pair(
            "candidate_coverage",
            "cov_where_selective_plain_filter",
            "SELECT id, tag, (a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 1)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 1)::rum_distance_query), 'hex') "
            "FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'alpha') AND tag = 'keep' "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 1)::rum_distance_query, id",
        )
        self.run_pair(
            "candidate_coverage",
            "cov_nonzero_fuzzy_search_limit",
            "SELECT id, (a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query), 'hex') "
            "FROM canary.docs_scale WHERE a @@ to_tsquery('pg_catalog.english', 'alpha') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query, id",
            expected_index="rum_scale_norm_idx",
            expected_relation="docs_scale",
            idx_pre_sql="SET LOCAL rum_fuzzy_search_limit = 5;",
        )

        # ---- Group 2: Normalization methods (0/1/2/4/8/16/32, combos, NULL) & rank discrimination ----
        oracle_by_method = {}
        for label, mexpr in [
            ("m0", "0"),
            ("m1", "1"),
            ("m2", "2"),
            ("m4", "4"),
            ("m8", "8"),
            ("m16", "16"),
            ("m32", "32"),
            ("m3_1_2", "3"),
            ("m13_1_4_8", "13"),
            ("m50_2_16_32", "50"),
            ("m_null", "NULL::int"),
        ]:
            _, seq_rows = self.run_pair(
                "methods_and_rank",
                f"norm_{label}",
                f"SELECT id, (a <=> ROW(to_tsquery('pg_catalog.english', 'alpha | beta'), {mexpr})::rum_distance_query)::text, "
                f"encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha | beta'), {mexpr})::rum_distance_query), 'hex') "
                f"FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'alpha | beta') "
                f"ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha | beta'), {mexpr})::rum_distance_query, id",
            )
            oracle_by_method[label] = seq_rows

        m0_ids = [r.split("|", 1)[0] for r in (oracle_by_method.get("m0") or [])]
        reordered = [
            k
            for k in ("m1", "m2", "m4", "m8", "m16", "m32", "m3_1_2", "m13_1_4_8", "m50_2_16_32")
            if [r.split("|", 1)[0] for r in (oracle_by_method.get(k) or [])] != m0_ids
        ]
        null_eq_m0 = oracle_by_method.get("m_null") == oracle_by_method.get("m0") and bool(m0_ids)
        self._record(
            "methods_and_rank",
            "oracle_rank_discrimination_and_null_eq_zero",
            len(reordered) >= 1 and null_eq_m0,
            {
                "reorderedMethodsVsM0": reordered,
                "nullMethodEqualsM0": null_eq_m0,
                "eligibleRowCount": len(m0_ids),
            },
        )

        # ---- Group 3: Multiple ORDER BY keys & mixed float4/float8 + attno=2 driver ----
        self.run_pair(
            "multi_order_by",
            "multi_two_composite_ab",
            "SELECT id, "
            "(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query), 'hex'), "
            "(a <=> ROW(to_tsquery('pg_catalog.english', 'beta | gamma'), 8)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'beta | gamma'), 8)::rum_distance_query), 'hex') "
            "FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'alpha') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query, "
            "a <=> ROW(to_tsquery('pg_catalog.english', 'beta | gamma'), 8)::rum_distance_query, id",
        )
        self.run_pair(
            "multi_order_by",
            "multi_two_composite_ba",
            "SELECT id, "
            "(a <=> ROW(to_tsquery('pg_catalog.english', 'beta | gamma'), 8)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'beta | gamma'), 8)::rum_distance_query), 'hex'), "
            "(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query), 'hex') "
            "FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'alpha') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'beta | gamma'), 8)::rum_distance_query, "
            "a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query, id",
        )
        self.run_pair(
            "multi_order_by",
            "multi_mixed_f4_then_f8_attno2",
            "SELECT id, "
            "(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query), 'hex'), "
            "(score_f8 <=> 10.0::float8)::text, "
            "encode(float8send(score_f8 <=> 10.0::float8), 'hex') "
            "FROM canary.docs_multi WHERE a @@ to_tsquery('pg_catalog.english', 'alpha') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query, "
            "score_f8 <=> 10.0::float8, id",
            expected_index="rum_multi_idx",
            expected_relation="docs_multi",
        )
        self.run_pair(
            "multi_order_by",
            "multi_mixed_f8_then_f4_attno2",
            "SELECT id, "
            "(score_f8 <=> 10.0::float8)::text, "
            "encode(float8send(score_f8 <=> 10.0::float8), 'hex'), "
            "(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query), 'hex') "
            "FROM canary.docs_multi WHERE a @@ to_tsquery('pg_catalog.english', 'alpha') "
            "ORDER BY score_f8 <=> 10.0::float8, "
            "a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query, id",
            expected_index="rum_multi_idx",
            expected_relation="docs_multi",
        )
        self.run_pair(
            "multi_order_by",
            "multi_residual_nonindex_suffix",
            "SELECT id, tag, "
            "(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha & beta & delta'), 0)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha & beta & delta'), 0)::rum_distance_query), 'hex') "
            "FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'alpha & beta & delta') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha & beta & delta'), 0)::rum_distance_query, tag DESC, id ASC",
        )

        # ---- Group 4: LIMIT / top-k & OFFSET (anti-TID order + tie straddle) ----
        base_topk = (
            "SELECT id, (a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query), 'hex') "
            "FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'alpha') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query, id"
        )
        _, lim1_seq = self.run_pair(
            "limit_topk_offset",
            "limit_1_anti_tid",
            base_topk + " LIMIT 1",
            extra_check=lambda _ir, sr, _in, _sn: (
                bool(sr) and int(sr[0].split("|", 1)[0]) > 10,
                "TOP1_NOT_ANTI_TID",
                {"top1Id": int(sr[0].split("|", 1)[0]) if sr else None},
            ),
        )
        self.run_pair("limit_topk_offset", "limit_0", base_topk + " LIMIT 0", require_index_scan=False, require_order_by_in_index=False, require_seq_scan=False)
        self.run_pair("limit_topk_offset", "limit_2", base_topk + " LIMIT 2")
        self.run_pair("limit_topk_offset", "limit_5", base_topk + " LIMIT 5")
        self.run_pair("limit_topk_offset", "limit_full", base_topk)
        self.run_pair("limit_topk_offset", "offset_2_limit_4", base_topk + " OFFSET 2 LIMIT 4")
        self.run_pair(
            "limit_topk_offset",
            "limit_tie_straddle_3",
            "SELECT id, tag, (a <=> ROW(to_tsquery('pg_catalog.english', 'alpha & beta & delta'), 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha & beta & delta'), 2)::rum_distance_query), 'hex') "
            "FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'tiegroup') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha & beta & delta'), 2)::rum_distance_query, tag ASC, id DESC LIMIT 3",
        )

        # ---- Group 5: NULL / empty / error / DESC & NULLS FIRST ----
        self.run_pair(
            "null_empty_error",
            "null_whole_composite_literal",
            "SELECT id, (a <=> NULL::rum_distance_query)::text "
            "FROM canary.docs ORDER BY a <=> NULL::rum_distance_query, id LIMIT 10",
            require_index_scan=False,
            require_order_by_in_index=False,
        )
        self.run_pair(
            "null_empty_error",
            "empty_tsquery_composite",
            "SELECT id, (a <=> ROW(''::tsquery, 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(''::tsquery, 2)::rum_distance_query), 'hex') "
            "FROM canary.docs ORDER BY a <=> ROW(''::tsquery, 2)::rum_distance_query, id LIMIT 15",
        )
        self.run_error_pair(
            "null_empty_error",
            "null_query_field_nonzero_rows_error",
            "SELECT id, a <=> ROW(NULL::tsquery, 1)::rum_distance_query "
            "FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'alpha') "
            "ORDER BY a <=> ROW(NULL::tsquery, 1)::rum_distance_query, id",
            expected_sqlstate="XX000",
        )
        self.run_pair(
            "null_empty_error",
            "null_query_field_zero_rows_no_error",
            "SELECT id, (a <=> ROW(NULL::tsquery, 1)::rum_distance_query)::text "
            "FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'nonexistent_lexeme_xyz') "
            "ORDER BY a <=> ROW(NULL::tsquery, 1)::rum_distance_query, id",
        )
        self.run_pair(
            "null_empty_error",
            "desc_order_exact_match",
            "SELECT id, (a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query), 'hex') "
            "FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english', 'alpha') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query DESC, id",
            require_order_by_in_index=False,
        )
        self.run_pair(
            "null_empty_error",
            "asc_nulls_first_exact_match",
            "SELECT id, (a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query), 'hex') "
            "FROM canary.docs "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query ASC NULLS FIRST, id",
            require_index_scan=False,
            require_order_by_in_index=False,
        )

        # ---- Group 6: Rescan & parameterized execution ----
        self.run_prepared_rescan()
        self.run_pair(
            "rescan_and_params",
            "lateral_nested_loop_rescan_4loops",
            "WITH params(pid, dq) AS ("
            "  VALUES "
            "    (1, ROW(to_tsquery('pg_catalog.english', 'alpha'), 0)::rum_distance_query), "
            "    (2, ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query), "
            "    (3, ROW(to_tsquery('pg_catalog.english', 'alpha | beta'), NULL::int)::rum_distance_query), "
            "    (4, NULL::rum_distance_query)"
            ") "
            "SELECT p.pid, r.id, r.dist::text, r.dist_hex "
            "FROM params p CROSS JOIN LATERAL ("
            "  SELECT d.id, (d.a <=> p.dq) AS dist, encode(float4send(d.a <=> p.dq), 'hex') AS dist_hex "
            "  FROM canary.docs d "
            "  ORDER BY d.a <=> p.dq, d.id LIMIT 4"
            ") r ORDER BY p.pid, r.dist NULLS LAST, r.id",
            expected_index="rum_norm_idx",
            expected_relation="docs",
            min_loops=4,
        )

        # ---- Group 7: MVCC / HOT & duplicates ----
        self.run_mvcc_hot_suite()

        # ---- Group 8: Unaffected stock opclasses ----
        self.run_pair(
            "stock_unaffected",
            "stock_tsvector_ops",
            "SELECT id, (tsv <=> to_tsquery('pg_catalog.english', 'alpha'))::text, "
            "encode(float4send(tsv <=> to_tsquery('pg_catalog.english', 'alpha')), 'hex') "
            "FROM canary.stock_tbl WHERE tsv @@ to_tsquery('pg_catalog.english', 'alpha') "
            "ORDER BY tsv <=> to_tsquery('pg_catalog.english', 'alpha'), id",
            expected_index="stock_tsv_idx",
            expected_relation="stock_tbl",
        )
        self.run_pair(
            "stock_unaffected",
            "stock_tsvector_hash_ops",
            "SELECT id, (tsv <=> to_tsquery('pg_catalog.english', 'alpha'))::text "
            "FROM canary.stock_tbl WHERE tsv @@ to_tsquery('pg_catalog.english', 'alpha') "
            "ORDER BY tsv <=> to_tsquery('pg_catalog.english', 'alpha'), id",
            expected_index="stock_tsvh_idx",
            expected_relation="stock_tbl",
        )
        self.run_pair(
            "stock_unaffected",
            "stock_timestamp_ops",
            "SELECT id, (ts <=> '2026-01-03 00:00:00'::timestamp)::text "
            "FROM canary.stock_tbl WHERE ts IS NOT NULL "
            "ORDER BY ts <=> '2026-01-03 00:00:00'::timestamp, id",
            expected_index="stock_ts_idx",
            expected_relation="stock_tbl",
        )
        self.run_pair(
            "stock_unaffected",
            "stock_timestamptz_ops",
            "SELECT id, (tstz <=> '2026-01-03 00:00:00+00'::timestamptz)::text "
            "FROM canary.stock_tbl WHERE tstz IS NOT NULL "
            "ORDER BY tstz <=> '2026-01-03 00:00:00+00'::timestamptz, id",
            expected_index="stock_tstz_idx",
            expected_relation="stock_tbl",
        )
        self.run_pair(
            "stock_unaffected",
            "stock_inet_ops",
            "SELECT id, ip::text FROM canary.stock_tbl "
            "WHERE ip >= '10.0.0.2'::inet ORDER BY id",
            expected_index="stock_inet_idx",
            expected_relation="stock_tbl",
            require_order_by_in_index=False,
        )
        self.run_pair(
            "stock_unaffected",
            "stock_cidr_ops",
            "SELECT id, ip::text, net::text FROM canary.stock_tbl "
            "WHERE net >= '10.0.0.0/24'::cidr ORDER BY id",
            expected_index="stock_cidr_idx",
            expected_relation="stock_tbl",
            require_order_by_in_index=False,
        )
        self.run_pair(
            "stock_unaffected",
            "stock_text_ops",
            "SELECT id, txt FROM canary.stock_tbl WHERE txt >= 'apricot'::text ORDER BY id",
            expected_index="stock_text_idx",
            expected_relation="stock_tbl",
            require_order_by_in_index=False,
        )
        self.run_pair(
            "stock_unaffected",
            "stock_varchar_ops",
            "SELECT id, txt, vch FROM canary.stock_tbl WHERE vch >= 'apricot'::varchar ORDER BY id",
            expected_index="stock_vch_idx",
            expected_relation="stock_tbl",
            require_order_by_in_index=False,
        )
        self.run_pair(
            "stock_unaffected",
            "stock_anyarray_ops",
            "SELECT id, arr::text FROM canary.stock_tbl WHERE arr && ARRAY[1,3]::int4[] ORDER BY id",
            expected_index="stock_arr_idx",
            expected_relation="stock_tbl",
            require_order_by_in_index=False,
        )

        # ---- Group 9: Resource boundary (2,000 rows LIMIT 1) & cancellation ----
        mem_before = _get_process_memory_bytes(self.postmaster_pid)
        self.run_pair(
            "resource_and_cancel",
            "scale_2000_limit_1_footprint",
            "SELECT id, (a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query)::text, "
            "encode(float4send(a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query), 'hex') "
            "FROM canary.docs_scale WHERE a @@ to_tsquery('pg_catalog.english', 'alpha') "
            "ORDER BY a <=> ROW(to_tsquery('pg_catalog.english', 'alpha'), 2)::rum_distance_query, id LIMIT 1",
            expected_index="rum_scale_norm_idx",
            expected_relation="docs_scale",
            extra_check=lambda _ir, sr, _in, _sn: (
                bool(sr) and sr[0].split("|", 1)[0] == "1997",
                "SCALE_TOP1_UNEXPECTED",
                {"expectedTop1Id": 1997, "observedOracleTop1Id": sr[0].split("|", 1)[0] if sr else None},
            ),
        )
        mem_after = _get_process_memory_bytes(self.postmaster_pid)
        self.run_cancellation_check()

        return {
            "status": "PASS_DIFFERENTIAL_CANARY" if self.failed_cases == 0 and self.total_cases > 0 else "CANARY_FAILED",
            "totalCases": self.total_cases,
            "passedCases": self.passed_cases,
            "failedCases": self.failed_cases,
            "postmasterMemoryBeforeScale": mem_before,
            "postmasterMemoryAfterScale": mem_after,
            "groups": self.groups,
        }


def run_canary(psql_exe, psql_args_for_db, env, cwd, postmaster_pid=0):
    return CanaryRunner(psql_exe, psql_args_for_db, env, cwd, postmaster_pid=postmaster_pid).run_all()
