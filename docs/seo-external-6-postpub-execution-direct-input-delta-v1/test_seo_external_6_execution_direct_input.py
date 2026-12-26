import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(HERE, "seo-external-6-execution-direct-input.json")
DRAFTS_PATH = os.path.join(HERE, "seo-external-6-submission-drafts-and-verification.md")
README_PATH = os.path.join(HERE, "README.md")

EXPECTED_CHANNELS = [
    "google_search_console",
    "bing_webmaster_tools",
    "winget_pkgs",
    "scoop_main_or_self_bucket",
    "awesome_postgres",
    "analytics_ga4",
]
EXPECTED_BINDINGS = {
    "BUILD_ID",
    "BUILD_URL",
    "CATALOG_ID",
    "CATALOG_URL",
    "SITE",
    "VERSION",
    "EXE",
    "SHA256",
    "LICENSE",
    "GA_ID",
}


def load_data():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def test_6_channels_bindings_and_structure():
    data = load_data()
    channels = data["channels"]
    assert len(channels) == 6, f"Expected 6 channels, got {len(channels)}"
    assert [c["channelId"] for c in channels] == EXPECTED_CHANNELS
    assert [c["executionOrder"] for c in channels] == [1, 2, 3, 4, 5, 6]
    assert set(data["requiredBindings"]) == EXPECTED_BINDINGS
    assert data["numeratorImpact"]["before"] == "0/6"
    assert data["numeratorImpact"]["after"] == "6/6"
    assert data["numeratorImpact"]["delta"] == 6

    for c in channels:
        assert c["targetUrlOrRepo"].startswith("https://")
        assert set(c["requiredBindings"]).issubset(EXPECTED_BINDINGS)
        assert len(c["preExecutionGates"]) >= 2
        assert len(c["verificationSteps"]) >= 3
        assert c["holdOrRollbackCondition"].strip()
        rec = c["receiptLedgerTemplate"]
        assert rec["channelId"] == c["channelId"]
        assert rec["ownerApproved"] is False
        assert rec["submitted"] is False
    print("PASS: 6_channels_bindings_and_structure")


def test_pr830_pr1093_delta_and_drafts_completeness():
    data = load_data()
    assert data["overlapAndDeltaNotice"]["pr830Head"] == "f86645877034076416fcd1bea92ea4284100600a"
    assert data["overlapAndDeltaNotice"]["pr1093Head"] == "f01e0a9bb603aee3a433fff3849df1dbf6087558"

    with open(DRAFTS_PATH, "r", encoding="utf-8") as f:
        drafts = f.read()
    for token in (
        "Google Search Console",
        "Bing Webmaster Tools",
        "microsoft/winget-pkgs",
        "ScoopInstaller/Main",
        "dhamaniasad/awesome-postgres",
        "Analytics (GA4",
        "{{SITE}}",
        "{{VERSION}}",
        "{{EXE}}",
        "{{SHA256}}",
        "{{GA_ID}}",
        "winget validate --manifest",
        "checkver.ps1",
    ):
        assert token in drafts, f"Missing expected token in drafts doc: {token}"

    with open(README_PATH, "r", encoding="utf-8") as f:
        readme = f.read()
    assert "#830" in readme and "#1093" in readme
    assert "0/6 → 6/6" in readme
    print("PASS: pr830_pr1093_delta_and_drafts_completeness")


def test_governance_zero_external_submission_and_privacy():
    data = load_data()
    gov = data["governance"]
    assert gov["draftPrOnly"] is True
    for k in (
        "externalSubmissionPerformed",
        "formalCatalogInclusion",
        "publication",
        "signing",
        "merging",
        "workflowDispatched",
        "upstreamContactSent",
        "restartedStoppedPr930NoticeBatch",
        "secretsOrLiveIdsIncluded",
    ):
        assert gov[k] is False, f"Governance flag {k} must be False"
    assert data["numeratorImpact"]["externalSubmissionPerformedCount"] == 0
    assert data["numeratorImpact"]["accountOperationsPerformedCount"] == 0

    raw_text = json.dumps(data, ensure_ascii=False)
    # Must not contain live GA4 IDs (G-XXXXXXXXXX) or GitHub PATs
    assert not re.search(r"\bG-[A-Z0-9]{6,}\b", raw_text), "Live GA4 measurement ID detected"
    assert not re.search(r"gh[pousr]_[A-Za-z0-9]{20,}", raw_text), "GitHub token detected"
    print("PASS: governance_zero_external_submission_and_privacy")


if __name__ == "__main__":
    test_6_channels_bindings_and_structure()
    test_pr830_pr1093_delta_and_drafts_completeness()
    test_governance_zero_external_submission_and_privacy()
    print("ALL 3/3 TESTS PASSED.")
