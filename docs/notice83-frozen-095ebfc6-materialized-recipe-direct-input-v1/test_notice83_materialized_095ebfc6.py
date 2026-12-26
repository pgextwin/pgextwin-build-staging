#!/usr/bin/env python3
import hashlib
import json
import re
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
JSONL_PATH = PACK_DIR / "notice83-frozen-095ebfc6-materialized-slots.jsonl"
SUMMARY_PATH = PACK_DIR / "notice83-frozen-095ebfc6-materialized-summary.json"

FROZEN_HEAD = "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
COMMON_SHA = "43eada5572f3f4037ea263743fa50dcc267f22ccd224ea07ef3d2fa7942de7be"
INDEX_SHA = "a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63"
PLAN_SHA = "bf0adbee37d54c3b7003dc15a52a83e924c83f40174eb878b2c67042cda332fa"
WF_SHA = "15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a"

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


def test_83_slots_counts_and_digest():
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    raw = JSONL_PATH.read_bytes()
    assert len(raw) == summary["artifacts"]["jsonlBytes"]
    assert hashlib.sha256(raw).hexdigest() == summary["artifacts"]["jsonlSha256"]

    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    assert len(rows) == 83
    assert len({r["slot"] for r in rows}) == 83
    assert len({r["ordinalIn296Plan"] for r in rows}) == 83
    assert sum(1 for r in rows if r["planPartition"] == "priority_notice_22") == 22
    assert sum(1 for r in rows if r["planPartition"] == "ordinary_notice_61") == 61
    assert summary["counts"]["noticeCohortMaterializedBefore"] == 0
    assert summary["counts"]["noticeCohortMaterializedAfter"] == 83
    assert summary["counts"]["formal296PublicMaterializedBefore"] == 213
    assert summary["counts"]["formal296PublicMaterializedAfter"] == 296
    assert summary["counts"]["formalBindingCount"] == 0
    assert summary["counts"]["formalNoticeClosureCount"] == 0


def test_frozen_pins_and_non_fabrication():
    rows = [json.loads(line) for line in JSONL_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    for r in rows:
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
        assert r["formalNoticeClosureCount"] == 0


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
    assert gov["formalNoticeClosureCount"] == 0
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
        ("83_slots_counts_and_digest", test_83_slots_counts_and_digest),
        ("frozen_pins_and_non_fabrication", test_frozen_pins_and_non_fabrication),
        ("governance_and_hygiene", test_governance_and_hygiene),
    ]
    for name, fn in tests:
        fn()
        print(f"PASS: {name}")
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")


if __name__ == "__main__":
    main()
