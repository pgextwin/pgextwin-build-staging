"""Offline consistency tests for the G1 latest exact target input.

Uses the bound, unmodified #1583 snapshot and comparator in the sibling directory.
The planned identity mapping is synthetic and is never applied to GitHub.
"""
import copy
import hashlib
import importlib.util
import json
import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
INPUT = HERE / "g1-exact-target-latest.json"

def read_input():
    return json.loads(INPUT.read_text(encoding="utf-8"))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load_bound_baseline(data):
    path = ROOT / data["rollbackSnapshotBinding"]["snapshotPath"]
    return json.loads(path.read_text(encoding="utf-8"))

def load_comparator(data):
    path = ROOT / data["rollbackSnapshotBinding"]["comparatorPath"]
    spec = importlib.util.spec_from_file_location("bound_readonly_rollback", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def lookup(rows, key):
    return {row[key]: row for row in rows}

class ExactTargetTests(unittest.TestCase):
    def setUp(self):
        self.data = read_input()
        self.targets = self.data["currentExactFourTargets"]
        self.archive = self.data["archiveProtection"]

    def test_bound_snapshot_and_comparator_exact_bytes(self):
        b = self.data["rollbackSnapshotBinding"]
        self.assertEqual(b["pr"],1583)
        self.assertEqual(b["head"],"2229588bab4eae9d791936336cfe120bec1c77c4")
        self.assertEqual(digest(ROOT / b["snapshotPath"]),b["snapshotSHA256"])
        self.assertEqual(digest(ROOT / b["comparatorPath"]),b["comparatorSHA256"])
        self.assertFalse(b["physicalRollbackPerformed"])

    def test_four_exact_identities_and_current_names(self):
        by_id = {x["current"]["repositoryId"]:x for x in self.targets}
        expected = {
            1405931353:("legacy_build","pgextwin/build"),
            1512723678:("clean_build","pgextwin/build-clean-candidate"),
            1405939279:("legacy_catalog","pgextwin/catalog"),
            1512723737:("clean_catalog","pgextwin/catalog-clean-candidate"),
        }
        self.assertEqual(len(self.targets),4)
        self.assertEqual(set(by_id),set(expected))
        for i,(role,name) in expected.items():
            row=by_id[i]
            self.assertEqual(row["role"],role)
            current=row["current"]
            self.assertEqual(current["fullName"],name)
            self.assertEqual(current["visibility"],"public")
            self.assertFalse(current["archived"])
            self.assertFalse(current["private"])
            self.assertEqual(current["defaultBranch"],"main")
            self.assertRegex(current["defaultBranchHead"],r"^[0-9a-f]{40}$")
            self.assertEqual(row["observedHttp"]["repo"],200)
            self.assertEqual(row["observedHttp"]["main"],200)

    def test_current_public_fields_match_bound_rollback_snapshot(self):
        baseline=lookup(load_bound_baseline(self.data)["repositories"],"repository_id")
        names={"full_name":"fullName","visibility":"visibility","default_branch":"defaultBranch",
               "default_branch_head":"defaultBranchHead","main_protected":"mainProtected",
               "has_pages":"hasPages","has_discussions":"hasDiscussions","has_wiki":"hasWiki",
               "homepage":"homepage","topics":"topics","description":"description"}
        for row in self.targets:
            current=row["current"]
            snapshot=baseline[current["repositoryId"]]
            self.assertEqual(snapshot["role"],row["role"])
            for field,key in names.items():
                self.assertEqual(snapshot["fields"][field]["status"],"known")
                self.assertEqual(snapshot["fields"][field]["value"],current[key])
            self.assertEqual(row["rollbackBinding"]["publicFieldComparisonsToSnapshot"],{"matched":11,"differing":0})

    def test_archive_27_observed_and_no_overlap(self):
        s=self.archive["observedPublicArchiveSearch"]
        self.assertEqual(s["http"],200)
        self.assertEqual(s["totalCount"],27)
        self.assertFalse(s["incompleteResults"])
        self.assertEqual(s["rowsReturned"],27)
        self.assertEqual(self.archive["expectedExistingCount"],27)
        self.assertEqual(self.archive["observedIdentityCount"],27)
        self.assertEqual(self.archive["unidentifiedExpectedIds"],0)
        self.assertEqual(len(self.archive["rows"]),27)
        ids={x["repositoryId"] for x in self.archive["rows"]}
        names={x["currentName"] for x in self.archive["rows"]}
        self.assertEqual(len(ids),27)
        self.assertEqual(len(names),27)
        self.assertFalse(ids & {x["current"]["repositoryId"] for x in self.targets})
        self.assertFalse(names & {x["current"]["fullName"] for x in self.targets})
        self.assertTrue(all(x["currentArchived"] and x["currentVisibility"]=="public" for x in self.archive["rows"]))
        self.assertTrue(all(x["currentName"].startswith("pgextwin/") for x in self.archive["rows"]))

    def test_archive_outside_phase_b_and_separate_decision_unmade(self):
        for row in self.archive["rows"]:
            self.assertEqual(row["phaseBDisposition"],"excluded_from_phase_b_mutations")
            self.assertEqual(row["duringPhaseBConditionalName"],row["currentName"])
            self.assertEqual(row["duringPhaseBConditionalVisibility"],row["currentVisibility"])
            self.assertTrue(row["duringPhaseBArchivedRetained"])
            self.assertIsNone(row["mutationOrder"])
            self.assertIsNone(row["separateLaterArchiveAction"])
            self.assertFalse(row["actualOperation"])

    def test_conditioned_target_names_and_visibility_unique(self):
        expected={1405931353:("pgextwin/build-dev","private","B-2"),
                  1512723678:("pgextwin/build","public","B-3"),
                  1405939279:("pgextwin/catalog-dev","private","C-2"),
                  1512723737:("pgextwin/catalog","public","C-3")}
        planned_names=set()
        for row in self.targets:
            t=row["conditionalPhaseBTarget"]
            self.assertEqual((t["fullName"],t["visibility"],t["actionReference"]),expected[row["current"]["repositoryId"]])
            self.assertTrue(t["identityUnchanged"])
            self.assertIsNone(t["ownerG1Selection"])
            self.assertFalse(t["executed"])
            planned_names.add(t["fullName"])
        self.assertEqual(len(planned_names),4)
        self.assertFalse(planned_names & {r["currentName"] for r in self.archive["rows"]})

    def test_existing_step_order_and_mutation_references(self):
        order=self.data["conditionalExistingOrder"]
        lines=order["lines"]
        self.assertEqual([x["id"] for x in lines],["BUILD_LINE","CATALOG_LINE"])
        self.assertEqual([x["order"] for x in lines],[1,2])
        self.assertEqual(lines[0]["phaseBStepIds"],[f"B-{i}" for i in range(1,8)])
        self.assertEqual(lines[1]["phaseBStepIds"],[f"C-{i}" for i in range(1,9)])
        self.assertEqual(lines[0]["rollbackStepIds"],[f"BR-{i}" for i in range(1,6)])
        self.assertEqual(lines[1]["rollbackStepIds"],[f"CR-{i}" for i in range(1,7)])
        self.assertEqual([x["reference"] for x in order["mutationActionReferences"]],["B-2","B-3","C-2","C-3"])
        self.assertEqual([x["repositoryId"] for x in order["mutationActionReferences"]],[1405931353,1512723678,1405939279,1512723737])
        self.assertTrue(all(not l["actualExecuted"] for l in lines))
        self.assertIsNone(order["namespaceAvailabilityAfterRename"])

    def test_bound_rollback_restores_observed_pre_cutover_identities_in_dry_run(self):
        baseline=load_bound_baseline(self.data)
        synthetic=copy.deepcopy(baseline)
        rows=lookup(synthetic["repositories"],"repository_id")
        for target in self.targets:
            rid=target["current"]["repositoryId"]
            plan=target["conditionalPhaseBTarget"]
            rows[rid]["fields"]["full_name"]={"status":"known","value":plan["fullName"],"source":"fixture"}
            rows[rid]["fields"]["visibility"]={"status":"known","value":plan["visibility"],"source":"fixture"}
        comparator=load_comparator(self.data)
        diff=comparator.compare(baseline,synthetic)
        self.assertEqual(diff["counts"]["different"],6)
        self.assertFalse(diff["settingsChanged"])
        self.assertFalse(diff["actualRollbackPerformed"])
        self.assertIsNone(diff["actualFinalRollbackVerdict"])
        by_id={x["current"]["repositoryId"]: x for x in self.targets}
        for r in diff["observedDifferencesForOwnerReview"]:
            target=by_id[r["repository_id"]]
            self.assertIn(r["field"],{"full_name","visibility"})
            expect=target["current"]["fullName"] if r["field"]=="full_name" else target["current"]["visibility"]
            self.assertEqual(r["baseline"]["value"],expect)
            self.assertIn(target["rollbackBinding"]["identityRestoreStep"],r["existingRunbookStepRefs"])
            self.assertIn(target["rollbackBinding"]["readbackStep"],r["existingRunbookStepRefs"])

    def test_candidate_draft_heads_not_owner_approved(self):
        for draft in self.data["observedCandidateDrafts"]:
            self.assertTrue(draft["draft"] and draft["open"])
            self.assertFalse(draft["merged"])
            self.assertRegex(draft["head"],r"^[0-9a-f]{40}$")
            self.assertIsNone(draft["ownerApprovedFinalHead"])
        self.assertEqual(len(self.data["observedCandidateDrafts"]),3)

    def test_no_actual_execution_or_new_approval(self):
        l=self.data["latestPreparation"]
        self.assertEqual(l["g1Actual"],"0/1")
        self.assertEqual(l["phaseBActual"],"0/2")
        self.assertEqual(l["actualRepositoryOperations"],0)
        self.assertIsNone(self.data["existingDecision"]["currentOwnerSelection"])
        self.assertFalse(self.data["conditionalExistingOrder"]["actualExecution"])
        self.assertTrue(all(self.data["governance"].values()))

if __name__=="__main__":
    unittest.main()
