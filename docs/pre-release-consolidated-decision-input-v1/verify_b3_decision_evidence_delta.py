#!/usr/bin/env python3
"""Offline consistency/readback and unittest suite for B3 decision evidence delta."""
import copy
import json
import pathlib
import re
import unittest

HERE = pathlib.Path(__file__).resolve().parent
JSON_PATH = HERE / "b3-decision-evidence-delta.json"
MD_PATH = HERE / "B3-DECISION-EVIDENCE-DELTA.md"

B3_NAMES = {"pg_parquet", "parquet_fdw", "parquet_s3_fdw", "pg_mooncake"}
FORBIDDEN_TOKENS = [
    "hold" + "48",
    "private" + "-prep",
    "private" + "_prep",
    "/working" + "_dir/",
    "T" + "BD",
    "[In" + "sert",
    "\ufffd",
]


def need(ok, detail):
    if not ok:
        raise ValueError(detail)


def readback(data):
    need(data["candidateOnly"] is True, "must be candidateOnly")
    need(data["baseDecisionInput"]["outsideDeltaUnchanged"] is True, "outside delta changed")
    need(set(data["baseDecisionInput"]["appliesOnlyTo"]) == B3_NAMES, "B3 scope drift")
    need(data["progress"]["b3EvidenceDeltaBefore"] == "0/1", "progress before drift")
    need(data["progress"]["b3EvidenceDeltaAfter"] == "1/1", "progress after drift")

    rows = {row["id"]: row for row in data["targets"]}
    need(set(rows) == B3_NAMES and len(rows) == len(data["targets"]), "target set drift")

    # Authoritative B3 target-3 reconciliation
    auth = data["chartReconciliation"]["authoritativeB3Target3Evidence"]
    need(auth["members"] == ["pg_parquet", "parquet_fdw", "parquet_s3_fdw"], "B3 target-3 members drift")
    need(auth["probeSuccess"] == "1/3", "probeSuccess count drift")
    need(auth["functionalGuaranteeMeasured"] == "1/3", "functional count drift")
    need(auth["centralContractReady"] == "2/3", "centralContractReady count drift")
    need(auth["centralContractRuntimeBacked"] == "1/3", "runtime-backed count drift")
    need(auth["pgMooncakeDeferralDecision"] == "0/1", "pg_mooncake count drift")

    # Cross-group check: pg_graphql is B4, never counted in B3
    gql = data["crossGroupReference"]["pg_graphql"]
    need(gql["authoritativeGroup"] == "B4", "pg_graphql group drift")
    need(gql["countedInB3"] is False, "pg_graphql double-counted in B3")
    need(gql["runs"] == [52412980044, 52422276696], "pg_graphql runs drift")

    # Receipt evidence format & safety checks
    evidence = data["evidence"]
    need(set(evidence) == {"52419530924", "52412980044", "52422276696"}, "evidence run keys drift")
    for run_id, b in evidence.items():
        need(b["conclusion"] == "success", f"run {run_id} not success")
        need(re.fullmatch("[a-f0-9]{40}", b["head"]), f"run {run_id} head format")
        for h in (b["artifactSha256"], b["inner"]["sha256"]):
            need(re.fullmatch("[a-f0-9]{64}", h), f"run {run_id} sha256 format")
        need(re.fullmatch("[a-f0-9]{8}", b["inner"]["crc32"]), f"run {run_id} crc32 format")
        need(b["artifactBytes"] > 0 and b["inner"]["bytes"] > 0, f"run {run_id} byte count")
        obs = b["observed"]
        need(obs["candidateOnly"] is True, f"run {run_id} noncandidate")
        for false_key in ("signature", "publication", "formalInclusion", "rawPackageUploaded", "zip.uploaded"):
            if false_key in obs:
                need(obs[false_key] is False, f"run {run_id} {false_key} drift")

    # Deferred / non-production guards
    need(all(row["technical"]["productionApplied"] is False for row in rows.values()), "production applied")
    need(rows["parquet_fdw"]["disposition"] == "defer-from-release-batch", "parquet_fdw disposition drift")
    need(rows["parquet_s3_fdw"]["disposition"] == "defer-from-release-batch", "parquet_s3_fdw disposition drift")
    need(rows["pg_mooncake"]["disposition"] == "kept-non-included", "pg_mooncake disposition drift")

    lim = data["limitations"]
    need(lim["formalDecisionsMade"] is False, "decision invented")
    need(lim["noNewDenominatorsOrGates"] is True, "new gate added")
    need(lim["noNewParquetDeepDive"] is True, "deep dive violation")
    need(lim["noDispatchExecuted"] is True, "dispatch violation")

    unchanged = {
        "groupBCandidates": "14/26",
        "groupB4": "0/5",
        "groupC1": "0/3",
        "pgStatsinfo": "0/1",
        "upstreamApproved": "24/79",
        "upstreamSent": "24/79",
        "newDenominatorsOrGatesAdded": False,
    }
    need(data["existingFormalNumeratorsUnchanged"] == unchanged, "formal numerators changed")
    return len(evidence)


class TestB3DecisionEvidenceDelta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_readback_passes(self):
        self.assertEqual(readback(self.data), 3)

    def test_negative_mutations_rejected(self):
        mutations = [
            lambda a: a["crossGroupReference"]["pg_graphql"].update(countedInB3=True),
            lambda a: a["chartReconciliation"]["authoritativeB3Target3Evidence"].update(
                functionalGuaranteeMeasured="2/3"
            ),
            lambda a: a["limitations"].update(formalDecisionsMade=True),
            lambda a: a["existingFormalNumeratorsUnchanged"].update(newDenominatorsOrGatesAdded=True),
        ]
        for mutate in mutations:
            altered = copy.deepcopy(self.data)
            mutate(altered)
            with self.assertRaises(ValueError):
                readback(altered)

    def test_markdown_contains_key_evidence_ids(self):
        for marker in (
            "52419530924",
            "52412980044",
            "52422276696",
            "52408785312",
            "52412643080",
            "52412060440",
            "a4f3872f4d6723936f8a16aadb85acd92b4b93f9",
            "9f6fda2c3a70f926b3d4213466b1099b64fcdf29",
            "00b6c5d2",
            "B3 evidence delta `0/1 → 1/1`",
        ):
            self.assertIn(marker, self.md_text)

    def test_public_safety_and_no_mojibake(self):
        for path in (JSON_PATH, MD_PATH):
            content = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} in {path}")


if __name__ == "__main__":
    unittest.main()
