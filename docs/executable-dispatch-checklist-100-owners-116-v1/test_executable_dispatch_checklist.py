import hashlib
import json
import pathlib
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
CHECKLIST_PATH = BASE_DIR / "checklist-100-owners.jsonl"
MANIFEST_PATH = BASE_DIR / "manifest.json"
README_PATH = BASE_DIR / "README.md"

PR891_HEAD = "f3ef2018018c821933f97bbdd8e301f9bc71654c"
LIVE_HEAD = "3525b403ee04f0a4150b42670fbd0a0f23b75715"


class TestExecutableDispatchChecklist(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [
            json.loads(line)
            for line in CHECKLIST_PATH.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_exact_100_owners_covering_116_unique_items(self):
        self.assertEqual(len(self.rows), 100)
        self.assertEqual([r["executionOrder"] for r in self.rows], list(range(1, 101)))
        self.assertTrue(all(r["dispatchThisRow"] is True for r in self.rows))

        owner_ids = [r["ownerItemId"] for r in self.rows]
        self.assertEqual(len(set(owner_ids)), 100)

        all_covered = []
        all_shared = []
        for r in self.rows:
            self.assertEqual(r["coveredCount"], len(r["coveredItemIds"]))
            self.assertEqual(r["coveredItemIds"][0], r["ownerItemId"])
            self.assertEqual(r["coveredItemIds"][1:], r["sharedItemIds"])
            all_covered.extend(r["coveredItemIds"])
            all_shared.extend(r["sharedItemIds"])

        self.assertEqual(len(all_shared), 16)
        self.assertEqual(len(set(all_shared)), 16)
        self.assertEqual(len(all_covered), 116)
        self.assertEqual(len(set(all_covered)), 116)
        self.assertEqual(set(owner_ids) & set(all_shared), set())

    def test_02_phase_order_and_bridge_dependencies(self):
        phases = [r["phase"] for r in self.rows]
        self.assertEqual(phases[0:5], ["PHASE_1_PLPGSQL_CHECK_5"] * 5)
        self.assertEqual(phases[5:27], ["PHASE_2A_NOTICE_PRIORITY_45"] * 22)
        self.assertEqual(phases[27:88], ["PHASE_2B_NOTICE_61"] * 61)
        self.assertEqual(phases[88:92], ["PHASE_3A_BRIDGE_RECORD"] * 4)
        self.assertEqual(phases[92:96], ["PHASE_3B_BRIDGE_ANALYZE"] * 4)
        self.assertEqual(phases[96:100], ["PHASE_3C_BRIDGE_TIMESERIES"] * 4)

        record_order = {r["pgMajor"]: r["executionOrder"] for r in self.rows[88:92]}
        for r in self.rows[88:100]:
            dep = r["dependencies"]
            self.assertIn("#847", dep["candidateApplyPrerequisite"])
            self.assertIn("#850", dep["candidateApplyPrerequisite"])
            self.assertIn("producer rollover", dep["candidateApplyPrerequisite"])
            self.assertGreaterEqual(len(dep["producerRolloverPrerequisites"]), 2)
            self.assertIn("<POST_847_850_CANDIDATE_HEAD_40HEX>", r["dispatchCommandTemplate"])
            if r["phase"] == "PHASE_3B_BRIDGE_ANALYZE":
                self.assertEqual(dep["upstreamExecutionOrders"], [record_order[r["pgMajor"]]])

    def test_03_dynamic_inputs_placeholders_and_command_templates(self):
        required_base_inputs = {
            "live-preflight.json",
            "sdk-receipt.json",
            "isolation-receipt.json",
            "approval.json",
            "sdk_preflight",
            "private_input_envelope",
        }
        counts = {"curl": 0, "winflex": 0, "meson": 0, "h3": 0, "plpgsql": 0, "bridge": 0}
        for r in self.rows:
            dyn = r["localDynamicInputsRequired"]
            names = {d["name"] for d in dyn}
            self.assertTrue(required_base_inputs.issubset(names))
            for d in dyn:
                self.assertTrue(d["placeholder"].startswith("<") and d["placeholder"].endswith(">"))
                self.assertTrue(d["generationCondition"])
            if "curl-receipt.json" in names:
                counts["curl"] += 1
            if "winflex-receipt.json" in names:
                counts["winflex"] += 1
            if "external-fetch-meson-ninja-receipt.json" in names:
                counts["meson"] += 1
            if "external-fetch-h3-core-receipt.json" in names:
                counts["h3"] += 1
            if "plpgsql-tool-wheels-receipt.json" in names:
                counts["plpgsql"] += 1
            if "producer-rollover-receipt.json" in names:
                counts["bridge"] += 1

            cmd = r["dispatchCommandTemplate"]
            for token in (
                "gh workflow run .github/workflows/single-slot-final.yml",
                "-R pgextwin/private-prep",
                "--ref candidate/final-296-v1",
                "-f expected_commit=",
                "-f allow_pinned_get=true",
                f'-f slot="{r["targetSlot"]}"',
                f'-f mode={r["mode"]}',
                '-f sdk_preflight="<LOCAL_PACKED_SDK_PREFLIGHT_JSON>"',
                '-f private_input_envelope="<LOCAL_PACKED_PRIVATE_INPUT_ENVELOPE_JSON>"',
            ):
                self.assertIn(token, cmd)
            if r["cohort"] != "BRIDGE_28":
                self.assertIn(f"-f expected_commit={LIVE_HEAD}", cmd)

        self.assertEqual(
            counts,
            {"curl": 5, "winflex": 8, "meson": 10, "h3": 5, "plpgsql": 5, "bridge": 12},
        )

    def test_04_readback_stop_and_do_not_proceed_conditions(self):
        for r in self.rows:
            self.assertEqual(r["sourceRefs"]["packPr891"]["pr"], 891)
            self.assertEqual(r["sourceRefs"]["packPr891"]["head"], PR891_HEAD)
            self.assertEqual(r["formalBindingCount"], 0)
            self.assertEqual(r["expectedReadbackVerdict"]["formalBindingCount"], 0)
            self.assertEqual(r["expectedReadbackVerdict"]["workflowConclusion"], "success")
            self.assertGreaterEqual(len(r["stopConditions"]), 5)
            self.assertGreaterEqual(len(r["doNotProceedConditions"]), 3)

    def test_05_manifest_digest_governance_and_readme_sync(self):
        actual_sha = hashlib.sha256(CHECKLIST_PATH.read_bytes()).hexdigest()
        self.assertEqual(self.manifest["artifacts"]["checklist100OwnersSha256"], actual_sha)
        self.assertEqual(self.manifest["counts"]["ownerExecutionUnits"], 100)
        self.assertEqual(self.manifest["counts"]["sharedCoveredItems"], 16)
        self.assertEqual(self.manifest["counts"]["totalCoveredItems"], 116)
        self.assertEqual(self.manifest["counts"]["formalBindingCount"], 0)
        self.assertTrue(all(self.manifest["governance"].values()))
        self.assertIn(PR891_HEAD, self.readme)
        self.assertIn("100/100", self.readme)
        self.assertIn("116/116", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
