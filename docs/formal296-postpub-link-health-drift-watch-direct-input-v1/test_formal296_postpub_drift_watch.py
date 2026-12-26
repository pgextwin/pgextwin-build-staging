#!/usr/bin/env python3
"""Offline tests for frozen-095ebfc6 296-slot post-publication link-health & drift-watch pack."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "formal296-postpub-link-health-drift-watch.jsonl")
SUMMARY_PATH = os.path.join(HERE, "formal296-postpub-link-health-drift-watch-summary.json")
README_PATH = os.path.join(HERE, "README.md")


def load_all():
    with open(JSONL_PATH, "rb") as f:
        raw = f.read()
    rows = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        summary = json.load(f)
    with open(README_PATH, "r", encoding="utf-8") as f:
        readme = f.read()
    return raw, rows, summary, readme


def test_1_296_slots_and_digest():
    raw, rows, summary, readme = load_all()
    assert len(rows) == 296
    assert len({r["slot"] for r in rows}) == 296
    assert len({r["extension"] for r in rows}) == 63
    assert [r["ordinalIn296Plan"] for r in rows] == list(range(1, 297))
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == summary["packMetrics"]["jsonlSha256"]
    assert digest in readme
    assert summary["numeratorImpact"]["before"] == "0/296"
    assert summary["numeratorImpact"]["after"] == "296/296"
    assert summary["numeratorImpact"]["delta"] == 296
    print("PASS: 296_slots_and_digest")


def test_2_link_health_and_upstream_probes():
    _, rows, summary, _ = load_all()
    spdx_c = sum(1 for r in rows if r["linkHealthChecks"]["spdxSbomUrlTemplate"] is not None)
    policy_c = sum(1 for r in rows if r["linkHealthChecks"]["activeOnlyAfterHoldOwn01Clearance"])
    assert spdx_c == 83 == summary["packMetrics"]["spdxSbomCheckedSlots"]
    assert policy_c == 4 == summary["packMetrics"]["policyAGatedSlots"]
    for r in rows:
        lhc = r["linkHealthChecks"]
        udw = r["upstreamDriftWatch"]
        assert lhc["expectedHttpStatus"] == 200
        assert lhc["verifyZipHeadCommand"].startswith("curl -fsIL ")
        assert lhc["verifyPageHeadCommand"].startswith("curl -fsIL ")
        assert udw["readOnlyTagProbeUrl"].startswith("https://")
        assert len(udw["pinnedCommit"]) == 40
        assert r["provenancePins"]["frozenHead"] == "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
    print("PASS: link_health_and_upstream_probes")


def test_3_governance_zero_execution_and_non_fabrication():
    _, rows, summary, _ = load_all()
    ni = summary["numeratorImpact"]
    for k in [
        "monitorExecutedCount", "formalPublishedCount", "formalIntegrationCount",
        "formalSignedCount", "dispatchExecutedCount", "upstreamSentCount"
    ]:
        assert ni[k] == 0
    gov = summary["governance"]
    assert gov["draftPrOnly"] is True
    for k in [
        "monitorExecuted", "formalCatalogInclusion", "formalPublished",
        "formalSigned", "merging", "workflowDispatched", "upstreamContactSent",
        "repoMutated", "restartedStoppedPr930NoticeBatch", "frozenHeadModified"
    ]:
        assert gov[k] is False
    for r in rows:
        mrt = r["monitorReceiptTemplate"]
        assert mrt["monitorExecuted"] is False
        assert mrt["lastCheckedAtJst"] is None
        assert mrt["zipHttpStatus"] is None
        assert mrt["pageHttpStatus"] is None
        assert mrt["driftDetected"] is False
    print("PASS: governance_zero_execution_and_non_fabrication")


if __name__ == "__main__":
    tests = [
        test_1_296_slots_and_digest,
        test_2_link_health_and_upstream_probes,
        test_3_governance_zero_execution_and_non_fabrication,
    ]
    for fn in tests:
        fn()
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")
