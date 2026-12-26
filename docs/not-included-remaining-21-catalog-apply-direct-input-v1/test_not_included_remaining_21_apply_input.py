import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(HERE, "not-included-remaining-21-catalog-apply-input.json")
TABLE_PATH = os.path.join(HERE, "not-included-remaining-21-catalog-apply-table.md")
README_PATH = os.path.join(HERE, "README.md")

EXISTING_8_IDS = {
    "pgroonga",
    "pg_lockout",
    "pg_prohibit_commands",
    "pgagent",
    "edb_language_pack",
    "asp_bluefin",
    "postgresql_minor_updates",
    "edb_commercial_tools",
}
SEPARATE_5_WATCH_IDS = {
    "timescaledb",
    "hypopg",
    "pg_qualstats",
    "pg_permissions",
    "pg_squeeze",
}
ALLOWED_FIELDS = {
    "id",
    "displayName",
    "reason",
    "lastReviewed",
    "officialUrl",
    "officialLabel",
}


def load_data():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def test_remaining_21_count_uniqueness_and_non_overlap():
    data = load_data()
    items = data["items"]
    assert len(items) == 21, f"Expected 21 items, got {len(items)}"
    ids = [x["id"] for x in items]
    assert len(set(ids)) == 21, "Duplicate id inside remaining 21"
    assert not (set(ids) & EXISTING_8_IDS), f"Overlap with existing 8: {set(ids) & EXISTING_8_IDS}"
    assert not (set(ids) & SEPARATE_5_WATCH_IDS), f"Overlap with separate 5: {set(ids) & SEPARATE_5_WATCH_IDS}"

    assert data["numeratorImpact"]["before"] == "8/29"
    assert data["numeratorImpact"]["after"] == "29/29"
    assert data["numeratorImpact"]["delta"] == 21
    assert data["existingLiveBaseline"]["existingDisplayedCanonicalCount"] == 8
    print("PASS: remaining_21_count_uniqueness_and_non_overlap")


def test_public_safe_fields_bilingual_and_urls():
    data = load_data()
    date_re = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    for it in data["items"]:
        keys = set(it.keys())
        assert keys == ALLOWED_FIELDS, f"{it['id']} has disallowed/missing fields: {keys ^ ALLOWED_FIELDS}"
        assert it["officialUrl"].startswith("https://"), f"{it['id']} non-https URL: {it['officialUrl']}"
        assert date_re.match(it["lastReviewed"]), f"{it['id']} bad date: {it['lastReviewed']}"
        for field in ("displayName", "reason", "officialLabel"):
            assert set(it[field].keys()) == {"en", "ja"}, f"{it['id']} {field} must have en & ja"
            assert it[field]["en"].strip(), f"{it['id']} empty {field}.en"
            assert it[field]["ja"].strip(), f"{it['id']} empty {field}.ja"

    with open(TABLE_PATH, "r", encoding="utf-8") as f:
        table_md = f.read()
    for it in data["items"]:
        assert f"`{it['id']}`" in table_md, f"{it['id']} missing from Markdown table"
    print("PASS: public_safe_fields_bilingual_and_urls")


def test_governance_and_hygiene():
    data = load_data()
    gov = data["governance"]
    assert gov["draftPrOnly"] is True
    assert gov["publicPrimarySourcesOnly"] is True
    for k in (
        "privateMasterTranscribed",
        "fabricatedData",
        "formalCatalogInclusion",
        "publication",
        "signing",
        "merging",
        "workflowDispatched",
        "upstreamContactSent",
        "restartedStoppedPr930NoticeBatch",
    ):
        assert gov[k] is False, f"Governance flag {k} must be False"

    with open(README_PATH, "r", encoding="utf-8") as f:
        readme = f.read()
    assert "8/29 → 29/29" in readme
    assert "#1016" in readme and "#1065" in readme and "#1067" in readme and "#1073" in readme
    print("PASS: governance_and_hygiene")


if __name__ == "__main__":
    test_remaining_21_count_uniqueness_and_non_overlap()
    test_public_safe_fields_bilingual_and_urls()
    test_governance_and_hygiene()
    print("ALL 3/3 TESTS PASSED.")
