import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "upstream79-presend-verification-gates.jsonl")
SUMMARY_PATH = os.path.join(HERE, "upstream79-presend-verification-gate-summary.json")
README_PATH = os.path.join(HERE, "README.md")


def load_all():
    with open(JSONL_PATH, "rb") as f:
        raw = f.read()
    rows = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        summary = json.load(f)
    return raw, rows, summary


def test_79_canonical_rows_status_split_and_digest():
    raw, rows, summary = load_all()
    assert len(rows) == 79
    assert [r["sequenceIndex"] for r in rows] == list(range(1, 80))
    assert len({r["rowId"] for r in rows}) == 79
    assert hashlib.sha256(raw).hexdigest() == summary["packMetrics"]["presendJsonlSha256"]

    counts = {}
    for r in rows:
        counts[r["pr1097Status"]] = counts.get(r["pr1097Status"], 0) + 1
    assert counts == {"defer": 1, "hold": 48, "ready": 24, "watch": 6}, f"Unexpected status split: {counts}"
    assert summary["numeratorImpact"]["before"] == "0/79"
    assert summary["numeratorImpact"]["after"] == "79/79"
    assert summary["numeratorImpact"]["delta"] == 79
    print("PASS: 79_canonical_rows_status_split_and_digest")


def test_presend_commands_blockers_and_pacing():
    _, rows, summary = load_all()
    for r in rows:
        assert len(r["readOnlyPreSendVerificationCommands"]) >= 3
        assert len(r["preSendBlockers"]) >= 2
        if r["pr1097Status"] == "defer":
            assert any("STATUS_DEFER" in b for b in r["preSendBlockers"])
        elif r["pr1097Status"] == "watch":
            assert any("STATUS_WATCH" in b for b in r["preSendBlockers"])
        elif r["pr1097Status"] == "hold":
            assert any("STATUS_HOLD" in b for b in r["preSendBlockers"])
        p = r["pacingContract"]
        assert p["maxSendsPer24h"] > 0
        assert p["minMinutesBetweenSends"] > 0
        assert p["minHoursBetweenBatches"] > 0
        rec = r["privateReceiptLedgerTemplate"]
        assert rec["rowId"] == r["rowId"]
        assert rec["ownerApproved"] is False
        assert rec["sent"] is False
    print("PASS: presend_commands_blockers_and_pacing")


def test_governance_zero_sent_and_privacy():
    raw, rows, summary = load_all()
    gov = summary["governance"]
    assert gov["draftPrOnly"] is True
    for k in (
        "actualUpstreamSendPerformed",
        "externalSeoSubmissionPerformed",
        "formalCatalogInclusion",
        "publication",
        "signing",
        "merging",
        "workflowDispatched",
        "restartedStoppedPr930NoticeBatch",
        "privateMasterTranscribed",
        "personalEmailAddressesIncluded",
    ):
        assert gov[k] is False, f"Governance flag {k} must be False"
    assert summary["numeratorImpact"]["ownerApprovedCount"] == 0
    assert summary["numeratorImpact"]["actualSentCount"] == 0

    for r in rows:
        assert r["approved"] is False
        assert r["sent"] is False

    text = raw.decode("utf-8")
    assert not re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text), "Email leak detected"
    with open(README_PATH, "r", encoding="utf-8") as f:
        readme = f.read()
    assert "0/79 -> 79/79" in readme
    assert "#1097" in readme and "#1092" in readme
    print("PASS: governance_zero_sent_and_privacy")


if __name__ == "__main__":
    test_79_canonical_rows_status_split_and_digest()
    test_presend_commands_blockers_and_pacing()
    test_governance_zero_sent_and_privacy()
    print("ALL 3/3 TESTS PASSED.")
