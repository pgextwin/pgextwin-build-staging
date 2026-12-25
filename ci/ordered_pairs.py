"""Inert #542/#547 adapter. Caller supplies an isolated psql session factory.
No credentials, process launching, installation or acceptance in this helper.
"""
from hashlib import sha256
import json


def require(ok, code):
    if not ok:
        raise ValueError(code)


def read_pairs(raw):
    require(sha256(raw).hexdigest() ==
            "d4b8c01af160c56ab69bc95c96bb0989eafac359d5b8d6a013e78d087c192c14",
            "WRONG_PAIR_MANIFEST")
    return json.loads(raw)["fixtureTemplate"]["pairs"]


def rows(lines):
    for line in lines:
        key, *bits = line.split("|")
        yield {"id": int(key), "rankHex": [None if b == "NULL" else b for b in bits]}


def run_pair(case, psql, rank):
    """psql(sql) returns stdout of one fresh -X -qAt -v ON_ERROR_STOP=1 session
    or raises on error. Use only with verified disposable fixtures and library.
    rank is the separately pinned rank_contract module from #547.
    """
    idx, oracle = case["orderedSql"], case["oracleFullSql"]
    fuzzy = 5 if case["id"] == "pure_fuzzy" else 0
    sql = rf"""\pset null NULL
SET search_path = pg_catalog, public;
BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;
LOAD '$libdir/rum';
SET LOCAL statement_timeout = '30s';
SET LOCAL max_parallel_workers_per_gather = 0;
SET LOCAL enable_bitmapscan = off;
SET LOCAL enable_indexonlyscan = off;
SET LOCAL enable_seqscan = off;
SET LOCAL enable_sort = off;
SET LOCAL enable_indexscan = on;
SET LOCAL rum_fuzzy_search_limit = {fuzzy};
SHOW rum_fuzzy_search_limit;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) {idx};
\echo INDEX_ROWS
{idx};
\echo ORACLE_PLAN
SET LOCAL enable_seqscan = on;
SET LOCAL enable_indexscan = off;
SET LOCAL enable_sort = on;
SET LOCAL rum_fuzzy_search_limit = 0;
SHOW rum_fuzzy_search_limit;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) {oracle};
\echo ORACLE_ROWS
{oracle};
ROLLBACK;
"""
    lines = psql(sql).splitlines()
    i, j, k = (lines.index(m) for m in ("INDEX_ROWS", "ORACLE_PLAN", "ORACLE_ROWS"))
    require(0 < i < j < k and lines[0] == str(fuzzy) and lines[j+1] == "0", "GUC_OR_FRAMING")
    ip = json.loads("\n".join(lines[1:i]))[0]["Plan"]
    op = json.loads("\n".join(lines[j+2:k]))[0]["Plan"]
    relation = case["table"]
    terms = op.get("Sort Key")
    require(isinstance(terms, list) and len(terms) == len(case["orderExpressions"]),
            "ORACLE_SORT_ARITY")
    rank.verify_oracle_plan(op, relation, terms)
    # These fixed statements have an identical ORDER BY. On PG19 the
    # deparser adds one extra pair of parentheses per Sort Key and emits
    # a single scalar Index Order By, joining multiple terms with AND.
    # Build the complete expected string from the independent full sort.
    # Never split a deparsed expression or accept partial/substring matches.
    require(all(t.startswith("((") and t.endswith("))") for t in terms), "SORT_FORM")
    keys = [t[1:-1] for t in terms]
    expected = keys[0] if len(keys) == 1 else "(" + " AND ".join(keys) + ")"
    if case["expectActualOrderedIndex"]:
        scan = ip
        if scan.get("Node Type") == "Limit":
            require(len(scan["Plans"]) == 1, "LIMIT_CHILDREN")
            scan = scan["Plans"][0]
        require(scan.get("Node Type") == "Index Scan" and
                scan.get("Relation Name") == relation and
                scan.get("Index Name") == case["expectedIndex"] and
                scan.get("Scan Direction") == "Forward" and
                (scan.get("Actual Loops") or 0) > 0, "ORDERED_PLAN_UNAVAILABLE")
        require(scan.get("Order By") == expected, "ORDER_KEY_SEQUENCE")
    else:
        require(case["limit"] == 0, "MISSING_PLAN_GATE")
    result = rank.compare_rank_window(list(rows(lines[i+1:j])), list(rows(lines[k+1:])),
                                      case["rankTypes"], case["offset"], case["limit"])
    return {"case": case["id"], "orderedPlan": case["expectActualOrderedIndex"], **result}
