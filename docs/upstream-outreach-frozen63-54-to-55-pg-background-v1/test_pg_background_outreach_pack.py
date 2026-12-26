#!/usr/bin/env python3
"""Offline verification tests for pg_background upstream-contact preparation pack."""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(HERE, "pg-background-direct-input.json")
CSV_PATH = os.path.join(HERE, "pg-background-direct-input.csv")
README_PATH = os.path.join(HERE, "README.md")


def load_data():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(CSV_PATH, "r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    with open(README_PATH, "r", encoding="utf-8") as f:
        readme = f.read()
    return data, rows, readme


def test_1_numerator_and_slot_anchors():
    data, rows, readme = load_data()
    assert data["extension"] == "pg_background"
    assert data["upstreamProject"] == "vibhorkum/pg_background"
    ni = data["numeratorImpact"]
    assert ni["before"] == "54/63"
    assert ni["after"] == "55/63"
    assert ni["delta"] == 1
    assert len(ni["remainingUncoveredFrozenExtensionsAfter"]) == 8
    assert "pg_background" not in ni["remainingUncoveredFrozenExtensionsAfter"]

    si = data["sourceIdentity"]
    assert si["frozenHead"] == "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
    assert si["effectiveRecipesJsonSha256"] == "a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63"
    assert si["upstreamRef"] == "v2.0.5"
    assert si["upstreamCommit"] == "989b0b453a7c8d98ed07f6bc7baf95bc96bbee93"

    slots = data["frozenSlots"]
    assert len(slots) == 5
    assert [s["pgMajor"] for s in slots] == [15, 16, 17, 18, 19]
    assert len({s["effectiveRecipeSha256"] for s in slots}) == 5

    assert len(rows) == 1
    row = rows[0]
    assert row["extension"] == "pg_background"
    assert row["numeratorBefore"] == "54/63"
    assert row["numeratorAfter"] == "55/63"
    assert row["upstreamCommit"] == si["upstreamCommit"]
    assert "54/63 -> 55/63" in readme
    print("PASS: numerator_and_slot_anchors")


def test_2_recipient_channel_draft_and_evidence():
    data, _, _ = load_data()
    rc = data["recipientAndChannel"]
    assert rc["maintainerLogin"] == "vibhorkum"
    assert rc["primaryChannelType"] == "GITHUB_ISSUES"
    assert rc["primaryDestinationUrl"] == "https://github.com/vibhorkum/pg_background/issues"
    assert rc["hasIssues"] is True
    assert rc["repoArchived"] is False
    assert rc["existingPgextwinThreadsCount"] == 0

    dm = data["draftMessage"]
    assert len(dm["subjectEn"].strip()) >= 20
    assert "pg_background" in dm["subjectEn"]
    assert "v2.0.5" in dm["bodyEn"]
    assert "989b0b453a7c8d98ed07f6bc7baf95bc96bbee93" in dm["bodyEn"]
    assert "PostgreSQL License" in dm["bodyEn"]

    urls = data["primarySourceUrls"]
    assert len(urls) >= 6
    assert all(u.startswith("https://") for u in urls)
    assert len(data["preSendGates"]) >= 5
    print("PASS: recipient_channel_draft_and_evidence")


def test_3_governance_zero_send_and_non_fabrication():
    data, rows, _ = load_data()
    assert data["approvalState"] == "PENDING"
    assert data["ownerApproved"] is False
    assert data["sent"] is False
    assert rows[0]["sent"] == "false"

    gov = data["governance"]
    assert gov["draftPrOnly"] is True
    assert gov["actualSentCount"] == 0
    assert gov["ownerApprovedCount"] == 0
    assert gov["formalIntegrationCount"] == 0
    assert gov["formalPublishedCount"] == 0
    assert gov["formalSignedCount"] == 0
    assert gov["dispatchExecutedCount"] == 0
    assert gov["privateMasterRowMapped"] is False
    assert gov["overlapsDotHoldOwn01"] is False
    assert gov["restartedStoppedPr930NoticeBatch"] is False
    print("PASS: governance_zero_send_and_non_fabrication")


if __name__ == "__main__":
    tests = [
        test_1_numerator_and_slot_anchors,
        test_2_recipient_channel_draft_and_evidence,
        test_3_governance_zero_send_and_non_fabrication,
    ]
    for fn in tests:
        fn()
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")
