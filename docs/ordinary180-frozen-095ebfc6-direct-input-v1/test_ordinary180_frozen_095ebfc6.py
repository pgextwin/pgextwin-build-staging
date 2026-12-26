#!/usr/bin/env python3
import hashlib
import json
import re
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
JSONL_PATH = PACK_DIR / "ordinary180-frozen-095ebfc6-slots.jsonl"
SUMMARY_PATH = PACK_DIR / "ordinary180-frozen-095ebfc6-summary.json"

FROZEN_HEAD = "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
COMMON_SHA = "43eada5572f3f4037ea263743fa50dcc267f22ccd224ea07ef3d2fa7942de7be"
INDEX_SHA = "a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63"
PLAN_SHA = "bf0adbee37d54c3b7003dc15a52a83e924c83f40174eb878b2c67042cda332fa"
WF_SHA = "15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a"

EXCLUDED_FULL_EXTENSIONS = {
    "plpgsql_check", "q3c",
    "h3", "http", "hypopg", "odbc_fdw", "orafce", "pg_cron",
    "pg_show_plans", "pg_squeeze", "pg_stat_monitor", "pg_tle", "pglogical",
    "pgmq", "pgq", "pldebugger", "roaringbitmap", "set_user",
}
EXCLUDED_PARTIAL_SLOTS = {"pg_hint_plan|17", "pg_hint_plan|18", "pg_hint_plan|19"}

FORBIDDEN_STRINGS = [
    "OWNER_PRIVATE_EVIDENCE_STORE",
    "bbcb6e440e",
    "9cad39bc0e",
    "98b2e6a9a3823ce136765a99dd03ec967a0fff8e",
    "1717da22",
    "/tmp/",
    "/working_dir/",
]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def test_counts_ordinals_and_digest():
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    raw = JSONL_PATH.read_bytes()
    assert len(raw) == summary["artifacts"]["jsonlBytes"]
    assert hashlib.sha256(raw).hexdigest() == summary["artifacts"]["jsonlSha256"]

    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    assert len(rows) == 180
    assert summary["counts"]["readyDirectInputBefore"] == 0
    assert summary["counts"]["readyDirectInputAfter"] == 180
    assert summary["counts"]["readyDirectInputIncrement"] == 180
    assert summary["counts"]["formalBindingCount"] == 0

    slots = [r["slot"] for r in rows]
    ordinals = [r["ordinalIn296Plan"] for r in rows]
    assert len(set(slots)) == 180
    assert len(set(ordinals)) == 180
    assert ordinals == summary["ordinalsIn296Plan"]["list"]
    assert all(46 <= o <= 296 for o in ordinals)
    assert all(not (247 <= o <= 251) for o in ordinals)
    assert all(not (290 <= o <= 294) for o in ordinals)


def test_frozen_pins_and_non_duplication():
    rows = [json.loads(line) for line in JSONL_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    for r in rows:
        assert r["extension"] not in EXCLUDED_FULL_EXTENSIONS, f"Unexpected overlap extension: {r['extension']}"
        assert r["slot"] not in EXCLUDED_PARTIAL_SLOTS, f"Unexpected overlap slot: {r['slot']}"
        assert r["dispatchTarget"]["expected_commit"] == FROZEN_HEAD
        assert r["dispatchTarget"]["workflowRawSha256"] == WF_SHA
        pins = r["frozenRecipeAndSourcePins"]
        assert pins["effectiveRecipesIndexSha256"] == INDEX_SHA
        assert pins["slotPlanSha256"] == PLAN_SHA
        assert pins["commonCandidateFilesSha256"] == COMMON_SHA
        assert len(pins["effectiveRecipeSha256"]) == 64
        assert len(pins["manifestSha256"]) == 64
        assert len(pins["extensionTreeSha256"]) == 64
        assert r["operatorSuppliedAtDispatch"]["fabricated"] is False
        assert r["operatorSuppliedAtDispatch"]["private_input_envelope"] is None
        assert r["operatorSuppliedAtDispatch"]["sdk_preflight"] is None
        assert r["formalBindingCount"] == 0


def test_governance_and_hygiene():
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    gov = summary["governance"]
    assert gov["draftOnly"] is True
    assert gov["formalCatalogInclusion"] is False
    assert gov["published"] is False
    assert gov["signed"] is False
    assert gov["merged"] is False
    assert gov["dispatched"] is False
    assert gov["upstreamSent"] is False
    assert gov["formalBindingCount"] == 0
    assert gov["noticeBoundReadyBatchRestarted"] is False

    for path in sorted(PACK_DIR.rglob("*")):
        if not path.is_file() or path.name == Path(__file__).name:
            continue
        text = path.read_text(encoding="utf-8")
        for forbidden in FORBIDDEN_STRINGS:
            assert forbidden not in text, f"Forbidden string {forbidden!r} in {path}"
        emails = EMAIL_RE.findall(text)
        assert not emails, f"Unexpected email(s) {emails} in {path}"


def main():
    tests = [
        ("counts_ordinals_and_digest", test_counts_ordinals_and_digest),
        ("frozen_pins_and_non_duplication", test_frozen_pins_and_non_duplication),
        ("governance_and_hygiene", test_governance_and_hygiene),
    ]
    for name, fn in tests:
        fn()
        print(f"PASS: {name}")
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")


if __name__ == "__main__":
    main()
