import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "formal296-postintegration-rollback.jsonl")
SUMMARY_PATH = os.path.join(HERE, "formal296-postintegration-rollback-summary.json")
README_PATH = os.path.join(HERE, "README.md")

FROZEN_HEAD = "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"


def load_all():
    with open(JSONL_PATH, "rb") as f:
        raw = f.read()
    rows = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        summary = json.load(f)
    return raw, rows, summary


def test_296_slots_blast_radius_and_digest():
    raw, rows, summary = load_all()
    assert len(rows) == 296
    assert [r["sequenceIndex"] for r in rows] == list(range(1, 297))
    assert len({r["slot"] for r in rows}) == 296
    assert sorted(r["ordinalIn296Plan"] for r in rows) == list(range(1, 297))
    assert hashlib.sha256(raw).hexdigest() == summary["packMetrics"]["postIntegrationJsonlSha256"]

    cascade = [r["slot"] for r in rows if r["rollbackBlastRadius"] == "CASCADE_BRIDGE_CONSUMERS"]
    isolated = [r["slot"] for r in rows if r["rollbackBlastRadius"] == "ISOLATED_SINGLE_SLOT"]
    assert len(cascade) == 12, f"Expected 12 cascade central providers, got {len(cascade)}"
    assert len(isolated) == 284
    assert summary["numeratorImpact"]["before"] == "0/296"
    assert summary["numeratorImpact"]["after"] == "296/296"
    assert summary["numeratorImpact"]["delta"] == 296
    print("PASS: 296_slots_blast_radius_and_digest")


def test_readback_checks_rollback_triggers_and_pins():
    _, rows, _ = load_all()
    notice_cnt = 0
    policy_a = []
    for r in rows:
        pins = r["frozen095ebfc6Pins"]
        assert pins["frozenHead"] == FROZEN_HEAD
        assert len(pins["effectiveRecipeSha256"]) == 64
        assert len(pins["expectedSdkSha256"]) == 64
        assert len(r["postIntegrationReadbackChecks"]) >= 4
        assert len(r["rollbackTriggerConditions"]) >= 3
        assert len(r["rollbackExecutionSteps"]) >= 3

        if r["rollbackBlastRadius"] == "CASCADE_BRIDGE_CONSUMERS":
            assert len(r["dependentBridgeConsumerSlots"]) >= 1
            assert any("TRIGGER_PROVIDER_FAILURE_CASCADE" in t for t in r["rollbackTriggerConditions"])
            assert "quarantine dependent bridge consumer slots" in r["rollbackExecutionSteps"][0]
        if r["requiresNoticeSpdxClosure"]:
            notice_cnt += 1
            assert any("TRIGGER_NOTICE_SPDX_MISMATCH" in t for t in r["rollbackTriggerConditions"])
        if r["requiresHoldOwn01PolicyA"]:
            policy_a.append(r["slot"])

    assert notice_cnt == 83
    assert sorted(policy_a) == ["timeseries|15", "timeseries|16", "timeseries|17", "timeseries|18"]
    print("PASS: readback_checks_rollback_triggers_and_pins")


def test_governance_zero_formal_and_non_fabrication():
    _, rows, summary = load_all()
    gov = summary["governance"]
    assert gov["draftPrOnly"] is True
    for k in (
        "formalIntegrationPerformed",
        "formalCatalogInclusion",
        "publication",
        "signing",
        "merging",
        "workflowDispatched",
        "upstreamContactSent",
        "externalSeoSubmissionPerformed",
        "restartedStoppedPr930NoticeBatch",
    ):
        assert gov[k] is False, f"Governance flag {k} must be False"

    for k in ("formalIntegrationCount", "formalPublishedCount", "formalSignedCount"):
        assert summary["numeratorImpact"][k] == 0

    for r in rows:
        assert r["formalIntegratedCount"] == 0
        assert r["formalPublishedCount"] == 0
        rec = r["postIntegrationAndRollbackReceiptTemplate"]
        assert rec["slot"] == r["slot"]
        assert rec["postIntegrationVerified"] is False
        assert rec["rollbackTriggered"] is False

    with open(README_PATH, "r", encoding="utf-8") as f:
        readme = f.read()
    assert FROZEN_HEAD in readme
    assert "0/296 -> 296/296" in readme
    print("PASS: governance_zero_formal_and_non_fabrication")


if __name__ == "__main__":
    test_296_slots_blast_radius_and_digest()
    test_readback_checks_rollback_triggers_and_pins()
    test_governance_zero_formal_and_non_fabrication()
    print("ALL 3/3 TESTS PASSED.")
