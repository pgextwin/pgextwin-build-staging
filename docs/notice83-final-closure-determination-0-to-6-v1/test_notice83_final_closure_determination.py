#!/usr/bin/env python3
import csv
import json
import re
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "notice83-final-closure-determination.json"
CSV_PATH = PACK_DIR / "notice83-final-closure-ledger.csv"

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


def test_partition_and_priority(manifest):
    assert manifest["priorityExecuted"] == "PRIORITY_2_NOTICE_FINAL_CLOSURE_DETERMINATION_DIRECT_INPUT"
    assert manifest["priority1Check"]["new095ebfc6NoticeSlotsFound"] == 0
    counts = manifest["counts"]
    det = manifest["determinedSlots"]
    undet = manifest["undeterminedSlots"]

    assert counts["totalNoticeSlots"] == 83
    assert counts["numeratorBefore"] == 0
    assert counts["numeratorAfter"] == 6
    assert counts["increment"] == 6
    assert counts["determinedSlots"] == len(det) == 6
    assert counts["undeterminedSlots"] == len(undet) == 77
    assert counts["declaredNoticeDeltasMatched"] == 13
    assert counts["zipLicenseMembersVerified"] == 19

    det_keys = {d["slot"] for d in det}
    undet_keys = {u["slot"] for u in undet}
    assert det_keys.isdisjoint(undet_keys)
    assert len(det_keys | undet_keys) == 83
    assert det_keys == {"pg_cron|16", "orafce|15", "orafce|16", "orafce|17", "orafce|18", "orafce|19"}


def test_evidence_and_csv_consistency(manifest):
    for d in manifest["determinedSlots"]:
        assert d["determinationStatus"] == "DETERMINED_DIAGNOSTIC_INPUT_COMPLETE_FORMAL_HOLD"
        assert d["formalClosure"] is False
        assert d["formalBindingCount"] == 0
        ch = d["checks"]
        assert ch["buildExitZero"] is True
        assert ch["cleanupSafe"] is True
        assert ch["sdkOriginalDeleted"] is True
        assert ch["driverWorkspaceRemoved"] is True
        assert ch["egressRulesRemoved"] is True
        assert ch["taskRemoved"] is True
        assert ch["workspaceRemoved"] is True
        assert ch["spdx23Validated"] is True
        assert ch["allDeclaredNoticeDeltasMatched"] is True
        assert ch["matchedNoticeDeltaCount"] == ch["declaredNoticeDeltaCount"]
        assert d["evidence"]["hasSdkPreflightEcho"] is True
        assert isinstance(d["evidence"]["guardObservedEpoch"], int)
        assert d["evidence"]["candidateHead"] == "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
        assert d["evidence"]["spdxPr"] == 1070
        assert len(d["openFormalConditions"]) >= 3

    for u in manifest["undeterminedSlots"]:
        assert u["determinationStatus"] == "UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT"
        assert u["formalClosure"] is False

    with CSV_PATH.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 83
    det_rows = [r for r in rows if r["determinationStatus"] == "DETERMINED_DIAGNOSTIC_INPUT_COMPLETE_FORMAL_HOLD"]
    undet_rows = [r for r in rows if r["determinationStatus"] == "UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT"]
    assert len(det_rows) == 6
    assert len(undet_rows) == 77


def test_governance_and_hygiene(manifest):
    gov = manifest["governance"]
    assert gov["draftOnly"] is True
    assert gov["formalCatalogInclusion"] is False
    assert gov["published"] is False
    assert gov["signed"] is False
    assert gov["merged"] is False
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
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    tests = [
        ("partition_and_priority", test_partition_and_priority),
        ("evidence_and_csv_consistency", test_evidence_and_csv_consistency),
        ("governance_and_hygiene", test_governance_and_hygiene),
    ]
    for name, fn in tests:
        fn(manifest)
        print(f"PASS: {name}")
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")


if __name__ == "__main__":
    main()
