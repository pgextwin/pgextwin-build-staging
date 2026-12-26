#!/usr/bin/env python3
"""Offline tests for frozen-095ebfc6 296-slot release-notes & changelog direct-input pack."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "formal296-release-notes-changelog.jsonl")
SUMMARY_PATH = os.path.join(HERE, "formal296-release-notes-changelog-summary.json")
MD_PATH = os.path.join(HERE, "release-notes-296-draft.md")


def load_all():
    with open(JSONL_PATH, "rb") as f:
        raw = f.read()
    rows = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        summary = json.load(f)
    with open(MD_PATH, "r", encoding="utf-8") as f:
        md = f.read()
    return raw, rows, summary, md


def test_1_296_slots_63_extensions_and_digest():
    raw, rows, summary, md = load_all()
    assert len(rows) == 296
    assert len({r["slot"] for r in rows}) == 296
    exts = {r["extension"] for r in rows}
    assert len(exts) == 63 == summary["packMetrics"]["distinctExtensions"]
    assert [r["ordinalIn296Plan"] for r in rows] == list(range(1, 297))
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == summary["packMetrics"]["jsonlSha256"]
    for ext in exts:
        assert f"| `{ext}` |" in md
    assert summary["numeratorImpact"]["before"] == "0/296"
    assert summary["numeratorImpact"]["after"] == "296/296"
    assert summary["numeratorImpact"]["delta"] == 296
    print("PASS: 296_slots_63_extensions_and_digest")


def test_2_release_notes_fields_and_pins():
    _, rows, summary, md = load_all()
    notice_c = sum(1 for r in rows if r["releaseNotesEntry"]["noticeAndSpdxDisclosed"])
    policy_c = sum(1 for r in rows if r["releaseNotesEntry"]["holdOwn01PolicyAGated"])
    assert notice_c == 83 == summary["packMetrics"]["noticeSpdxSlots"]
    assert policy_c == 4 == summary["packMetrics"]["policyAGatedSlots"]
    assert "HOLD-OWN-01 Policy A" in md
    for r in rows:
        rne = r["releaseNotesEntry"]
        assert rne["upstreamRepositoryUrl"].startswith("https://")
        assert len(rne["upstreamCommitFull"]) == 40
        assert rne["expectedZipFilename"].endswith(".zip")
        assert r["slot"] in rne["markdownBullet"]
        assert r["provenancePins"]["frozenHead"] == "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
    print("PASS: release_notes_fields_and_pins")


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
        "releaseNotesPublished", "formalCatalogInclusion", "formalPublished",
        "formalSigned", "merging", "workflowDispatched", "upstreamContactSent",
        "repoMutated", "restartedStoppedPr930NoticeBatch", "frozenHeadModified"
    ]:
        assert gov[k] is False
    for r in rows:
        prt = r["publicationReceiptTemplate"]
        assert prt["releaseNotesPublished"] is False
        assert prt["releaseTag"] is None
        assert prt["publishedAtJst"] is None
    print("PASS: governance_zero_published_and_non_fabrication")


if __name__ == "__main__":
    tests = [
        test_1_296_slots_63_extensions_and_digest,
        test_2_release_notes_fields_and_pins,
        test_3_governance_zero_published_and_non_fabrication,
    ]
    for fn in tests:
        fn()
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")
