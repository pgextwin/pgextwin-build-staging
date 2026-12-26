#!/usr/bin/env python3
"""Offline tests for frozen-095ebfc6 296-slot air-gapped offline mirror sync pack."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "formal296-airgapped-offline-mirror-sync.jsonl")
SUMMARY_PATH = os.path.join(HERE, "formal296-airgapped-offline-mirror-sync-summary.json")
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


def test_2_mirror_paths_commands_and_pins():
    _, rows, summary, _ = load_all()
    spdx_c = sum(1 for r in rows if r["mirrorLayout"]["relativeSpdxPath"] is not None)
    policy_c = sum(1 for r in rows if r["mirrorLayout"]["excludeUntilHoldOwn01PolicyACleared"])
    assert spdx_c == 83 == summary["packMetrics"]["spdxBundledSlots"]
    assert policy_c == 4 == summary["packMetrics"]["policyAExcludedUntilClearedSlots"]
    for r in rows:
        ml = r["mirrorLayout"]
        assert ml["relativeZipPath"].startswith(f"mirror/pg{r['pgMajor']}/{r['extension']}/")
        assert ml["downloadCommandTemplate"].startswith("curl -fsSL -o ")
        assert "Get-FileHash -Algorithm SHA256" in ml["localHashVerifyCommandTemplate"]
        assert ml["airgappedInstallCommandTemplate"].startswith(f"pgextwin.exe install {r['extension']} --pg {r['pgMajor']}")
        assert r["provenancePins"]["frozenHead"] == "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
    print("PASS: mirror_paths_commands_and_pins")


def test_3_governance_zero_execution_and_non_fabrication():
    _, rows, summary, _ = load_all()
    ni = summary["numeratorImpact"]
    for k in [
        "mirroredCount", "formalPublishedCount", "formalIntegrationCount",
        "formalSignedCount", "dispatchExecutedCount", "upstreamSentCount"
    ]:
        assert ni[k] == 0
    gov = summary["governance"]
    assert gov["draftPrOnly"] is True
    for k in [
        "mirrorExecuted", "formalCatalogInclusion", "formalPublished",
        "formalSigned", "merging", "workflowDispatched", "upstreamContactSent",
        "repoMutated", "restartedStoppedPr930NoticeBatch", "frozenHeadModified"
    ]:
        assert gov[k] is False
    for r in rows:
        srt = r["syncReceiptTemplate"]
        assert srt["mirrored"] is False
        assert srt["localSha256"] is None
        assert srt["syncedAtJst"] is None
    print("PASS: governance_zero_execution_and_non_fabrication")


if __name__ == "__main__":
    tests = [
        test_1_296_slots_and_digest,
        test_2_mirror_paths_commands_and_pins,
        test_3_governance_zero_execution_and_non_fabrication,
    ]
    for fn in tests:
        fn()
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")
