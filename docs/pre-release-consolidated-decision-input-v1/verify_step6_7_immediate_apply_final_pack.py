#!/usr/bin/env python3
"""Offline consistency/readback and unittest suite for Step 6 & 7 immediate-apply final pack."""
import copy
import json
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
JSON_PATH = HERE / "step6-7-immediate-apply-final-pack.json"
MD_PATH = HERE / "STEP6-7-IMMEDIATE-APPLY-FINAL-PACK.md"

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


def readback(data, md_text):
    need(data["candidateOnly"] is True, "must be candidateOnly")
    need(data["actualPublicationExecuted"] is False, "must not execute publication")
    need(data["actualWebsiteReflectionExecuted"] is False, "must not execute website reflection")

    prog = data["progress"]
    need(prog["step6And7ImmediateApplyFinalCheckBefore"] == "0/1", "internal progress before drift")
    need(prog["step6And7ImmediateApplyFinalCheckAfter"] == "1/1", "internal progress after drift")

    expected_parent = {
        "pgStatsinfo": "0/1",
        "groupC1": "0/3",
        "groupB": "14/26",
        "groupA": "0/3",
        "odbcFdw": "0/1",
        "nonIncludedClassification": "0/1",
        "inProgressListWebsiteReflection": "0/1",
        "upstreamApproved": "24/79",
        "upstreamSent": "24/79",
        "newDenominatorsOrGatesAdded": False,
    }
    need(data["parentNumeratorsUnchanged"] == expected_parent, "parent numerators changed")

    vec = data["vectorscalePreservedJudgment"]
    need(
        vec["runId"] == 52439587391
        and vec["head"] == "4c9ec1ecc00baa52e461fb0871833e390fe07158"
        and vec["candidateLevelAchieved"] is True
        and vec["formalPackageReady"] is False
        and vec["counted_in_parent_numerator"] is False
        and vec["unchangedByThisPack"] is True,
        "vectorscale preserved judgment drift",
    )

    refs = data["verifiedReferences"]
    need(refs["stagingPr1889Head"] == "53a9176b2cff5a393687d68ced431d0f13c3bd58", "#1889 HEAD drift")
    need(refs["stagingPr1850Head"] == "0d9e08cbf4e2d126a78c21e7b871da6518aa2bcd", "#1850 HEAD drift")
    need(refs["catalogPr32"]["head"] == "cbfd729ddde26f28519a395092b076c4dea29903", "#32 HEAD drift")
    need(refs["catalogPr33"]["head"] == "5343284d8fe2379ce7a172a24da6fd3e92e2069f", "#33 HEAD drift")
    need(refs["contradictionsWithPr1889"] == 0, "contradictions drift")
    need(refs["catalogMergeConflictsMainThen32Then33"] == 0, "merge conflict drift")

    table = data["classificationTable"]
    need(len(table) == 30, "classificationTable must have 30 items")
    counts = {}
    in_prog = []
    for row in table:
        need(row["ownerConfirmationRequired"] is True, f"owner confirmation missing for {row['id']}")
        need(bool(row["evidence"].strip()), f"evidence empty for {row['id']}")
        need(bool(row["unconfirmed"].strip()), f"unconfirmed empty for {row['id']}")
        need(f"`{row['id']}`" in md_text, f"MD missing item {row['id']}")
        counts[row["category"]] = counts.get(row["category"], 0) + 1
        if row["category"] == "in-progress":
            in_prog.append(row["id"])

    expected_counts = {
        "in-progress": 10,
        "planned": 7,
        "ineligible-by-terms": 5,
        "out-of-scope": 8,
    }
    need(counts == expected_counts, f"category counts drift: {counts}")
    need(data["classificationSummary"]["countsByCategory"] == expected_counts, "summary counts drift")
    need(data["classificationSummary"]["inProgressIds"] == in_prog, "inProgressIds drift")

    chk = data["step7WebsiteChecklist"]
    for key in ("inclusionCriteria", "exclusionCriteria", "publicSafetyChecks", "applyProcedure", "rollbackConditions"):
        need(len(chk[key]) >= 4, f"checklist section {key} too short")

    for marker in (
        "53a9176b2cff5a393687d68ced431d0f13c3bd58",
        "cbfd729ddde26f28519a395092b076c4dea29903",
        "5343284d8fe2379ce7a172a24da6fd3e92e2069f",
        "0d9e08cbf4e2d126a78c21e7b871da6518aa2bcd",
        "52439587391",
        "counted_in_parent_numerator=false",
        "第6・7手 即適用最終確認",
        "判断者確認欄",
        "差し戻し条件",
    ):
        need(marker in md_text, f"MD missing marker {marker}")
    return True


class TestStep67ImmediateApplyFinalPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md_text = MD_PATH.read_text(encoding="utf-8")

    def test_readback_passes(self):
        self.assertTrue(readback(self.data, self.md_text))

    def test_negative_mutations_rejected(self):
        mutations = [
            lambda a: a["parentNumeratorsUnchanged"].update(nonIncludedClassification="1/1"),
            lambda a: a["parentNumeratorsUnchanged"].update(inProgressListWebsiteReflection="1/1"),
            lambda a: a.update(actualPublicationExecuted=True),
            lambda a: a.update(actualWebsiteReflectionExecuted=True),
            lambda a: a["vectorscalePreservedJudgment"].update(counted_in_parent_numerator=True),
            lambda a: a["classificationTable"].pop(),
        ]
        for mutate in mutations:
            altered = copy.deepcopy(self.data)
            mutate(altered)
            with self.assertRaises(ValueError):
                readback(altered, self.md_text)

    def test_public_safety_and_no_mojibake(self):
        for path in (JSON_PATH, MD_PATH):
            content = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} in {path}")


if __name__ == "__main__":
    unittest.main()
