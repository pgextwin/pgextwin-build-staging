import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "formal296-preintegration-gates.jsonl")
SUMMARY_PATH = os.path.join(HERE, "formal296-preintegration-gate-summary.json")
README_PATH = os.path.join(HERE, "README.md")

FROZEN_HEAD = "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"


def load_all():
    with open(JSONL_PATH, "rb") as f:
        raw = f.read()
    rows = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        summary = json.load(f)
    return raw, rows, summary


def test_296_slots_exact_21_12_83_180_partition_and_digest():
    raw, rows, summary = load_all()
    assert len(rows) == 296
    assert [r["gateSequenceIndex"] for r in rows] == list(range(1, 297))
    assert len({r["slot"] for r in rows}) == 296
    assert sorted(r["ordinalIn296Plan"] for r in rows) == list(range(1, 297))
    assert hashlib.sha256(raw).hexdigest() == summary["gateMetrics"]["gatesJsonlSha256"]

    buckets = {}
    for r in rows:
        buckets[r["pr1095FirstBucket"]] = buckets.get(r["pr1095FirstBucket"], 0) + 1
    assert buckets == {"notice": 83, "ordinary": 180, "priority": 12, "simulation-pass": 21}
    assert summary["numeratorImpact"]["before"] == "0/296"
    assert summary["numeratorImpact"]["after"] == "296/296"
    assert summary["numeratorImpact"]["delta"] == 296
    print("PASS: 296_slots_exact_21_12_83_180_partition_and_digest")


def test_per_slot_gate_rules_and_frozen_pins():
    _, rows, summary = load_all()
    policy_a = []
    pllua16 = []
    for r in rows:
        pins = r["frozen095ebfc6Pins"]
        assert pins["frozenHead"] == FROZEN_HEAD
        assert len(pins["effectiveRecipeSha256"]) == 64
        assert len(pins["expectedSdkSha256"]) == 64
        assert len(r["pr1095SimulationKey"]) == 64

        gates = r["requiredPreIntegrationGates"]
        assert r["requiredGateCount"] == len(gates) >= 4
        if r["pr1095FirstBucket"] == "priority":
            assert "GATE_05_PRIORITY12_PRODUCER_EVIDENCE_PR1089" in gates
        elif r["pr1095FirstBucket"] == "notice":
            assert "GATE_06_NOTICE83_PRODUCER_BINDING_AND_SYFT_SPDX23_PR1099" in gates
        elif r["pr1095FirstBucket"] == "ordinary":
            assert "GATE_07_ORDINARY180_SELECTOR_ADOPTION_PR1085_PR1094" in gates

        if r["requiresHoldOwn01PolicyA"]:
            assert "GATE_10_HOLD_OWN_01_OWNER_POLICY_A_APPROVAL" in gates
            policy_a.append(r["slot"])
        if r["requiresPllua16AdapterFix"]:
            assert "GATE_08_PLLUA16_ADAPTER_PREPARATION_PIN_PR1080" in gates
            pllua16.append(r["slot"])

    assert sorted(policy_a) == ["timeseries|15", "timeseries|16", "timeseries|17", "timeseries|18"]
    assert pllua16 == ["pllua|16"]
    print("PASS: per_slot_gate_rules_and_frozen_pins")


def test_governance_zero_formal_integration_and_non_fabrication():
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
        "repositoryMutationsPerformed",
    ):
        assert gov[k] is False, f"Governance flag {k} must be False"
    assert summary["numeratorImpact"]["formalIntegrationCount"] == 0

    for r in rows:
        assert r["formalIntegratedCount"] == 0
        rec = r["formalIntegrationDecisionRecord"]
        assert rec["slot"] == r["slot"]
        assert rec["allPreIntegrationGatesCleared"] is False
        assert rec["formalIntegrated"] is False
        assert rec["clearedGates"] == []

    with open(README_PATH, "r", encoding="utf-8") as f:
        readme = f.read()
    assert FROZEN_HEAD in readme
    assert "0/296 -> 296/296" in readme
    print("PASS: governance_zero_formal_integration_and_non_fabrication")


if __name__ == "__main__":
    test_296_slots_exact_21_12_83_180_partition_and_digest()
    test_per_slot_gate_rules_and_frozen_pins()
    test_governance_zero_formal_integration_and_non_fabrication()
    print("ALL 3/3 TESTS PASSED.")
