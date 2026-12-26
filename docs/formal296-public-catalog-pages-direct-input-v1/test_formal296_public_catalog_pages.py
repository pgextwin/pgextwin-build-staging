#!/usr/bin/env python3
"""Offline tests for frozen-095ebfc6 296-slot public catalog web-page direct-input pack."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "formal296-public-catalog-pages.jsonl")
SUMMARY_PATH = os.path.join(HERE, "formal296-public-catalog-pages-summary.json")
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


def test_1_296_slots_63_pages_and_digest():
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
    print("PASS: 296_slots_63_pages_and_digest")


def test_2_public_page_fields_and_visibility_gates():
    _, rows, summary, _ = load_all()
    held = [r for r in rows if r["publicPageExport"]["visibilityStatePreClearance"] == "HELD_PENDING_HOLD_OWN_01_POLICY_A"]
    pub = [r for r in rows if r["publicPageExport"]["visibilityStatePreClearance"] == "PUBLISHABLE_AFTER_FORMAL_CUTOVER"]
    notice = [r for r in rows if r["publicPageExport"]["noticeBundled"]]
    assert len(held) == 4 == summary["packMetrics"]["heldPendingPolicyASlots"]
    assert len(pub) == 292 == summary["packMetrics"]["publishableAfterCutoverSlots"]
    assert len(notice) == 83 == summary["packMetrics"]["noticeBundledSlots"]
    for r in rows:
        ppe = r["publicPageExport"]
        assert ppe["pageRelativePath"] == f"extensions/{r['extension']}/index.html"
        assert ppe["cliInstallCommand"] == f"pgextwin install {r['extension']} --pg {r['pgMajor']}"
        assert ppe["upstreamRepoUrl"].startswith("https://")
        assert ppe["anonymousHttp200CheckTemplate"].startswith("curl -fsIL ")
        assert r["provenancePins"]["frozenHead"] == "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
    print("PASS: public_page_fields_and_visibility_gates")


def test_3_governance_zero_published_and_non_fabrication():
    _, rows, summary, _ = load_all()
    ni = summary["numeratorImpact"]
    for k in [
        "formalPublishedCount", "formalIntegrationCount",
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
        prt = r["publicationReceiptTemplate"]
        assert prt["publishedToPages"] is False
        assert prt["httpStatus"] is None
        assert prt["publishedAtJst"] is None
        assert prt["formalPublished"] is False
    print("PASS: governance_zero_published_and_non_fabrication")


if __name__ == "__main__":
    tests = [
        test_1_296_slots_63_pages_and_digest,
        test_2_public_page_fields_and_visibility_gates,
        test_3_governance_zero_published_and_non_fabrication,
    ]
    for fn in tests:
        fn()
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")
