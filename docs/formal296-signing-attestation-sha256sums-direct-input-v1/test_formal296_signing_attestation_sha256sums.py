#!/usr/bin/env python3
"""Offline tests for frozen-095ebfc6 296-slot signing, attestation & SHA256SUMS direct-input pack."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "formal296-signing-attestation-sha256sums.jsonl")
SUMMARY_PATH = os.path.join(HERE, "formal296-signing-attestation-sha256sums-summary.json")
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
    for r in rows:
        assert r["frozen095ebfc6Pins"]["frozenHead"] == "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
        assert len(r["frozen095ebfc6Pins"]["effectiveRecipeSha256"]) == 64
    assert summary["numeratorImpact"]["before"] == "0/296"
    assert summary["numeratorImpact"]["after"] == "296/296"
    assert summary["numeratorImpact"]["delta"] == 296
    print("PASS: 296_slots_digest_and_pins")


def test_2_signing_attestation_commands_and_cohorts():
    _, rows, summary, _ = load_all()
    notice_c = sum(1 for r in rows if r["releaseAssetContract"]["requiresNoticeFileInPackage"])
    policy_a_c = sum(1 for r in rows if r["releaseAssetContract"]["requiresHoldOwn01PolicyA"])
    assert notice_c == 83 == summary["packMetrics"]["noticeRequiredSlotCount"]
    assert policy_a_c == 4 == summary["packMetrics"]["policyAGatedSlotCount"]
    for r in rows:
        rac = r["releaseAssetContract"]
        sad = r["signingAndAttestationDirectInput"]
        assert rac["expectedZipFilename"].endswith(".zip")
        assert rac["expectedPackageAssetStem"] in rac["expectedZipFilename"]
        assert sad["githubArtifactAttestationRequired"] is True
        assert "gh attestation verify" in sad["ghAttestationVerifyCommandTemplate"]
        assert "sha256sum --check SHA256SUMS" in sad["sha256SumsVerifyCommandTemplate"]
    print("PASS: signing_attestation_commands_and_cohorts")


def test_3_governance_zero_signed_and_non_fabrication():
    _, rows, summary, _ = load_all()
    ni = summary["numeratorImpact"]
    for k in ["formalSignedCount", "formalAttestedCount", "formalPublishedCount", "formalIntegrationCount", "dispatchExecutedCount", "upstreamSentCount"]:
        assert ni[k] == 0
    gov = summary["governance"]
    assert gov["draftPrOnly"] is True
    assert gov["formalSigned"] is False
    assert gov["formalPublished"] is False
    assert gov["formalCatalogInclusion"] is False
    assert gov["merging"] is False
    assert gov["workflowDispatched"] is False
    assert gov["upstreamContactSent"] is False
    assert gov["restartedStoppedPr930NoticeBatch"] is False
    assert gov["frozenHeadModified"] is False
    for r in rows:
        ert = r["executionReceiptTemplate"]
        assert ert["actualZipSha256"] is None
        assert ert["actualZipBytes"] is None
        assert ert["sha256SumsMatched"] is False
        assert ert["ghAttestationVerified"] is False
        assert ert["authenticodeVerified"] is False
        assert ert["formalSigned"] is False
        assert ert["formalPublished"] is False
    print("PASS: governance_zero_signed_and_non_fabrication")


if __name__ == "__main__":
    tests = [
        test_1_296_slots_digest_and_pins,
        test_2_signing_attestation_commands_and_cohorts,
        test_3_governance_zero_signed_and_non_fabrication,
    ]
    for fn in tests:
        fn()
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")
