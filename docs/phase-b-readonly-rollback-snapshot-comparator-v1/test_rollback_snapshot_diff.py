"""Offline tests for the read-only Phase B rollback snapshot comparator."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import rollback_snapshot_diff as rollback

HERE = Path(__file__).resolve().parent
BASELINE = HERE / "current-public-snapshot.json"

def baseline():
    return json.loads(BASELINE.read_text(encoding="utf-8"))

def repo(snapshot, rid):
    return next(x for x in snapshot["repositories"] if x["repository_id"] == rid)

def set_known(snapshot, rid, field, value):
    repo(snapshot, rid)["fields"][field] = {"status": "known", "value": value, "source": "fixture"}

def hypothetical():
    """Synthetic changes ONLY. Does not represent a completed cutover."""
    s = baseline()
    set_known(s, 1405931353, "full_name", "pgextwin/build-dev")
    set_known(s, 1405931353, "visibility", "private")
    set_known(s, 1405939279, "full_name", "pgextwin/catalog-dev")
    set_known(s, 1405939279, "visibility", "private")
    set_known(s, 1512723678, "full_name", "pgextwin/build")
    set_known(s, 1512723737, "full_name", "pgextwin/catalog")
    set_known(s, 1512723678, "main_protected", True)
    set_known(s, 1512723737, "main_protected", True)
    set_known(s, 1512723737, "has_pages", True)
    set_known(s, 1512723737, "has_discussions", True)
    set_known(s, 1405939279, "has_pages", False)
    for field in ("pages_build_type", "pages_url"):
        repo(s, 1405939279)["fields"][field] = {"status": "not_applicable", "value": None, "source": "fixture"}
    set_known(s, 1512723737, "homepage", "https://pgextwin.github.io/catalog/")
    set_known(s, 1512723737, "default_branch_head", "1" * 40)
    return s

def row(result, rid, field):
    return next(f for r in result["repositories"] if r["repository_id"] == rid
                for f in r["fieldComparisons"] if f["field"] == field)

class RollbackDryRunTests(unittest.TestCase):
    def test_current_snapshot_same_known_values_only(self):
        b = baseline()
        d = rollback.compare(b, b)
        self.assertEqual(d["counts"], {"match": 68, "different": 0,
                          "unknown_baseline": 31, "unknown_observation": 0,
                          "not_applicable_baseline": 29})
        self.assertEqual(d["observedDifferencesForOwnerReview"], [])
        self.assertFalse(d["actualRollbackPerformed"])
        self.assertFalse(d["settingsChanged"])
        self.assertIsNone(d["actualFinalRollbackVerdict"])

    def test_hypothetical_phase_b_changes_and_immutable_identity(self):
        b = baseline()
        s = hypothetical()
        d = rollback.compare(b, s)
        self.assertEqual(d["counts"]["different"], 15)
        self.assertEqual(len(d["observedDifferencesForOwnerReview"]), 15)
        self.assertEqual(row(d, 1405931353, "full_name")["baseline"]["value"], "pgextwin/build")
        self.assertEqual(row(d, 1512723678, "full_name")["baseline"]["value"], "pgextwin/build-clean-candidate")
        self.assertEqual(row(d, 1512723737, "homepage")["comparison"], "different")
        self.assertIsNone(row(d, 1512723737, "homepage")["baseline"]["value"])
        self.assertEqual(row(d, 1405939279, "pages_url")["comparison"], "different")
        self.assertEqual(row(d, 1405939279, "pages_url")["observed"]["status"], "not_applicable")
        self.assertEqual(row(d, 1512723737, "default_branch_head")["existingRunbookStepRefs"], ["CR-6"])
        self.assertFalse(d["executionAuthorized"])
        self.assertEqual(d["existingRunbookStepOrder"]["catalog"], ["CR-1","CR-2","CR-3","CR-4","CR-5","CR-6"])

    def test_unknown_baseline_review_count_not_invented(self):
        b = baseline()
        s = copy.deepcopy(b)
        set_known(s, 1405931353, "required_review_count", 2)
        d = rollback.compare(b, s)
        self.assertEqual(row(d, 1405931353, "required_review_count")["comparison"], "unknown_baseline")
        self.assertEqual(d["counts"]["different"], 0)

    def test_missing_private_repository_not_guessed(self):
        b = baseline()
        s = copy.deepcopy(b)
        s["repositories"] = [x for x in s["repositories"] if x["repository_id"] != 1405931353]
        d = rollback.compare(b, s)
        self.assertEqual(d["counts"]["unknown_observation"], 18)
        self.assertEqual(d["counts"]["different"], 0)
        self.assertEqual(row(d, 1405931353, "full_name")["observed"]["source"], "repository_not_observed")

    def test_explicit_null_and_unknown_distinct(self):
        b = baseline()
        s = copy.deepcopy(b)
        repo(s, 1512723678)["fields"]["homepage"] = {"status":"unknown","value":None,"source":"fixture"}
        d = rollback.compare(b, s)
        self.assertEqual(row(d, 1512723678, "homepage")["comparison"], "unknown_observation")
        self.assertEqual(d["counts"]["unknown_observation"], 1)

    def test_topics_set_order_is_not_difference(self):
        b = baseline()
        s = copy.deepcopy(b)
        v = repo(s, 1405931353)["fields"]["topics"]["value"]
        v.reverse()
        self.assertEqual(rollback.compare(b,s)["counts"]["different"], 0)

    def test_out_of_scope_duplicate_and_role_errors(self):
        b = baseline()
        s = copy.deepcopy(b)
        s["repositories"].append(copy.deepcopy(s["repositories"][0]))
        with self.assertRaises(ValueError): rollback.compare(b,s)
        s = copy.deepcopy(b)
        s["repositories"][0]["repository_id"] = 999
        with self.assertRaises(ValueError): rollback.compare(b,s)
        s = copy.deepcopy(b)
        s["repositories"][0]["role"] = "wrong"
        with self.assertRaises(ValueError): rollback.compare(b,s)

    def test_invalid_snapshot_or_value_rejected_without_output(self):
        b = baseline()
        s = copy.deepcopy(b)
        repo(s, 1405931353)["fields"]["required_review_count"]["value"] = 1
        with self.assertRaises(ValueError): rollback.compare(b,s)
        s = copy.deepcopy(b)
        repo(s, 1405931353)["fields"]["unmapped_field"] = {"status":"known","value":"fixture","source":"fixture"}
        with self.assertRaises(ValueError): rollback.compare(b,s)

    def test_no_input_mutation(self):
        b, s = baseline(), hypothetical()
        before, after = copy.deepcopy(b), copy.deepcopy(s)
        rollback.compare(b,s)
        self.assertEqual(b,before)
        self.assertEqual(s,after)

    def test_cli_hypothetical_read_only(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "hypothetical.json"
            f.write_text(json.dumps(hypothetical()),encoding="utf-8")
            pre = BASELINE.read_bytes(), f.read_bytes()
            p = subprocess.run([sys.executable, str(HERE / "rollback_snapshot_diff.py"),
                                "--baseline",str(BASELINE),"--observed",str(f)],
                               check=True,capture_output=True,text=True)
            result = json.loads(p.stdout)
            self.assertEqual(result["counts"]["different"],15)
            self.assertEqual(pre,(BASELINE.read_bytes(),f.read_bytes()))
            self.assertFalse(result["actualRollbackPerformed"])

    def test_cli_has_no_apply_mode(self):
        p = subprocess.run([sys.executable,str(HERE / "rollback_snapshot_diff.py"),"--apply"],
                           capture_output=True,text=True)
        self.assertNotEqual(p.returncode,0)
        self.assertEqual(p.stdout, "")

if __name__ == "__main__":
    unittest.main()
