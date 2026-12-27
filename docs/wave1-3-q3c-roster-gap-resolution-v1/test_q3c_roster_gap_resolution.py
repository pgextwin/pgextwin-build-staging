import json
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT_PATH = os.path.join(HERE, "q3c-roster-gap-audit.json")
IDENTITY_PATH = os.path.join(HERE, "q3c-catalog-identity-draft.json")


class TestQ3cRosterGapResolution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(AUDIT_PATH, "r", encoding="utf-8") as f:
            cls.audit = json.load(f)
        with open(IDENTITY_PATH, "r", encoding="utf-8") as f:
            cls.identity = json.load(f)

    def test_five_slots_pg15_to_19_and_pins(self):
        src = self.audit["canonicalSource"]
        self.assertEqual(src["extension"], "q3c")
        self.assertEqual(src["version"], "2.0.6")
        self.assertEqual(src["upstreamRepository"], "segasai/q3c")
        self.assertEqual(src["pgMajors"], [15, 16, 17, 18, 19])
        self.assertEqual(src["slots"], ["q3c|15", "q3c|16", "q3c|17", "q3c|18", "q3c|19"])
        self.assertEqual(src["license"], "GPL-2.0-or-later")
        self.assertEqual(self.audit["numeratorTransition"]["before"], "0/6")
        self.assertEqual(self.audit["numeratorTransition"]["after"], "1/6")

    def test_identity_draft_matches_catalog_schema_v1(self):
        ident = self.identity
        self.assertEqual(ident["schemaVersion"], 1)
        self.assertEqual(ident["name"], "q3c")
        self.assertRegex(ident["name"], r"^[a-z][a-z0-9_]{0,63}$")
        self.assertEqual(ident["upstreamRepository"], "segasai/q3c")
        intake = ident["intake"]
        self.assertEqual(intake["class"], "distributed")
        self.assertIs(intake["distributionAllowed"], True)
        self.assertEqual(intake["registrationSource"], "first-release-registry")
        self.assertEqual(intake["expectedUpstreamRepository"], "segasai/q3c")
        self.assertIs(intake["sealedUpstream"], True)
        dist = ident["distribution"]
        self.assertEqual(dist["repository"], "pgextwin/build")
        self.assertIs(dist["centralOnly"], True)
        self.assertEqual(dist["license"], "GPL-2.0-or-later")
        self.assertEqual(dist["ledgerPath"], "packages/q3c.json")
        res = ident["research"]
        self.assertRegex(res["lastReviewed"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertGreaterEqual(len(res["evidenceUrls"]), 1)
        for u in res["evidenceUrls"]:
            self.assertTrue(u.startswith("https://"))
            self.assertNotIn("pgextwin/build/releases", u)

    def test_catalog_index_sorted_insertion_order(self):
        ins = self.audit["minimalResolutionPlan"]["catalogIndexInsertion"]
        neighbors = ins["sortedNeighbors"]
        ordered = [neighbors["before"], ins["entry"], neighbors["after"]]
        self.assertEqual(ordered, sorted(ordered))
        self.assertEqual(ins["entry"], "q3c")

    def test_zero_execution_governance_guards(self):
        gov = self.audit["governance"]
        for k in [
            "formalInclusionExecuted",
            "publicationExecuted",
            "signingExecuted",
            "mergeExecuted",
            "dispatchExecuted",
            "upstreamSent",
            "pr930Restarted",
        ]:
            self.assertIs(gov[k], False)


if __name__ == "__main__":
    unittest.main()
