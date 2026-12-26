#!/usr/bin/env python3
"""Offline verification tests for pg_bulkload upstream-contact preparation pack."""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(HERE, "pg-bulkload-direct-input.json")
CSV_PATH = os.path.join(HERE, "pg-bulkload-direct-input.csv")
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
    assert data["extension"] == "pg_bulkload"
    assert data["upstreamProject"] == "ossc-db/pg_bulkload"
    ni = data["numeratorImpact"]
    assert ni["overallBefore"] == "78/79"
    assert ni["overallAfter"] == "79/79"
    assert ni["overallDelta"] == 1
    assert ni["frozen63Before"] == "55/63"
    assert ni["frozen63After"] == "56/63"
    assert ni["frozen63Delta"] == 1
    assert len(ni["remainingUncoveredFrozenExtensionsAfter"]) == 7
    assert "pg_bulkload" not in ni["remainingUncoveredFrozenExtensionsAfter"]

    si = data["sourceIdentity"]
    assert si["frozenHead"] == "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
    assert si["effectiveRecipesJsonSha256"] == "a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63"
    assert si["upstreamRef"] == "VERSION3_1_23"
    assert si["upstreamCommit"] == "7e12cbee7afabf3a0fbdf12d62d6989e294d160e"
    assert si["primaryLicenseSpdx"] == "BSD-3-Clause"

    slots = data["frozenSlots"]
    assert len(slots) == 1
    assert slots[0]["slotKey"] == "pg_bulkload|18"
    assert slots[0]["pgMajor"] == 18

    assert len(rows) == 1
    row = rows[0]
    assert row["extension"] == "pg_bulkload"
    assert row["overallBefore"] == "78/79"
    assert row["overallAfter"] == "79/79"
    assert row["frozen63Before"] == "55/63"
    assert row["frozen63After"] == "56/63"
    assert "78/79 -> 79/79" in readme
    print("PASS: numerator_and_slot_anchors")


def test_2_recipient_channel_draft_and_evidence():
    data, _, _ = load_data()
    rc = data["recipientAndChannel"]
    assert rc["maintainerOrg"] == "ossc-db"
    assert rc["primaryChannelType"] == "GITHUB_ISSUES"
    assert rc["primaryDestinationUrl"] == "https://github.com/ossc-db/pg_bulkload/issues"
    assert rc["hasIssues"] is True
    assert rc["repoArchived"] is False
    assert rc["existingPgextwinThreadsCount"] == 0

    dm = data["draftMessage"]
    assert len(dm["subjectEn"].strip()) >= 20
    assert "pg_bulkload" in dm["subjectEn"]
    assert "VERSION3_1_23" in dm["bodyEn"]
    assert "7e12cbee7afabf3a0fbdf12d62d6989e294d160e" in dm["bodyEn"]
    assert "BSD-3-Clause" in dm["bodyEn"]
    assert "COPYRIGHT.nbtsort" in dm["bodyEn"]

    urls = data["primarySourceUrls"]
    assert len(urls) >= 7
    assert all(u.startswith("https://") for u in urls)
    assert len(data["preSendGates"]) >= 6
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
    assert gov["overlapsDotCritical28"] is False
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
