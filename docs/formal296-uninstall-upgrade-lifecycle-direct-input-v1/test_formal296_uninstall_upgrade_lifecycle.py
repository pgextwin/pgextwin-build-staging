import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
JSONL_PATH = ROOT / "formal296-uninstall-upgrade-lifecycle.jsonl"
SUMMARY_PATH = ROOT / "formal296-uninstall-upgrade-lifecycle-summary.json"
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


def test_lifecycle_commands_teardown_and_pins():
    _, rows, summary = load_data()
    assert summary["frozenCandidate"]["frozenHead"] == FROZEN_HEAD
    assert summary["frozenCandidate"]["effectiveRecipesSha256"] == EFFECTIVE_RECIPES_SHA256
    slot_set = {r["slot"] for r in rows}
    hold_count = 0
    phase2_count = 0
    for r in rows:
        assert r["schema"] == "pgextwin.formal296-uninstall-upgrade-lifecycle-row.v1"
        pins = r["provenancePins"]
        assert pins["frozenHead"] == FROZEN_HEAD
        assert len(pins["effectiveRecipeSha256"]) == 64
        assert len(pins["manifestSha256"]) == 64
        assert len(pins["expectedSdkSha256"]) == 64

        lc = r["lifecycleDirectInput"]
        assert lc["expectedZipFilename"].endswith(".zip")
        assert f"pgextwin.exe upgrade {r['extension']} --pg {r['pgMajor']}" in lc["cliUpgradeCommandTemplate"]
        assert f"pgextwin.exe uninstall {r['extension']} --pg {r['pgMajor']}" == lc["cliUninstallCommandTemplate"]
        assert f'ALTER EXTENSION "{r["extension"]}" UPDATE;' == lc["alterExtensionUpdateSqlTemplate"]
        assert f'DROP EXTENSION IF EXISTS "{r["extension"]}" CASCADE;' == lc["dropExtensionSqlTemplate"]
        assert "Residual files remain" in lc["residualFileAbsenceCheckCommandTemplate"]
        assert "shared_preload_libraries" in lc["postUninstallServerHealthSql"]
        for c in lc["mustUninstallConsumersBeforeThisSlot"]:
            assert c in slot_set, f"unknown consumer slot {c}"
        if lc["mustUninstallConsumersBeforeThisSlot"]:
            assert lc["teardownPhase"] == 2
            phase2_count += 1
        else:
            assert lc["teardownPhase"] == 1
        if lc["holdOwn01PolicyAGated"]:
            hold_count += 1

    assert hold_count == 4
    assert phase2_count == summary["artifact"]["bridgeProviderSlotsPhase2Teardown"]


def test_governance_zero_execution_and_non_fabrication():
    _, rows, summary = load_data()
    gov = summary["governance"]
    for key in (
        "lifecycleExecutedCount",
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
        rec = r["lifecycleReceiptTemplate"]
        assert rec["upgradeVerified"] is False
        assert rec["uninstallVerified"] is False
        assert rec["residualFilesZero"] is None
        assert rec["postUninstallRestartHealthy"] is None
        assert rec["verifiedAtJst"] is None


def main():
    tests = [
        ("296_slots_and_digest", test_296_slots_and_digest),
        ("lifecycle_commands_teardown_and_pins", test_lifecycle_commands_teardown_and_pins),
        ("governance_zero_execution_and_non_fabrication", test_governance_zero_execution_and_non_fabrication),
    ]
    for name, fn in tests:
        fn()
        print(f"PASS: {name}")
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED")


if __name__ == "__main__":
    main()
