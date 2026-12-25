"""Offline synthetic review-metadata contract tests; no artifact or database access."""
import runpy
from pathlib import Path
import unittest

f = runpy.run_path(str(Path(__file__).with_name("classify.py")), run_name="metadata_test")
classify = f["classify"]
CASES = f["CASES"]
OLD = f["OLD_KIND"]


def good():
    return {
        "identity": {"exactRunHeadArtifactVerified": True},
        "approval": {"actualRecordRehashMatches": True},
        "fixedRegress": {"declared": 10, "matched": 10, "exit": 0, "launchCount": 1,
                         "actualRan": True, "fixedPassed": True},
        "cleanup": {k: True for k in ("stage1CleanStop", "allCaseCleanupVerified", "cleanupSafe",
                                     "workspaceRemoved", "taskRemoved", "egressRulesRemoved")},
        "supply": {"actualInstalledPackageBindingVerified": True, "kind": OLD},
        "cases": {k: {"category": "PASS", "startedAndCompletedVerified": True,
                      "evidenceSufficient": True, "cleanupVerified": True} for k in CASES},
        "reportedStatus": "PASS_HARNESS_BASELINE_V1_NOT_TARGET_PATCH",
    }


class TestReceiptReview(unittest.TestCase):
    def status(self, m, want):
        r = classify(m)
        self.assertEqual(r["classification"], want)
        self.assertIs(r["certifiesTarget"], False)
        self.assertEqual(r["diagnosticSlotsAccepted"], 0)
        self.assertEqual(r["formalBindingCount"], 0)

    def test_positive_baseline_never_target(self):
        self.status(good(), "BASELINE_BEHAVIOR_CONFIRMED_NOT_TARGET")

    def test_controlled_mismatch_old_unconditional_pass_label(self):
        m = good()
        m["cases"][CASES[0]]["category"] = "BEHAVIOR_MISMATCH"
        self.status(m, "BASELINE_BEHAVIOR_MISMATCH_OBSERVED_NOT_TARGET")

    def test_incomplete_runner_status_not_overwritten(self):
        m = good()
        m["reportedStatus"] = "SUITE_INCOMPLETE"
        self.status(m, "HOLD_RUNNER_STATUS_UNRESOLVED")

    def test_timeout_not_behavior_mismatch(self):
        m = good()
        m["cases"][CASES[1]]["category"] = "TIMEOUT"
        self.status(m, "HOLD_BASELINE_INFRASTRUCTURE_OR_TIMEOUT")

    def test_ordinary_infrastructure_failure_not_negative(self):
        m = good()
        m["cases"][CASES[1]]["category"] = "INFRASTRUCTURE_FAILURE"
        self.status(m, "HOLD_BASELINE_INFRASTRUCTURE_OR_TIMEOUT")

    def test_cleanup_stage1_alone_not_enough(self):
        m = good()
        del m["cleanup"]["workspaceRemoved"]
        self.status(m, "HOLD_BASELINE_EVIDENCE_INCOMPLETE")

    def test_clean_process_without_actual_case_not_enough(self):
        m = good()
        m["cases"][CASES[2]]["startedAndCompletedVerified"] = False
        self.status(m, "HOLD_BASELINE_EVIDENCE_INCOMPLETE")

    def test_unknown_case_not_manufactured(self):
        m = good()
        del m["cases"][CASES[3]]
        self.status(m, "HOLD_BASELINE_EVIDENCE_INCOMPLETE")

    def test_case_cleanup_false(self):
        m = good()
        m["cases"][CASES[4]]["cleanupVerified"] = False
        self.status(m, "HOLD_BASELINE_EVIDENCE_INCOMPLETE")

    def test_no_string_truth(self):
        m = good()
        m["cleanup"]["taskRemoved"] = "true"
        self.status(m, "HOLD_BASELINE_EVIDENCE_INCOMPLETE")

    def test_no_bool_for_integer(self):
        m = good()
        m["fixedRegress"]["launchCount"] = True
        self.status(m, "HOLD_BASELINE_EVIDENCE_INCOMPLETE")

    def test_approval_rehash_missing(self):
        m = good()
        m["approval"] = {}
        self.status(m, "HOLD_BASELINE_APPROVAL_REHASH_PENDING")

    def test_new_target_not_baseline(self):
        m = good()
        m["supply"]["kind"] = "TARGET_V3"
        self.status(m, "HOLD_BASELINE_EVIDENCE_INCOMPLETE")

    def test_run_identity_unknown(self):
        m = good()
        m["identity"] = {}
        self.status(m, "HOLD_BASELINE_EVIDENCE_INCOMPLETE")

    def test_receipt_summary_as_currently_supplied(self):
        m = {"fixedRegress": {"matched": 10}, "cleanup": {"cleanupSafe": True},
             "reportedStatus": "SUITE_INCOMPLETE",
             "identity": {"exactRunHeadArtifactVerified": True}}
        self.status(m, "HOLD_BASELINE_EVIDENCE_INCOMPLETE")

    def test_core_failed_label_without_case_mismatch_is_contradictory(self):
        m = good()
        m["reportedStatus"] = "CANARY_CORE_FAILED"
        self.status(m, "HOLD_BASELINE_STATUS_CONTRADICTION")

    def test_core_failed_label_even_with_mismatch_is_contradictory_for_old_supply(self):
        m = good()
        m["reportedStatus"] = "CANARY_CORE_FAILED"
        m["cases"][CASES[0]]["category"] = "BEHAVIOR_MISMATCH"
        self.status(m, "HOLD_BASELINE_STATUS_CONTRADICTION")

    def test_raw_strings_never_output(self):
        m = good()
        m["unexpected"] = "DO_NOT_EMIT"
        m["cases"][CASES[0]]["category"] = {"raw": "DO_NOT_EMIT"}
        r = classify(m)
        self.assertNotIn("DO_NOT_EMIT", str(r))
        self.assertEqual(r["diagnosticSlotsAccepted"], 0)


if __name__ == "__main__":
    unittest.main()
