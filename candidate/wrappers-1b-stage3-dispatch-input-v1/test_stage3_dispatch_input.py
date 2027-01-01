#!/usr/bin/env python3
"""Tests for the stage3 dispatch-input artifact; no dispatch."""
import copy
import importlib.util
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "extract_stage3_dispatch.py"
PACK = HERE / "stage3-dispatch-input.json"
SPEC = importlib.util.spec_from_file_location("stage3_extract", SCRIPT)
extract = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(extract)


class Stage3DispatchInputTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(PACK.read_bytes())
        path = os.environ.get("PGEXTWIN_STAGING_REPO")
        cls.repo = Path(path).resolve() if path else None
        cls.sources = None if cls.repo is None else {
            name: extract.read_pinned(cls.repo, name) for name in extract.SOURCES
        }

    def actual(self):
        if self.sources is None:
            self.skipTest("PGEXTWIN_STAGING_REPO required for pinned Git reproduction")
        s = self.sources
        return s["workflow"], s["registeredWorkflow"], json.loads(s["input"]), s["probe"], json.loads(s["priorDispatchOrder"])

    def test_boundaries_preserved(self):
        p = self.data
        self.assertTrue(p["candidateOnly"])
        for key in ("formalInclusion", "publication", "signature", "addsNewDenominatorsOrGates", "dispatchedByThisPack", "runtimeLicensesMeasuredByThisPack"):
            self.assertFalse(p[key])
        self.assertFalse(p["sourcePr"]["modifiedByThisPr"])
        self.assertEqual(p["existingStageSequence"], ["stage1", "stage2", "stage3"])
        self.assertEqual(p["outputPolicy"]["artifact"], "receipt JSON only")
        self.assertFalse(p["outputPolicy"]["officialInclusion"])

    def test_dispatch_order_and_exact_input_keys(self):
        p = self.data
        order = p["dispatchOrder"]
        self.assertEqual([r["pgMajor"] for r in order], [18, 17, 16, 15])
        self.assertEqual(p["sourcePr"]["headAtExtraction"], "b2a3eab2d91f006e50be65272b6fded13bf47391")
        for r in order:
            pg = r["pgMajor"]
            self.assertEqual(r["workflow"], "wrappers-win32-probe.yml")
            self.assertEqual(r["workflowPath"], ".github/workflows/wrappers-win32-probe.yml")
            self.assertEqual(r["ref"], "candidate/wrappers-1b-staged-measurement-v1")
            self.assertEqual(r["inputs"], {"expected_commit": p["sourcePr"]["headAtExtraction"], "probe_feature": f"stage3-pg{pg}"})
            self.assertEqual(r["expectedArtifact"], f"wrappers-stage3-pg{pg}-receipt")
            self.assertEqual(r["cumulativeFdws"], 18)

    def test_cumulative_scope_and_associations_not_dispatches(self):
        p = self.data
        self.assertEqual(p["stage3Summary"]["totalFdws"], 18)
        self.assertEqual(p["stage3Summary"]["stage2InheritedFdws"], 14)
        self.assertEqual(p["stage3Summary"]["stage3AddedFdws"], 4)
        self.assertEqual(len(set(p["allCumulativeFdws"])), 18)
        added = p["stage3AddedFdws"]
        self.assertEqual([r["fdw"] for r in added], ["s3_fdw", "iceberg_fdw", "duckdb_fdw", "wasm_fdw"])
        self.assertEqual(p["allCumulativeFdws"][-4:], [r["fdw"] for r in added])
        dispatched = {row["inputs"]["probe_feature"] for row in p["dispatchOrder"]}
        associations = {(row["fdw"], pg, feature) for row in added for pg, feature in row["pgMajorToProbeFeature"].items()}
        self.assertEqual(len(dispatched), 4)
        self.assertEqual(len(associations), 16)
        self.assertEqual({feature for _, _, feature in associations}, dispatched)
        self.assertTrue(p["stage3Summary"]["coverageIsNotSeparateDispatch"])
        self.assertEqual(p["stage3Summary"]["actualDispatchRequests"], 4)

    def test_known_definitions_corrected_and_existing_stops_retained(self):
        p = self.data
        k = p["knownGapStatus"]
        self.assertTrue(k["cdlaPermissive20"]["presentInAccept"])
        self.assertTrue(k["apache20WithLlvmException"]["presentInAccept"])
        self.assertTrue(k["duckdbNativeLicenseOriginals"]["inputConnected"])
        self.assertEqual(k["duckdbNativeLicenseOriginals"]["originalInputCount"], 28)
        self.assertEqual(p["knownDefinitionBlockingDefects"], [])
        self.assertIn("license text missing", p["existingStopChecks"]["shared"])
        self.assertIn("DuckDB bundled source archive mismatch", p["existingStopChecks"]["duckdbScope"])
        self.assertIn("ZIP member missing", p["existingStopChecks"]["zipScope"])
        self.assertEqual(p["existingStopChecks"]["failureScope"], "whole cumulative PG frame")

    def test_registered_workflow_inputs_match_despite_blob_difference(self):
        p = self.data
        self.assertTrue(p["workflow"]["registrationExists"])
        self.assertFalse(p["workflow"]["registeredDefaultBranchBlobMatchesCandidate"])
        self.assertEqual(p["workflow"]["inputKeys"], p["workflow"]["registeredDefaultBranchInputKeys"])
        self.assertEqual(p["workflow"]["inputKeys"], ["expected_commit", "probe_feature"])

    def test_pinned_git_cli_byte_reproduction(self):
        self.actual()
        proc = subprocess.run([sys.executable, str(SCRIPT), "--staging-repo", str(self.repo)],
                              check=True, capture_output=True)
        self.assertEqual(proc.stdout, PACK.read_bytes())

    def test_unsupported_selector_and_extra_input_rejected(self):
        workflow, _, _, probe, _ = self.actual()
        rx = re.search(r"\$ProbeFeature -cnotmatch '([^']+)'", probe)[1]
        for unexpected in ("duckdb_fdw", "wasm_fdw", "stage3-pg18-duckdb", "stage3-pg19", "stage3-pg14"):
            self.assertIsNone(re.fullmatch(rx, unexpected))
        bad = workflow.replace("permissions:\n", "      fdw:\n        required: true\n        type: string\npermissions:\n", 1)
        with self.assertRaisesRegex(ValueError, "keys differ"):
            extract.workflow_inputs(bad)

    def test_missing_licenses_mark_blocking_not_pass(self):
        w, r, c, p, prior = self.actual()
        # Synthetic negative test only; pinned source objects are not modified.
        bad = p.replace("'CDLA-Permissive-2.0',", "").replace("'Apache-2.0 WITH LLVM-exception',", "")
        incomplete = copy.deepcopy(c)
        incomplete["duckdbNativeLicenses"]["originals"].pop()
        result = extract.derive_pack(w, r, incomplete, bad, prior)
        self.assertEqual(set(result["knownDefinitionBlockingDefects"]),
                         {"cdlaPermissive20", "apache20WithLlvmException", "duckdbNativeLicenseOriginals"})
        self.assertFalse(result["runtimeLicensesMeasuredByThisPack"])

    def test_scope_drift_does_not_emit_pack(self):
        w, r, c, p, prior = self.actual()
        c["stages"]["stage3"]["fdws"].pop()
        with self.assertRaisesRegex(ValueError, "stage counts differ"):
            extract.derive_pack(w, r, c, p, prior)


if __name__ == "__main__":
    unittest.main()
