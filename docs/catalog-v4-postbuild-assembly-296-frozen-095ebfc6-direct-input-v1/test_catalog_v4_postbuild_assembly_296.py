import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "catalog-v4-postbuild-assembly-296-frozen-095ebfc6.jsonl")
SUMMARY_PATH = os.path.join(HERE, "catalog-v4-postbuild-assembly-296-frozen-095ebfc6-summary.json")
README_PATH = os.path.join(HERE, "README.md")

FROZEN_HEAD = "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
EFFECTIVE_INDEX_SHA256 = "a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63"
COMMON_SHA256 = "43eada5572f3f4037ea263743fa50dcc267f22ccd224ea07ef3d2fa7942de7be"


def load_all():
    with open(JSONL_PATH, "rb") as f:
        raw = f.read()
    rows = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        summary = json.load(f)
    return raw, rows, summary


def test_296_slots_and_63_extensions_integrity():
    raw, rows, summary = load_all()
    assert len(rows) == 296, f"Expected 296 rows, got {len(rows)}"
    assert len({r["slot"] for r in rows}) == 296
    assert sorted(r["ordinalIn296Plan"] for r in rows) == list(range(1, 297))
    assert hashlib.sha256(raw).hexdigest() == summary["assemblyMetrics"]["assemblyJsonlSha256"]

    exts = {r["extension"] for r in rows}
    rollup = summary["extensionRollup"]
    assert len(rollup) == len(exts), "Extension rollup count mismatch"
    assert sum(e["slotCount"] for e in rollup) == 296
    assert summary["numeratorImpact"]["before"] == "0/296"
    assert summary["numeratorImpact"]["after"] == "296/296"
    assert summary["numeratorImpact"]["delta"] == 296
    print(f"PASS: 296_slots_and_{len(exts)}_extensions_integrity")


def test_frozen_095ebfc6_pins_and_bridge_notice_gates():
    _, rows, summary = load_all()
    notice_cnt = 0
    policy_a = []
    bridge_consumers = []
    for r in rows:
        pins = r["frozen095ebfc6Pins"]
        assert pins["frozenHead"] == FROZEN_HEAD
        assert pins["effectiveRecipesIndexSha256"] == EFFECTIVE_INDEX_SHA256
        assert pins["commonCandidateFilesSha256"] == COMMON_SHA256
        assert len(pins["effectiveRecipeSha256"]) == 64
        assert len(pins["expectedSdkSha256"]) == 64
        assert pins["expectedSdkBytes"] > 0

        uid = r["upstreamIdentity"]
        assert uid["host"] and uid["repository"] and uid["version"] and uid["commit"]

        c = r["catalogV4PostBuildEntryContract"]
        if c["requiresSpdx23SbomAttachment"]:
            notice_cnt += 1
            assert c["requiresNoticeFileInPackage"] is True
            assert r["promotionGuards"]["requireValidateSbomPass"] is True
        if c["requiresOwnerPolicyABeforeFormalCatalogInclusion"]:
            policy_a.append(r["slot"])
        if c["bridgeCentralProviderDependencies"] or c["bridgeSelectedSdkDependencies"]:
            bridge_consumers.append(r["slot"])

    assert notice_cnt == 83, f"Expected 83 NOTICE slots, got {notice_cnt}"
    assert sorted(policy_a) == ["timeseries|15", "timeseries|16", "timeseries|17", "timeseries|18"]
    assert len(bridge_consumers) == 12, f"Expected 12 bridge consumer slots, got {len(bridge_consumers)}"
    assert summary["assemblyMetrics"]["noticeSlots"] == 83
    assert summary["assemblyMetrics"]["nonNoticeSlots"] == 213
    print("PASS: frozen_095ebfc6_pins_and_bridge_notice_gates")


def test_governance_and_non_fabrication_hygiene():
    _, rows, summary = load_all()
    gov = summary["governance"]
    for k in (
        "formalCatalogInclusion",
        "publication",
        "signing",
        "merging",
        "workflowDispatched",
        "upstreamContactSent",
        "restartedStoppedPr930NoticeBatch",
        "fabricatedHashesOrSignatures",
    ):
        assert gov[k] is False, f"Governance flag {k} must be False"

    for k in ("formalCatalogInclusionCount", "formalPublishedCount", "formalSignedCount", "formalCombinationCount"):
        assert summary["numeratorImpact"][k] == 0

    for r in rows:
        assert r["formalCatalogIncluded"] is False
        assert r["formalPublished"] is False
        assert r["formalSigned"] is False
        ing = r["catalogV4PostBuildEntryContract"]["ingestFieldsPopulatedOnlyFromGenuine095ebfc6Receipt"]
        assert ing["packageZipSha256"].startswith("<POPULATED_FROM_GENUINE_")
        assert ing["readbackReceiptSha256"].startswith("<POPULATED_FROM_GENUINE_")
        assert ing["authenticodeSignatureStatus"] == "UNSET_PROHIBITED_UNTIL_OWNER_SIGNING"

    with open(README_PATH, "r", encoding="utf-8") as f:
        readme = f.read()
    assert FROZEN_HEAD in readme
    assert "0/296 -> 296/296" in readme
    print("PASS: governance_and_non_fabrication_hygiene")


if __name__ == "__main__":
    test_296_slots_and_63_extensions_integrity()
    test_frozen_095ebfc6_pins_and_bridge_notice_gates()
    test_governance_and_non_fabrication_hygiene()
    print("ALL 3/3 TESTS PASSED.")
