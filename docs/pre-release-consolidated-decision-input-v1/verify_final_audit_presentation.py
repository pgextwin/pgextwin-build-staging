#!/usr/bin/env python3
"""Offline consistency/readback and unittest suite for pre-release consolidated judgment presentation final audit."""
import copy
import json
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
JSON_PATH = HERE / "final-audit-presentation.json"
MD_PATH = HERE / "FINAL-AUDIT-PRESENTATION.md"
B4_PATH = HERE / "b4-decision-evidence-delta.json"
OWN_PATH = HERE / "owner-decision-summary-integrated.json"
OWN_MD_PATH = HERE / "OWNER-DECISION-SUMMARY.md"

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


def readback(data, md_text, b4_data, own_data):
    need(data["candidateOnly"] is True, "must be candidateOnly")
    need(data["internalAuditProgress"] == {"before": "0/1", "after": "1/1"}, "internal audit progress drift")
    need(data["dotEvidencePr1895"]["head"] == "21ae4e0576073b174900e5a8982be7d93603e0de", "#1895 HEAD drift")
    need(data["dotEvidencePr1895"]["head"] == b4_data["latestEvidenceConsistencyCheck"]["companionPr1895Head"], "#1895 HEAD mismatch with b4 delta")
    need(data["dotEvidencePr1895"]["acceptedEvidenceCount"] == b4_data["latestEvidenceConsistencyCheck"]["companionPr1895AcceptedEvidenceCount"] == 19, "accepted evidence count drift")
    need(data["crossCheckFindings"]["b4CurrentCandidateScopeVerified"] == b4_data["latestEvidenceConsistencyCheck"]["currentCandidateScope"], "B4 candidate scope mismatch")
    need(data["crossCheckFindings"]["b4CurrentCandidateScopeVerified"] == own_data["reconciledSections"]["b4"]["currentCandidateScope"], "B4 candidate scope mismatch with owner summary")
    need(data["auditedBasePr1889Head"] == "e5f1ea11c125f12cb4ab8df689116b979441c351", "#1889 base HEAD drift")

    pa = data["parentNumeratorEvidenceAssessment"]
    need(pa["anyParentNumeratorMovable"] is False, "parent numerator must not be movable without formal evidence")
    expected_parent = {
        "pgStatsinfo": "0/1",
        "groupC1": "0/3",
        "groupB": "14/26",
        "groupB4": "0/5",
        "groupA": "0/3",
        "odbcFdw": "0/1",
        "nonIncludedClassification": "0/1",
        "inProgressListWebsiteReflection": "0/1",
        "upstreamApproved": "24/79",
        "upstreamSent": "24/79",
        "newDenominatorsOrGatesAdded": False,
    }
    need(pa["parentNumeratorsUnchanged"] == expected_parent, "parent numerators changed")

    blocks = data["auditedBlocks"]
    need(len(blocks) == 6, "must audit all 6 blocks (step5 1-5 + deferred 5)")
    for b in blocks:
        need(b["movable"] is False, f"{b['blockId']} marked movable")
        need(b["presentationConsistentWith1895"] is True, f"{b['blockId']} inconsistent")
        need(len(b["unconfirmedItems"]) >= 1, f"{b['blockId']} missing unconfirmedItems")

    sg = data["safetyGuards"]
    need(all(v is True for v in sg.values()), "safety guard violated")

    for tok in (
        "21ae4e0576073b174900e5a8982be7d93603e0de",
        "e5f1ea11c125f12cb4ab8df689116b979441c351",
        "内部監査 `0/1 → 1/1`",
        "counted_in_parent_numerator=false",
        "277054c391c7b43d349dd630ceb0df82c449f4a5",
    ):
        need(tok in md_text, f"MD missing {tok}")
    fc = data["freshnessConfirmation"]
    need(fc["internalProgress"] == {"before": "0/1", "after": "1/1"}, "freshness confirmation progress drift")
    need(fc["pr1895LatestHeadObserved"] == "21ae4e0576073b174900e5a8982be7d93603e0de", "freshness #1895 HEAD drift")
    need(len(fc["itemByItemEvidenceMap"]) == 5 and all(x["reflectedIn1889"] for x in fc["itemByItemEvidenceMap"]), "freshness map drift")
    own_md = OWN_MD_PATH.read_text(encoding="utf-8")
    need("21ae4e0576073b174900e5a8982be7d93603e0de" in own_md, "OWNER-DECISION-SUMMARY.md missing #1895 21ae4e05")
    need("0dac7ad3" not in own_md, "stale 0dac7ad3 still in OWNER-DECISION-SUMMARY.md")
    need("52443758740" in own_md and "52443758740" in md_text, "wrappers in-progress Run 52443758740 missing")
    return True


class TestFinalAuditPresentation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.b4_data = json.loads(B4_PATH.read_text(encoding="utf-8"))
        cls.own_data = json.loads(OWN_PATH.read_text(encoding="utf-8"))

    def test_readback_passes(self):
        self.assertTrue(readback(self.data, self.md_text, self.b4_data, self.own_data))

    def test_negative_mutations_rejected(self):
        mutations = [
            lambda a: a["parentNumeratorEvidenceAssessment"].update(anyParentNumeratorMovable=True),
            lambda a: a["parentNumeratorEvidenceAssessment"]["parentNumeratorsUnchanged"].update(groupB="15/26"),
            lambda a: a["auditedBlocks"][2].update(movable=True),
            lambda a: a["safetyGuards"].update(noDispatch=False),
        ]
        for mutate in mutations:
            altered = copy.deepcopy(self.data)
            mutate(altered)
            with self.assertRaises(ValueError):
                readback(altered, self.md_text, self.b4_data, self.own_data)

    def test_public_safety_and_no_mojibake(self):
        for path in (JSON_PATH, MD_PATH):
            content = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} in {path}")


if __name__ == "__main__":
    unittest.main()
