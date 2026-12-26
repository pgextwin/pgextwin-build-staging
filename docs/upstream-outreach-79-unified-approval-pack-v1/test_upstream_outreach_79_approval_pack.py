import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "upstream-outreach-79-approval-pack.jsonl")
SUMMARY_PATH = os.path.join(HERE, "upstream-outreach-79-approval-pack-summary.json")
README_PATH = os.path.join(HERE, "README.md")


def load_all():
    with open(JSONL_PATH, "rb") as f:
        raw = f.read()
    rows = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        summary = json.load(f)
    return raw, rows, summary


def test_79_canonical_rows_and_digest():
    raw, rows, summary = load_all()
    assert len(rows) == 79, f"Expected 79 rows, got {len(rows)}"
    assert [r["approvalIndex"] for r in rows] == list(range(1, 80))
    assert len({r["rowId"] for r in rows}) == 79
    assert sum(1 for r in rows if r["category"] == "CONTRIBUTION_OR_REPORT") == 25
    assert sum(1 for r in rows if r["category"] == "PERMISSION_REQUEST") == 54
    assert hashlib.sha256(raw).hexdigest() == summary["packMetrics"]["packJsonlSha256"]
    assert summary["numeratorImpact"]["beforeUnifiedPack"] == "0/79"
    assert summary["numeratorImpact"]["afterUnifiedPack"] == "79/79"
    assert summary["numeratorImpact"]["deltaUnifiedPack"] == 79
    print("PASS: 79_canonical_rows_and_digest")


def test_all_79_drafts_channels_and_sources_present():
    _, rows, _ = load_all()
    for r in rows:
        assert r["approvalReadiness"] == "APPROVAL_READY", f"{r['rowId']} not APPROVAL_READY"
        assert r["upstreamProject"], f"{r['rowId']} missing upstreamProject"
        if r["channelType"] == "NONE_ARCHIVED_READ_ONLY":
            assert r["destinationUrl"] == ""
        else:
            assert r["destinationUrl"].startswith("https://"), f"{r['rowId']} invalid destinationUrl: {r['destinationUrl']}"
            assert r["subjectEn"].strip(), f"{r['rowId']} empty subjectEn"
            assert len(r["bodyEn"].strip()) >= 80, f"{r['rowId']} bodyEn too short ({len(r['bodyEn'].strip())})"
        assert len(r["primarySourceUrls"]) >= 1, f"{r['rowId']} missing primarySourceUrls"
        assert len(r["sourcePrs"]) >= 1, f"{r['rowId']} missing sourcePrs"
        assert len(r["sourceHeadOids"]) == len(r["sourcePrs"])
        assert len(r["preSendChecklist"]) >= 3
    print("PASS: all_79_drafts_channels_and_sources_present")


def test_governance_zero_sent_and_privacy_hygiene():
    raw, rows, summary = load_all()
    gov = summary["governance"]
    assert gov["draftPrOnly"] is True
    assert gov["publicPrimarySourcesOnly"] is True
    for k in (
        "actualUpstreamSendPerformed",
        "formalCatalogInclusion",
        "publication",
        "signing",
        "merging",
        "privateMasterTranscribed",
        "personalEmailAddressesIncluded",
        "restartedStoppedPr930NoticeBatch",
    ):
        assert gov[k] is False, f"Governance flag {k} must be False"
    assert gov["ownerApprovedCount"] == 0
    assert gov["sentCount"] == 0

    for r in rows:
        assert r["ownerDecision"] == "PENDING"
        assert r["approved"] is False
        assert r["sent"] is False

    # Ensure no personal email addresses leaked into JSONL
    text = raw.decode("utf-8")
    emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    assert not emails, f"Unexpected email addresses found: {emails[:5]}"

    with open(README_PATH, "r", encoding="utf-8") as f:
        readme = f.read()
    assert "0/79 -> 79/79" in readme
    print("PASS: governance_zero_sent_and_privacy_hygiene")


if __name__ == "__main__":
    test_79_canonical_rows_and_digest()
    test_all_79_drafts_channels_and_sources_present()
    test_governance_zero_sent_and_privacy_hygiene()
    print("ALL 3/3 TESTS PASSED.")
