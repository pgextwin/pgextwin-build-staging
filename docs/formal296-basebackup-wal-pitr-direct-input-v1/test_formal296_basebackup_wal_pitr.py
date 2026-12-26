import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
JSONL_PATH = ROOT / "formal296-basebackup-wal-pitr.jsonl"
SUMMARY_PATH = ROOT / "formal296-basebackup-wal-pitr-summary.json"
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


def test_basebackup_commands_and_pins():
    _, rows, summary = load_data()
    assert summary["frozenCandidate"]["frozenHead"] == FROZEN_HEAD
    assert summary["frozenCandidate"]["effectiveRecipesSha256"] == EFFECTIVE_RECIPES_SHA256
    hold_count = 0
    for r in rows:
        assert r["schema"] == "pgextwin.formal296-basebackup-wal-pitr-row.v1"
        pins = r["provenancePins"]
        assert pins["frozenHead"] == FROZEN_HEAD
        assert len(pins["effectiveRecipeSha256"]) == 64
        assert len(pins["manifestSha256"]) == 64
        assert len(pins["expectedSdkSha256"]) == 64

        bb = r["basebackupWalPitrInput"]
        assert bb["expectedZipFilename"].endswith(".zip")
        stem = bb["expectedZipFilename"][:-4]
        assert bb["backupDirName"] == f"{stem}.basebackup"
        assert "wal_level" in bb["walConfigCheckSql"]
        assert "pg_basebackup.exe" in bb["pgBasebackupCommandTemplate"]
        assert "pg_verifybackup.exe --exit-on-error" in bb["pgVerifybackupCommandTemplate"]
        assert "pg_extension" in bb["postRestoreExtensionCheckSql"]
        if bb["holdOwn01PolicyAGated"]:
            hold_count += 1
    assert hold_count == 4


def test_governance_zero_execution_and_non_fabrication():
    _, rows, summary = load_data()
    gov = summary["governance"]
    for key in (
        "basebackupExecutedCount",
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
        rec = r["basebackupReceiptTemplate"]
        assert rec["walSettingsChecked"] is False
        assert rec["basebackupSucceeded"] is False
        assert rec["verifybackupPassed"] is None
        assert rec["manifestSha256"] is None
        assert rec["postRestoreExtensionVerified"] is None
        assert rec["verifiedAtJst"] is None


def main():
    tests = [
        ("296_slots_and_digest", test_296_slots_and_digest),
        ("basebackup_commands_and_pins", test_basebackup_commands_and_pins),
        ("governance_zero_execution_and_non_fabrication", test_governance_zero_execution_and_non_fabrication),
    ]
    for name, fn in tests:
        fn()
        print(f"PASS: {name}")
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED")


if __name__ == "__main__":
    main()
