#!/usr/bin/env python3
"""Offline tests for frozen-095ebfc6 296-slot release-upload & feed-cutover direct-input pack."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "formal296-release-upload-feed-cutover.jsonl")
SUMMARY_PATH = os.path.join(HERE, "formal296-release-upload-feed-cutover-summary.json")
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


def test_1_296_slots_waves_and_digest():
    raw, rows, summary, readme = load_all()
    assert len(rows) == 296
    assert len({r["slot"] for r in rows}) == 296
    assert [r["uploadSequenceIndex"] for r in rows] == list(range(1, 297))
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == summary["packMetrics"]["jsonlSha256"]
    assert digest in readme
    w1 = [r for r in rows if r["uploadWaveNumber"] == 1]
    w2 = [r for r in rows if r["uploadWaveNumber"] == 2]
    w3 = [r for r in rows if r["uploadWaveNumber"] == 3]
    assert len(w1) == 12 and len(w2) == 280 and len(w3) == 4
    assert all(r["uploadSequenceIndex"] <= 12 for r in w1)
    assert all(r["uploadSequenceIndex"] >= 293 for r in w3)
    assert summary["numeratorImpact"]["before"] == "0/296"
    assert summary["numeratorImpact"]["after"] == "296/296"
    assert summary["numeratorImpact"]["delta"] == 296
    print("PASS: 296_slots_waves_and_digest")


def test_2_upload_commands_placeholders_and_guards():
    _, rows, summary, _ = load_all()
    notice_c = sum(1 for r in rows if r["releaseUploadContract"]["requiresNoticeFileInPackage"])
    spdx_c = sum(1 for r in rows if r["releaseUploadContract"]["expectedSpdxFilename"] is not None)
    policy_c = sum(1 for r in rows if r["releaseUploadContract"]["requiresHoldOwn01PolicyA"])
    assert notice_c == 83 == spdx_c == summary["packMetrics"]["noticeSpdxSlotCount"]
    assert policy_c == 4 == summary["packMetrics"]["policyAGatedSlotCount"]
    for r in rows:
        ruc = r["releaseUploadContract"]
        assert ruc["cleanReleaseRepoPlaceholder"] == "{{CLEAN_RELEASE_REPO_ID}}"
        assert ruc["cleanCatalogRepoPlaceholder"] == "{{CLEAN_CATALOG_REPO_ID}}"
        assert ruc["ghReleaseUploadCommandTemplate"].startswith("gh release upload ")
        assert ruc["httpHeadReadbackCommandTemplate"].startswith("curl -fsIL ")
        assert r["atomicFeedCutoverGuards"]["cutoverAllowedOnlyAfterZeroUploadFailures"] is True
        assert r["frozen095ebfc6Pins"]["frozenHead"] == "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
    print("PASS: upload_commands_placeholders_and_guards")


def test_3_governance_zero_formal_and_non_fabrication():
    _, rows, summary, _ = load_all()
    ni = summary["numeratorImpact"]
    for k in [
        "formalIntegrationCount", "formalPublishedCount", "formalSignedCount",
        "cleanRepoRealIdBoundCount", "dispatchExecutedCount", "upstreamSentCount"
    ]:
        assert ni[k] == 0
    gov = summary["governance"]
    assert gov["draftPrOnly"] is True
    for k in [
        "formalCatalogInclusion", "formalPublished", "formalSigned", "merging",
        "workflowDispatched", "upstreamContactSent", "externalSubmissionPerformed",
        "repoMutated", "restartedStoppedPr930NoticeBatch", "frozenHeadModified"
    ]:
        assert gov[k] is False
    for r in rows:
        ert = r["executionReceiptTemplate"]
        assert ert["uploaded"] is False
        assert ert["httpHeadStatus"] is None
        assert ert["uploadedZipSha256"] is None
        assert ert["feedCutoverCommitted"] is False
        assert ert["formalPublished"] is False
        assert ert["formalIntegrated"] is False
    print("PASS: governance_zero_formal_and_non_fabrication")


if __name__ == "__main__":
    tests = [
        test_1_296_slots_waves_and_digest,
        test_2_upload_commands_placeholders_and_guards,
        test_3_governance_zero_formal_and_non_fabrication,
    ]
    for fn in tests:
        fn()
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")
