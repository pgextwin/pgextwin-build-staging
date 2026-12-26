#!/usr/bin/env python3
"""Offline tests for frozen-095ebfc6 formal-296 formal-inclusion catalog-v4 patch direct-input pack."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "formal296-formal-inclusion-catalog-patches.jsonl")
SUMMARY_PATH = os.path.join(HERE, "formal296-formal-inclusion-catalog-patch-summary.json")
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


def test_1_296_slots_63_extensions_and_digest():
    raw, rows, summary, readme = load_all()
    assert len(rows) == 296
    assert len({r["slot"] for r in rows}) == 296
    assert len({r["extension"] for r in rows}) == 63 == summary["packMetrics"]["distinctExtensions"]
    assert [r["ordinalIn296Plan"] for r in rows] == list(range(1, 297))
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == summary["packMetrics"]["jsonlSha256"]
    assert digest in readme
    assert summary["numeratorImpact"]["before"] == "0/296"
    assert summary["numeratorImpact"]["after"] == "296/296"
    assert summary["numeratorImpact"]["delta"] == 296
    print("PASS: 296_slots_63_extensions_and_digest")


def test_2_catalog_patch_schema_and_guards():
    _, rows, summary, _ = load_all()
    notice_c = sum(1 for r in rows if r["preApplyGuards"]["requiresNoticeIndividualDetermination"])
    policy_c = sum(1 for r in rows if r["preApplyGuards"]["requiresHoldOwn01PolicyA"])
    assert notice_c == 83 == summary["packMetrics"]["noticeSpdxSlotCount"]
    assert policy_c == 4 == summary["packMetrics"]["policyAGatedSlotCount"]
    for r in rows:
        tcp = r["targetCatalogPatch"]
        assert tcp["targetRepositoryPlaceholder"] == "{{CLEAN_CATALOG_REPO_ID}}"
        assert tcp["targetExtensionFilePath"] == f"catalog/v4/extensions/{r['extension']}.json"
        assert tcp["targetIndexFilePath"] == "catalog/v4/index.json"
        assert tcp["patchOperation"] == "UPSERT_SLOT_ENTRY"
        assert tcp["jsonPointer"] == f"/slots/{r['slot']}"
        val = tcp["value"]
        assert val["schemaVersion"] == 4
        assert val["id"] == r["extension"]
        assert val["slot"] == r["slot"]
        assert val["provenancePins"]["frozenHead"] == "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
        assert r["preApplyGuards"]["rejectIfAnyPlaceholderUnresolved"] is True
    print("PASS: catalog_patch_schema_and_guards")


def test_3_governance_zero_formal_and_non_fabrication():
    _, rows, summary, _ = load_all()
    ni = summary["numeratorImpact"]
    for k in [
        "formalIntegrationCount", "formalPublishedCount",
        "formalSignedCount", "dispatchExecutedCount", "upstreamSentCount"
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
        art = r["applicationReceiptTemplate"]
        assert art["appliedToCatalog"] is False
        assert art["catalogCommitSha"] is None
        assert art["appliedAtJst"] is None
        assert art["formalIntegrated"] is False
        assert art["formalPublished"] is False
    print("PASS: governance_zero_formal_and_non_fabrication")


if __name__ == "__main__":
    tests = [
        test_1_296_slots_63_extensions_and_digest,
        test_2_catalog_patch_schema_and_guards,
        test_3_governance_zero_formal_and_non_fabrication,
    ]
    for fn in tests:
        fn()
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")
