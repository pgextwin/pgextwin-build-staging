import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
JSONL_PATH = ROOT / "formal296-checkpoint-io-bgwriter.jsonl"
SUMMARY_PATH = ROOT / "formal296-checkpoint-io-bgwriter-summary.json"
FROZEN_HEAD = "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
EFFECTIVE_RECIPES_SHA256 = "a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63"


def load_data():
    raw = JSONL_PATH.read_bytes()
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    return raw, rows, summary


def test_296_slots_and_digest():
    raw, rows, summary = load_data()
    assert len(rows) == 296, f"expected 296 rows, got {len(rows)}"
    assert len({r["slot"] for r in rows}) == 296, "duplicate slots found"
    assert [r["ordinalIn296Plan"] for r in rows] == list(range(1, 297))
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == summary["artifact"]["jsonlSha256"], "JSONL SHA-256 mismatch"
    assert summary["artifact"]["slotCount"] == 296
    assert summary["artifact"]["extensionCount"] == 63
    assert summary["artifact"]["holdOwn01PolicyAGatedSlots"] == 4


def test_version_aware_io_sql_and_pins():
    _, rows, summary = load_data()
    assert summary["frozenCandidate"]["frozenHead"] == FROZEN_HEAD
    assert summary["frozenCandidate"]["effectiveRecipesSha256"] == EFFECTIVE_RECIPES_SHA256
    hold_count = 0
    for r in rows:
        assert r["schema"] == "pgextwin.formal296-checkpoint-io-bgwriter-row.v1"
        pins = r["provenancePins"]
        assert pins["frozenHead"] == FROZEN_HEAD
        assert len(pins["effectiveRecipeSha256"]) == 64
        assert len(pins["manifestSha256"]) == 64
        assert len(pins["expectedSdkSha256"]) == 64

        ci = r["checkpointIoDirectInput"]
        assert ci["expectedZipFilename"].endswith(".zip")
        assert ci["checkpointTriggerSql"] == "CHECKPOINT;"
        if r["pgMajor"] >= 17:
            assert "pg_stat_checkpointer" in ci["bgwriterOrCheckpointerSql"]
        else:
            assert "pg_stat_bgwriter" in ci["bgwriterOrCheckpointerSql"]
        if r["pgMajor"] >= 16:
            assert "pg_stat_io" in ci["ioStatsSql"]
        else:
            assert "pg_statio_user_tables" in ci["ioStatsSql"]
        assert "psql.exe" in ci["psqlCommandTemplate"]
        if ci["holdOwn01PolicyAGated"]:
            hold_count += 1
    assert hold_count == 4


def test_governance_zero_execution_and_non_fabrication():
    _, rows, summary = load_data()
    gov = summary["governance"]
    for key in (
        "checkpointIoExecutedCount",
        "formalPublishedCount",
        "formalIntegrationCount",
        "formalSignedCount",
        "dispatchExecutedCount",
        "upstreamSentCount",
    ):
        assert gov[key] == 0, f"{key} must be 0"
    assert gov["holdOwn01Unmodified"] is True
    assert gov["frozenHeadUnmodified"] is True
    for r in rows:
        rec = r["checkpointIoReceiptTemplate"]
        assert rec["checkpointSucceeded"] is False
        assert rec["bgwriterOrCheckpointerSampled"] is None
        assert rec["ioStatsSampled"] is None
        assert rec["fsyncErrorsZero"] is None
        assert rec["measuredAtJst"] is None


def main():
    tests = [
        ("296_slots_and_digest", test_296_slots_and_digest),
        ("version_aware_io_sql_and_pins", test_version_aware_io_sql_and_pins),
        ("governance_zero_execution_and_non_fabrication", test_governance_zero_execution_and_non_fabrication),
    ]
    for name, fn in tests:
        fn()
        print(f"PASS: {name}")
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED")


if __name__ == "__main__":
    main()
