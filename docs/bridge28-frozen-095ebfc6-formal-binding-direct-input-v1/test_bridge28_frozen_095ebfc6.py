#!/usr/bin/env python3
import hashlib
import json
import re
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
JSONL_PATH = PACK_DIR / "bridge28-frozen-095ebfc6-edges.jsonl"
SUMMARY_PATH = PACK_DIR / "bridge28-frozen-095ebfc6-summary.json"

FROZEN_HEAD = "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
LOCK_SHA = "4967273f64f43fc90bc87e3a76dfac2125b57de5ff7305318de03468d622f66b"
INDEX_SHA = "a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63"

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


def test_28_edges_and_digest():
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    raw = JSONL_PATH.read_bytes()
    assert len(raw) == summary["artifacts"]["jsonlBytes"]
    assert hashlib.sha256(raw).hexdigest() == summary["artifacts"]["jsonlSha256"]

    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    assert len(rows) == 28
    assert len({r["edgeId"] for r in rows}) == 28
    assert len({r["consumerSlot"] for r in rows}) == 12
    assert sum(1 for r in rows if r["edgeType"] == "CENTRAL_PROVIDER_EDGE") == 20
    assert sum(1 for r in rows if r["edgeType"] == "SELECTED_SDK_EDGE") == 8
    assert len(summary["ordinaryTimeseriesSdkSlotsSeparate"]) == 4
    assert summary["counts"]["readyDirectInputBefore"] == 0
    assert summary["counts"]["readyDirectInputAfter"] == 28
    assert summary["counts"]["readyDirectInputIncrement"] == 28
    assert summary["counts"]["formalBridgeBindingCount"] == 0
    assert summary["counts"]["formalBindingCount"] == 0
    assert summary["targetFrozenCandidate"]["head"] == FROZEN_HEAD
    assert summary["targetFrozenCandidate"]["providerSdkLockSha256"] == LOCK_SHA
    assert summary["targetFrozenCandidate"]["effectiveRecipesIndexSha256"] == INDEX_SHA


def test_non_fabrication_and_frozen_pins():
    rows = [json.loads(line) for line in JSONL_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    for r in rows:
        assert r["candidateHead"] == FROZEN_HEAD
        assert r["formalBindingCount"] == 0
        assert len(r["consumerFrozenRecipeSha256"]) == 64
        op = r["operatorSuppliedAtFormalBinding"]
        assert op["fabricated"] is False
        for k, v in op.items():
            if k != "fabricated":
                assert v is None, f"Expected null for {k} in {r['edgeId']}"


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
    assert gov["formalBridgeBindingCount"] == 0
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
        ("28_edges_and_digest", test_28_edges_and_digest),
        ("non_fabrication_and_frozen_pins", test_non_fabrication_and_frozen_pins),
        ("governance_and_hygiene", test_governance_and_hygiene),
    ]
    for name, fn in tests:
        fn()
        print(f"PASS: {name}")
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")


if __name__ == "__main__":
    main()
