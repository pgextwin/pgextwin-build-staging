#!/usr/bin/env python3
"""Offline tests for frozen-095ebfc6 formal-296 dispatch-execution direct-input pack."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "formal296-dispatch-execution-direct-inputs.jsonl")
SUMMARY_PATH = os.path.join(HERE, "formal296-dispatch-execution-direct-input-summary.json")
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


def test_1_296_slots_digest_and_pins():
    raw, rows, summary, readme = load_all()
    assert len(rows) == 296
    assert len({r["slot"] for r in rows}) == 296
    assert [r["ordinalIn296Plan"] for r in rows] == list(range(1, 297))
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == summary["packMetrics"]["jsonlSha256"]
    assert digest in readme
    assert summary["numeratorImpact"]["before"] == "0/296"
    assert summary["numeratorImpact"]["after"] == "296/296"
    assert summary["numeratorImpact"]["delta"] == 296
    print("PASS: 296_slots_digest_and_pins")


def test_2_workflow_dispatch_inputs_and_readback():
    _, rows, summary, _ = load_all()
    notice_c = sum(1 for r in rows if r["expectedArtifactsAndReadback"]["requiresNoticeFileInPackage"])
    policy_c = sum(1 for r in rows if r["expectedArtifactsAndReadback"]["requiresHoldOwn01PolicyA"])
    assert notice_c == 83 == summary["packMetrics"]["noticeSpdxSlotCount"]
    assert policy_c == 4 == summary["packMetrics"]["policyAGatedSlotCount"]
    for r in rows:
        wd = r["workflowDispatch"]
        assert wd["repository"] == "pgextwin/private-prep"
        assert wd["workflowFile"] == "single-slot-final.yml"
        assert wd["ref"] == "candidate/final-296-v1"
        inp = wd["inputs"]
        assert inp["expected_commit"] == "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
        assert inp["allow_pinned_get"] is True
        assert inp["slot"] == r["slot"]
        assert inp["mode"] in ("build_compare", "runtime_witness")
        assert wd["ghWorkflowRunCommand"].startswith("gh workflow run single-slot-final.yml ")
        ear = r["expectedArtifactsAndReadback"]
        assert ear["expectedArtifactMembers"] == ["readback.json", "unsigned-inner.zip"]
        assert len(ear["readbackChecks"]) >= 6
    print("PASS: workflow_dispatch_inputs_and_readback")


def test_3_governance_zero_dispatch_and_non_fabrication():
    _, rows, summary, _ = load_all()
    ni = summary["numeratorImpact"]
    for k in [
        "dispatchExecutedCount", "formalIntegrationCount",
        "formalPublishedCount", "formalSignedCount", "upstreamSentCount"
    ]:
        assert ni[k] == 0
    gov = summary["governance"]
    assert gov["draftPrOnly"] is True
    for k in [
        "workflowDispatched", "formalCatalogInclusion", "formalPublished",
        "formalSigned", "merging", "upstreamContactSent",
        "externalSubmissionPerformed", "repoMutated",
        "restartedStoppedPr930NoticeBatch", "frozenHeadModified"
    ]:
        assert gov[k] is False
    for r in rows:
        ert = r["executionReceiptTemplate"]
        assert ert["dispatched"] is False
        assert ert["workflowRunId"] is None
        assert ert["workflowConclusion"] is None
        assert ert["readbackJsonSha256"] is None
        assert ert["unsignedInnerZipSha256"] is None
    print("PASS: governance_zero_dispatch_and_non_fabrication")


if __name__ == "__main__":
    tests = [
        test_1_296_slots_digest_and_pins,
        test_2_workflow_dispatch_inputs_and_readback,
        test_3_governance_zero_dispatch_and_non_fabrication,
    ]
    for fn in tests:
        fn()
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")
