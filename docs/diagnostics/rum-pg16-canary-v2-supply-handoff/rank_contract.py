"""Pure, local-only checks for repaired RUM differential canary.
No network, PostgreSQL invocation, data collection, or dispatch.
Future reviewed runtime harness passes parsed EXPLAIN JSON and typed row facts.
"""
from collections import Counter
from itertools import groupby
import math
import re
import struct


def require(ok, code):
    if not ok:
        raise ValueError(code)


def rank_component(token, typ):
    require(typ in ("float4", "float8"), "UNSUPPORTED_RANK_TYPE")
    if token is None:
        return (2, 0.0)  # SQL NULLS LAST
    size, fmt = (8, ">f") if typ == "float4" else (16, ">d")
    require(isinstance(token, str) and re.fullmatch(r"[0-9a-f]{%d}" % size, token),
            "INVALID_TYPED_DISTANCE")
    value = struct.unpack(fmt, bytes.fromhex(token))[0]
    if math.isnan(value):
        return (1, 0.0)  # PostgreSQL float_ops NaN above all non-NULL non-NaN
    return (0, value)  # -0/+0 are comparator ties; raw values still compared per ID


def normalize_rows(rows, types):
    require(isinstance(rows, list) and len(types) > 0, "INVALID_ROW_LIST")
    seen = set()
    out = []
    prev = None
    for row in rows:
        require(isinstance(row, dict) and set(row) == {"id", "rankHex"}, "ROW_SCHEMA")
        i = row["id"]
        vals = row["rankHex"]
        require(type(i) is int and i not in seen, "DUPLICATE_OR_INVALID_ID")
        require(isinstance(vals, list) and len(vals) == len(types), "ORDER_KEY_COUNT")
        seen.add(i)
        key = tuple(rank_component(t, ty) for t, ty in zip(vals, types))
        require(prev is None or prev <= key, "RANK_SEQUENCE_NOT_ASC_NULLS_LAST")
        prev = key
        out.append((key, (i, tuple(vals))))
    return out


def compare_rank_window(actual, oracle_full, types, offset=0, limit=None):
    """Compare actual ORDER BY *distance keys only* with full oracle.
    Do not sort actual output. Within SQL-equivalent ties any legal membership
    is permitted for a partial LIMIT/OFFSET boundary; all other groups must
    contain exactly the oracle members. Every actual typed bit pattern is
    checked for its real ID; group order/count must remain identical.
    Explicit nonindexable suffix tests use compare_explicit_order separately.
    """
    require(type(offset) is int and offset >= 0 and
            (limit is None or (type(limit) is int and limit >= 0)), "INVALID_WINDOW")
    a = normalize_rows(actual, types)
    o = normalize_rows(oracle_full, types)
    stop = len(o) if limit is None else min(len(o), offset + limit)
    count = max(0, stop - min(offset, len(o)))
    require(len(a) == count, "WINDOW_ROW_COUNT")
    wanted = []
    n = 0
    for rank, group in groupby(o, key=lambda r: r[0]):
        rows = [member for _, member in group]
        take = max(0, min(n + len(rows), stop) - max(n, offset))
        if take:
            wanted.append((rank, take, Counter(rows), take == len(rows)))
        n += len(rows)
    got = [(rank, Counter(member for _, member in group))
           for rank, group in groupby(a, key=lambda r: r[0])]
    require(len(got) == len(wanted), "RANK_GROUP_COUNT")
    partial = 0
    for (grank, members), (want_rank, take, universe, complete) in zip(got, wanted):
        require(grank == want_rank, "RANK_GROUP_SEQUENCE")
        require(sum(members.values()) == take, "TIE_GROUP_MULTIPLICITY")
        if complete:
            require(members == universe, "COMPLETE_TIE_GROUP_MEMBERS")
        else:
            partial += 1
            require(not (members - universe), "PARTIAL_TIE_GROUP_MEMBERS")
    return {"exactRankAndWindowMembership": True, "rows": len(a),
            "rankGroups": len(got), "partialTieBoundaryGroups": partial,
            "zeroWindowEqualityOnly": limit == 0}


def compare_explicit_order(actual, oracle, types):
    """ID/suffix-ordered SQL requires exact sequence; do not claim KNN
    unless separately passing the actual order-prefix plan gate."""
    a = normalize_rows(actual, types)
    o = normalize_rows(oracle, types)
    require(a == o, "EXPLICIT_ORDER_SEQUENCE")
    return {"explicitSequenceEqual": True, "rows": len(a)}


def walk(root, ancestors=()):
    require(isinstance(root, dict), "PLAN_NODE")
    yield root, ancestors
    for child in root.get("Plans", []) or []:
        yield from walk(child, ancestors + (root,))


def order_list(node, key):
    r = node.get(key, [])
    require(isinstance(r, list) and all(isinstance(x, str) for x in r), "PLAN_ORDER_SCHEMA")
    return tuple(r)


def verify_index_order_plan(root, relation, index, bound_order_expressions, min_loops=1,
                            allow_suffix_incremental_sort=False):
    """Actual EXPLAIN ANALYZE subtree, not disabled-GUC assumptions.
    Caller binds expected deparsed Order By terms to the concrete SQL/catalog
    operator identity first. Never simply test whether '<=>' occurs.
    For LATERAL pass the reviewed inner subtree (not the outer output sort).
    """
    expected = tuple(bound_order_expressions)
    require(len(expected) > 0, "NO_EXPECTED_ORDER_KEYS")
    target = [(n, a) for n, a in walk(root)
              if n.get("Node Type") == "Index Scan" and n.get("Index Name") == index
              and n.get("Relation Name") == relation]
    require(len(target) == 1, "EXPECTED_INDEX_SCAN_NOT_UNIQUE")
    node, ancestors = target[0]
    require(type(node.get("Actual Loops")) in (int, float) and node["Actual Loops"] >= min_loops,
            "INDEX_NOT_EXECUTED_OR_RESCAN_MISSING")
    require(order_list(node, "Order By") == expected, "INDEX_ORDER_KEY_SEQUENCE_NOT_PROVEN")
    for parent in ancestors:
        kind = parent.get("Node Type")
        require(kind not in ("Sort", "Gather", "Gather Merge"), "FULL_ORDER_PREFIX_RESCUED")
        if kind == "Incremental Sort":
            require(allow_suffix_incremental_sort and
                    order_list(parent, "Presorted Key") == expected and
                    order_list(parent, "Sort Key")[:len(expected)] == expected,
                    "INCREMENTAL_SORT_PREFIX_NOT_PROVEN")
    return {"actualOrderedIndex": True, "orderedKeyCount": len(expected),
            "loops": node["Actual Loops"]}


def verify_oracle_plan(root, relation, bound_sort_expressions):
    nodes = list(walk(root))
    expected = tuple(bound_sort_expressions)
    seq = [(n, a) for n, a in nodes if n.get("Node Type") == "Seq Scan"
           and n.get("Relation Name") == relation]
    require(len(seq) == 1 and (seq[0][0].get("Actual Loops") or 0) >= 1, "ORACLE_SEQ_SCAN_NOT_EXECUTED")
    require(not any(n.get("Node Type") in ("Index Scan", "Index Only Scan", "Bitmap Heap Scan")
                    and n.get("Relation Name") == relation for n, _ in nodes), "ORACLE_INDEX_PATH")
    require(any(n.get("Node Type") == "Sort" and order_list(n, "Sort Key") == expected
                and (n.get("Actual Loops") or 0) >= 1 for n in seq[0][1]), "ORACLE_EXACT_SORT_NOT_EXECUTED")
    return {"actualSeqScanAndExactSort": True, "orderedKeyCount": len(expected)}
