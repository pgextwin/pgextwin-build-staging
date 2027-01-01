import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
REPO_ROOT = PACK_DIR.parents[1]
SERIAL_DIR = PACK_DIR / "serial-apply-input"
OVERLAY_DIR = SERIAL_DIR / "build-overlay" / "extensions" / "pgsodium"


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

    def test_serial_apply_build_overlay_pg15_to_19_and_contract(self):
        ext = json.loads((OVERLAY_DIR / "extension.json").read_text(encoding="utf-8"))
        self.assertEqual(ext["postgresql"]["majors"], [15, 16, 17, 18, 19])
        for rel in ("adapter.ps1", "tests/smoke-test.ps1", "tests/smoke-client.ps1"):
            text = (OVERLAY_DIR / rel).read_text(encoding="utf-8")
            self.assertIn("@(15,16,17,18,19)", text)
            self.assertNotIn("-ne 17", text)
        res = subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "scripts" / "validate-test-contract.py"),
                "--schema",
                str(REPO_ROOT / "schema" / "test-contract.schema.json"),
                "--contract",
                str(OVERLAY_DIR / "tests" / "test-contract.json"),
                "--extension-config",
                str(OVERLAY_DIR / "extension.json"),
                "--repository-root",
                str(OVERLAY_DIR),
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, f"validate-test-contract failed: {res.stdout}\n{res.stderr}")

    def test_serial_apply_catalog_input_and_handoff_fail_closed(self):
        cat_in = json.loads((SERIAL_DIR / "catalog-input.pending.json").read_text(encoding="utf-8"))
        handoff = json.loads((SERIAL_DIR / "handoff.json").read_text(encoding="utf-8"))
        self.assertTrue(cat_in["candidateOnly"])
        self.assertFalse(cat_in["formalInclusion"])
        self.assertIsNone(cat_in["authorization"]["pgsodium"])
        route = cat_in["packages"][0]["package"]["routes"][0]
        self.assertEqual(route["pgMajors"], [15, 16, 17, 18, 19])
        self.assertEqual(route["release"]["approval"]["status"], "pending")
        assets = route["release"]["assets"]
        self.assertEqual([a["pgMajor"] for a in assets], [15, 16, 17, 18, 19])
        for a in assets:
            for k in ("assetId", "bytes", "downloadUrl", "releaseId", "releaseTag", "sha256"):
                self.assertIsNone(a[k])
        self.assertTrue(handoff["candidateOnly"])
        self.assertFalse(handoff["formalInclusion"])
        self.assertFalse(handoff["signaturesCreated"])
        self.assertFalse(handoff["proposedScopeChangesApplied"])
        self.assertEqual([r["pgMajor"] for r in handoff["receipts"]], [15, 16, 17, 18, 19])
        self.assertEqual(
            [r["run"] for r in handoff["receipts"]],
            [s["runId"] for s in self.pack["slotMeasurements"]],
        )

    def test_prepare_catalog_input_fails_closed_when_unapproved(self):
        catalog_checkout = Path("/tmp/catalog-readonly")
        if not (catalog_checkout / "registry" / "current.json").is_file():
            self.skipTest("catalog-readonly checkout not present in this environment")
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run(
                [
                    sys.executable,
                    str(SERIAL_DIR / "prepare-catalog-input.py"),
                    "--catalog",
                    str(catalog_checkout),
                    "--input",
                    str(SERIAL_DIR / "catalog-input.pending.json"),
                    "--output",
                    tmp,
                    "--catalog-commit",
                    "ea8a8715b4ecfb2584d6df335e077994287a4fce",
                ],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("No owner-authorized production input", res.stderr)


if __name__ == "__main__":
    unittest.main()
