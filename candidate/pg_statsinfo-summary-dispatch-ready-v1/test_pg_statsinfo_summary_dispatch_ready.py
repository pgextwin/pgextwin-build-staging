import json
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "PG-STATSINFO-SUMMARY-DISPATCH-READY.md"
JSON_PATH = BASE_DIR / "pg-statsinfo-summary-dispatch-ready.json"

FORBIDDEN_TOKENS = [
    "hold" + "48",
    "private" + "-prep",
    "private" + "_prep",
    "/working" + "_dir/",
    "T" + "BD",
    "[In" + "sert",
    "\ufffd",
]


class TestPgStatsinfoSummaryDispatchReady(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_progress_reconciled_prs_and_safety_guards(self):
        prog = self.data["progress"]
        self.assertEqual(prog["summaryDispatchReadyBefore"], "0/1")
        self.assertEqual(prog["summaryDispatchReadyAfter"], "1/1")
        self.assertEqual(prog["formalPortingNumeratorUnchanged"], "0/1")

        prs = self.data["reconciledPrs"]
        self.assertEqual(prs["standaloneSummaryProbe"]["number"], 1790)
        self.assertEqual(prs["centralBuildContract"]["number"], 1858)
        self.assertEqual(prs["monitoringCatalogInstallContract"]["number"], 1857)
        self.assertEqual(prs["formalInclusionDispatchInput"]["number"], 1865)

        guards = self.data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertTrue(guards["publicSafeOnly"])
        for false_key in ("dispatched", "merged", "published", "formallyIncluded", "signed", "upstreamSent"):
            self.assertFalse(guards[false_key], f"safetyGuards.{false_key} must be False")
        self.assertFalse(guards["sharedScriptsModified"])
        self.assertFalse(guards["formalExtensionsDirModified"])

    def test_dispatch_routes_and_startup_wait_guard(self):
        routes = self.data["dispatchRoutes"]
        self.assertEqual(routes["registeredWorkflowPath"], ".github/workflows/statsinfo-win32-probe.yml")
        self.assertEqual(routes["registeredWorkflowId"], 471537055)

        for route_key in ("primaryCentralPg18", "secondaryStandalonePg18"):
            route = routes[route_key]
            self.assertEqual(route["inputs"]["pg_major"], "18")
            self.assertRegex(route["inputs"]["expected_commit"], r"^[0-9a-f]{40}$")
            self.assertTrue(route["receiptOnlyUpload"])
            self.assertTrue(route["singleFrameOnly"])

        guard = self.data["startupWaitCancellationGuard"]
        self.assertEqual(guard["priorIncidentRun"], 52333575145)
        self.assertEqual(guard["captureMode"], "scratch-file-only-no-pipe")
        self.assertGreater(guard["pgCtlStartOuterTimeoutSec"], guard["pgCtlStartWaitSec"])
        self.assertGreater(guard["pgCtlStopOuterTimeoutSec"], guard["pgCtlStopWaitSec"])
        self.assertTrue(guard["explicitPostgresRoleLoopbackBinding"])

        summary = self.data["summaryVerificationContract"]
        self.assertEqual(summary["reporterFlag"], "-r Summary")
        self.assertEqual(summary["expectedSummaryFieldsMatched"], 10)
        self.assertEqual(summary["expectedListRowsMatched"], 2)
        self.assertTrue(summary["cleanupRequired"])
        self.assertGreaterEqual(len(self.data["unverifiedItems"]), 4)
        self.assertEqual(self.data["progress"]["catalogCliDispatchReadyCheckBefore"], "0/1")
        self.assertEqual(self.data["progress"]["catalogCliDispatchReadyCheckAfter"], "1/1")
        self.assertEqual(self.data["reconciledPrs"]["consolidatedDecisionInput"]["number"], 1889)
        self.assertEqual(summary["snapshotLabels"], ["pgextwin-summary-begin", "pgextwin-summary-end"])
        self.assertEqual(len(summary["expectedSummaryFieldLabels"]), 10)
        self.assertEqual(summary["packageMemberCountExpected"], 6)
        self.assertEqual(len(summary["failureTriagePhases"]), 10)
        for label in summary["expectedSummaryFieldLabels"]:
            self.assertIn(label, self.md_text, f"Missing Summary field label in MD: {label}")
        for token in ("pgextwin-summary-begin", "pgextwin-summary-end", "statsrepo.get_summary", "DAEMON_DIAGNOSTIC", "8f8ded772ae8f0aaf30c29e12b25c02afbedde15"):
            self.assertIn(token, self.md_text, f"Missing required detail in MD: {token}")

    def test_non_pipe_scratch_capture_does_not_block_on_detached_child(self):
        # Behavioral regression test for Run 52333575145 startup-wait hang:
        # Parent spawns a short-lived background child inheriting stdout/stderr, then exits immediately.
        # Capturing to ordinary scratch files (not PIPE) must return immediately without waiting for child exit.
        parent_code = (
            "import subprocess, sys; "
            "p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(2.5)']); "
            "print('parent-ready', flush=True)"
        )
        with tempfile.TemporaryDirectory() as tmp:
            out_path = pathlib.Path(tmp) / "start.out"
            err_path = pathlib.Path(tmp) / "start.err"
            t0 = time.monotonic()
            with out_path.open("wb") as fout, err_path.open("wb") as ferr:
                proc = subprocess.run(
                    [sys.executable, "-c", parent_code],
                    stdout=fout,
                    stderr=ferr,
                    timeout=10,
                    check=False,
                )
            elapsed = time.monotonic() - t0
            self.assertEqual(proc.returncode, 0)
            self.assertLess(elapsed, 1.5, f"Scratch-file capture unexpectedly waited for detached child ({elapsed:.2f}s)")
            self.assertIn("parent-ready", out_path.read_text(encoding="utf-8"))

    def test_public_safety_and_no_mojibake(self):
        for path in (MD_PATH, JSON_PATH):
            content = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} found in {path}")


if __name__ == "__main__":
    unittest.main()
