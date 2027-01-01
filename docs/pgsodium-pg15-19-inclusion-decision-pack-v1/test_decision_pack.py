import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent


class PgsodiumDecisionPackTest(unittest.TestCase):
    def setUp(self):
        self.pack = json.loads((PACK_DIR / "decision-pack.json").read_text(encoding="utf-8"))
        self.readme = (PACK_DIR / "README.md").read_text(encoding="utf-8")

    def test_candidate_only_and_no_new_gates(self):
        st = self.pack["status"]
        self.assertTrue(st["candidateOnly"])
        self.assertFalse(st["formalInclusionAuthorized"])
        self.assertFalse(st["signaturesCreated"])
        self.assertFalse(st["published"])
        self.assertFalse(st["upstreamSent"])
        self.assertFalse(st["newGatesOrDenominatorsAdded"])

    def test_slot_counts_match_confirmed_entries(self):
        slots = self.pack["slotMeasurements"]
        self.assertEqual([s["pgMajor"] for s in slots], [15, 16, 17, 18, 19])
        confirmed = [s for s in slots if s["confirmed"] and s["runConclusion"] == "success"]
        unconfirmed = [s for s in slots if not s["confirmed"]]
        self.assertEqual(len(confirmed), self.pack["status"]["confirmedSuccessSlots"])
        self.assertEqual(len(unconfirmed), self.pack["status"]["unconfirmedSlots"])
        self.assertEqual(len(slots), self.pack["status"]["targetSlots"])
        for s in confirmed:
            self.assertIsInstance(s["runId"], int)
            self.assertIsInstance(s["artifactId"], int)
            self.assertTrue(s["artifactDigest"].startswith("sha256:"))
            self.assertEqual(len(s["receipt"]["zipSha256"]), 64)
            self.assertEqual(s["receipt"]["status"], "pass")
            self.assertTrue(s["receipt"]["keyManagementTested"])
            self.assertTrue(s["receipt"]["tceTested"])
            self.assertTrue(s["receipt"]["getkeyScriptNoOpenssl"])
            self.assertTrue(s["receipt"]["serverRootKeyLoadedLogObserved"])
            self.assertTrue(s["receipt"]["existingK4"])
            self.assertEqual(s["receipt"]["licenseReferences"], 2)
            self.assertEqual(s["receipt"]["installMembers"], 28)
            self.assertEqual(s["receipt"]["zipMembers"], 31)
            self.assertTrue(s["receipt"]["candidateOnly"])
            self.assertFalse(s["receipt"]["formalRedistribution"])
            self.assertFalse(s["receipt"]["originalUpload"])
            self.assertIn(str(s["runId"]), self.readme)
            self.assertIn(str(s["artifactId"]), self.readme)

    def test_license_bundling_hashes_match_expected(self):
        lic = self.pack["licenseBundlingConfirmation"]
        self.assertTrue(lic["k4VerifiedAllFiveSlots"])
        self.assertEqual(lic["zipDestinationCount"], 2)
        by_path = {f["zipPath"]: f for f in lic["files"]}
        self.assertEqual(
            by_path["licenses/pgsodium-LICENSE"]["sha256"],
            "52accd0d33754ea0f2091ca0e195895f41bd6bd3df39d4bec3685acff6387a17",
        )
        self.assertEqual(
            by_path["licenses/libsodium-LICENSE"]["sha256"],
            "508a76d186356c0dd807a670ef510964f8724557024796a2c426c6c0e19ab683",
        )


if __name__ == "__main__":
    unittest.main()
