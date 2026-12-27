import json
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "seo-external-6-live-preflight-readiness.json")


class TestSeoExternal6LivePreflightReadiness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            cls.data = json.load(f)

    def test_six_channels_verified_and_zero_external_submission(self):
        channels = self.data["channels"]
        self.assertEqual(len(channels), 6)
        self.assertEqual([c["id"] for c in channels], [1, 2, 3, 4, 5, 6])
        for c in channels:
            self.assertIs(c["externalSubmitted"], False)
            self.assertTrue(c["preflightStatus"].startswith("live_surface_verified"))
            self.assertTrue(c["verifiedEvidence"])
        nt = self.data["numeratorTransition"]
        self.assertEqual(nt["before"], "0/6")
        self.assertEqual(nt["after"], "6/6")
        self.assertEqual(nt["delta"], 6)
        self.assertEqual(nt["externalSubmittedCount"], "0/6")

    def test_live_sitemap_symmetry_and_page_checks(self):
        sm = self.data["measuredLiveSurface"]["sitemapXml"]
        self.assertEqual(sm["httpStatus"], 200)
        self.assertEqual(sm["enUrlCount"], sm["jaUrlCount"])
        self.assertEqual(sm["totalUrlCount"], sm["enUrlCount"] + sm["jaUrlCount"])
        self.assertEqual(sm["urlsMissingThreeHreflangLinks"], 0)
        self.assertEqual(len(sm["sha256"]), 64)
        pages = self.data["measuredLiveSurface"]["checkedPages"]
        self.assertEqual(len(pages), 4)
        for p in pages:
            self.assertEqual(p["httpStatus"], 200)
            self.assertEqual(p["canonical"], p["url"])
            self.assertEqual(p["hreflangCount"], 3)
            self.assertIs(p["hasNoindex"], False)
            self.assertIs(p["hasGtagBeforeConsent"], False)

    def test_zero_execution_governance_guards(self):
        gov = self.data["governance"]
        self.assertEqual(gov["externalSubmissionCount"], 0)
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
