#!/usr/bin/env python3
"""Offline consistency/readback and unittest suite for C1 decision evidence delta."""
import copy
import json
import pathlib
import re
import unittest

HERE = pathlib.Path(__file__).resolve().parent
JSON_PATH = HERE / "c1-decision-evidence-delta.json"
MD_PATH = HERE / "C1-DECISION-EVIDENCE-DELTA.md"

C1_NAMES = {"pg_jieba", "pg_tokenizer", "zhparser"}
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
    need(set(data["baseDecisionInput"]["appliesOnlyTo"]) == C1_NAMES, "C1 scope drift")

    prog = data["progress"]
    need(prog["c1EvidenceDeltaBefore"] == "0/1", "delta before drift")
    need(prog["c1EvidenceDeltaAfter"] == "1/1", "delta after drift")
    need(prog["parentC1NumeratorUnchanged"] == "0/3", "parent C1 numerator drift")
    need(prog["formalDecisionUnchanged"] == "0/3", "formal decision numerator drift")

    sc = data["summaryCounts"]
    need(sc["probeSuccess"] == "3/3", "probeSuccess drift")
    need(sc["functionalGuaranteeMeasured"] == "3/3", "functional drift")
    need(sc["centralContractReady"] == "3/3", "centralContractReady drift")
    need(sc["formalInclusionDecision"] == "0/3", "formalDecision drift")

    rows = {row["id"]: row for row in data["targets"]}
    need(set(rows) == C1_NAMES and len(rows) == 3, "target set drift")

    # pg_jieba & zhparser PG15-19 all 5 slots backed by success runs
    for name in ("pg_jieba", "zhparser"):
        r = rows[name]
        need(r["pgCoverage"]["supportedMajors"] == [15, 16, 17, 18, 19], f"{name} majors drift")
        by_major = r["pgCoverage"]["probeRunsByMajor"]
        need(set(by_major) == {"pg15", "pg16", "pg17", "pg18", "pg19"}, f"{name} 5-slot keys drift")
        for m, info in by_major.items():
            need(info["conclusion"] == "success", f"{name} {m} not success")
            need(re.fullmatch("[a-f0-9]{40}", info["head"]), f"{name} {m} head format")

    # pg_tokenizer PG15-18 supported, PG19 unsupported, gemma2b/wiki_tocken excluded
    tok = rows["pg_tokenizer"]
    need(tok["pgCoverage"]["supportedMajors"] == [15, 16, 17, 18], "pg_tokenizer majors drift")
    need(tok["pgCoverage"]["unsupportedMajors"] == [19], "pg_tokenizer PG19 unsupported drift")
    need(tok["technical"]["excludedModels"] == ["gemma2b", "wiki_tocken"], "excludedModels drift")
    need(tok["technical"]["fullTransitiveNoticeClosure"] is False, "closure overstated")
    need(tok["technical"]["centralCandidatePackageMeasured"] is None, "central package overstated")

    # All 8 functional/static runs verified
    used_runs = [str(rid) for row in rows.values() for rid in row["functionalRuns"]]
    evidence = data["evidence"]
    need(len(set(used_runs)) == len(used_runs) == 8 and set(used_runs) == set(evidence), "evidence link drift")
    for rid, b in evidence.items():
        need(b["conclusion"] == "success", f"run {rid} not success")
        need(re.fullmatch("[a-f0-9]{40}", b["head"]), f"run {rid} head format")
        for h in (b["artifactSha256"], b["inner"]["sha256"]):
            need(re.fullmatch("[a-f0-9]{64}", h), f"run {rid} sha256 format")
        need(re.fullmatch("[a-f0-9]{8}", b["inner"]["crc32"]), f"run {rid} crc32 format")
        need(b["artifactBytes"] > 0 and b["inner"]["bytes"] > 0, f"run {rid} byte count")
        obs = b["observed"]
        need(obs["candidateOnly"] is True, f"run {rid} noncandidate")
        for false_key in ("signature", "publication", "formalInclusion", "formalRedistribution", "rawPackageUploaded"):
            if false_key in obs:
                need(obs[false_key] is False, f"run {rid} {false_key} drift")

    need(all(row["technical"]["productionApplied"] is False for row in rows.values()), "production applied")

    lim = data["limitations"]
    need(lim["formalDecisionsMade"] is False, "decision invented")
    need(lim["noNewDenominatorsOrGates"] is True, "new gate added")
    need(lim["noDuplicateDotLaneWork"] is True, "duplicate dot lane violation")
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


class TestC1DecisionEvidenceDelta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_readback_passes(self):
        self.assertEqual(readback(self.data), 8)

    def test_negative_mutations_rejected(self):
        mutations = [
            lambda a: a["targets"][1]["pgCoverage"]["supportedMajors"].append(19),
            lambda a: a["targets"][1]["technical"].update(fullTransitiveNoticeClosure=True),
            lambda a: a["limitations"].update(formalDecisionsMade=True),
            lambda a: a["existingFormalNumeratorsUnchanged"].update(groupC1="3/3"),
        ]
        for mutate in mutations:
            altered = copy.deepcopy(self.data)
            mutate(altered)
            with self.assertRaises(ValueError):
                readback(altered)

    def test_markdown_contains_key_evidence_ids(self):
        for marker in (
            "52336549909",
            "52316716307",
            "52338420411",
            "52327763873",
            "52335680827",
            "52310653249",
            "52338106660",
            "52427035054",
            "52424611795",
            "52427030368",
            "gemma2b",
            "wiki_tocken",
            "pgrx =0.16.1",
            "C1 evidence delta `0/1 → 1/1`",
        ):
            self.assertIn(marker, self.md_text)

    def test_public_safety_and_no_mojibake(self):
        for path in (JSON_PATH, MD_PATH):
            content = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} in {path}")


if __name__ == "__main__":
    unittest.main()
