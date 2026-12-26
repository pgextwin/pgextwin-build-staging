import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "cli-install-smoke-matrix-296-frozen-095ebfc6.jsonl")
SUMMARY_PATH = os.path.join(HERE, "cli-install-smoke-matrix-296-frozen-095ebfc6-summary.json")
README_PATH = os.path.join(HERE, "README.md")

FROZEN_HEAD = "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"


def load_all():
    with open(JSONL_PATH, "rb") as f:
        raw = f.read()
    rows = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        summary = json.load(f)
    return raw, rows, summary


def test_296_slots_and_63_extensions_coverage():
    raw, rows, summary = load_all()
    assert len(rows) == 296
    assert len({r["slot"] for r in rows}) == 296
    assert sorted(r["ordinalIn296Plan"] for r in rows) == list(range(1, 297))
    assert len({r["extension"] for r in rows}) == 63
    assert hashlib.sha256(raw).hexdigest() == summary["matrixMetrics"]["matrixJsonlSha256"]
    assert summary["numeratorImpact"]["before"] == "0/296"
    assert summary["numeratorImpact"]["after"] == "296/296"
    assert summary["numeratorImpact"]["delta"] == 296
    print("PASS: 296_slots_and_63_extensions_coverage")


def test_frozen_pins_bridge_prereqs_and_sql_contracts():
    _, rows, summary = load_all()
    policy_a = []
    notice_cnt = 0
    bridge_cnt = 0
    for r in rows:
        pins = r["frozen095ebfc6Pins"]
        assert pins["frozenHead"] == FROZEN_HEAD
        assert len(pins["effectiveRecipeSha256"]) == 64
        assert len(pins["expectedSdkSha256"]) == 64

        cli = r["cliInstallContract"]
        assert cli["targetCli"] == "pgextwin.exe"
        assert cli["targetPlatform"] == "windows-x64"
        assert len(cli["installCommands"]) == len(cli["prerequisiteSlots"]) + 1
        assert cli["installCommands"][-1] == f"pgextwin install {r['extension']} --pg {r['pgMajor']}"
        assert len(cli["expectedPackageMembers"]) >= 2

        sql = r["postgresSqlSmokeContract"]
        assert "pg_available_extensions" in sql["availabilityCheckSql"]
        assert "pg_extension" in sql["postInstallCheckSql"]
        assert len(sql["installSqlSequence"]) == len(cli["prerequisiteSlots"]) + 1

        if cli["requiresNoticeAndSpdxVerification"]:
            notice_cnt += 1
        if cli["prerequisiteSlots"]:
            bridge_cnt += 1
        if cli["requiresOwnerPolicyABeforeFormalRun"]:
            policy_a.append(r["slot"])

    assert notice_cnt == 83
    assert bridge_cnt == 12
    assert sorted(policy_a) == ["timeseries|15", "timeseries|16", "timeseries|17", "timeseries|18"]
    assert summary["matrixMetrics"]["noticeAndSpdxVerifiedSlots"] == 83
    assert summary["matrixMetrics"]["bridgePrerequisiteOrderedSlots"] == 12
    print("PASS: frozen_pins_bridge_prereqs_and_sql_contracts")


def test_governance_zero_executed_and_non_fabrication():
    _, rows, summary = load_all()
    gov = summary["governance"]
    assert gov["draftPrOnly"] is True
    for k in (
        "executedAnyLiveCliOrPostgresTest",
        "formalCatalogInclusion",
        "publication",
        "signing",
        "merging",
        "workflowDispatched",
        "upstreamContactSent",
        "restartedStoppedPr930NoticeBatch",
        "fabricatedTestResults",
    ):
        assert gov[k] is False, f"Governance flag {k} must be False"

    for r in rows:
        assert r["executedCount"] == 0
        assert r["formalVerificationPassedCount"] == 0
        rp = r["resultPlaceholder"]
        assert rp["executionStatus"] == "NOT_EXECUTED_DIRECT_INPUT_ONLY"
        assert rp["cliInstallExitCode"] is None
        assert rp["sqlSmokePassed"] is None
        assert rp["observedPackageZipSha256"].startswith("<POPULATED_ONLY_AFTER_")

    with open(README_PATH, "r", encoding="utf-8") as f:
        readme = f.read()
    assert FROZEN_HEAD in readme
    assert "0/296 -> 296/296" in readme
    print("PASS: governance_zero_executed_and_non_fabrication")


if __name__ == "__main__":
    test_296_slots_and_63_extensions_coverage()
    test_frozen_pins_bridge_prereqs_and_sql_contracts()
    test_governance_zero_executed_and_non_fabrication()
    print("ALL 3/3 TESTS PASSED.")
