"""Offline tests of the narrow archive27 pushed_at source join."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import archive27_pushed_at_join as d

class Archive27PushTests(unittest.TestCase):
    def setUp(self):
        self.base=d.load_pinned(d.BASE,d.BASE_SHA)
        self.observation=d.load_pinned(d.INPUT,d.INPUT_SHA)
        self.previous=d.previous_archive.load()

    def join(self):return d.join(self.base,self.observation,self.previous)

    def test_all_supplied_exact_timestamps_join_by_immutable_id(self):
        joined=self.join()["archive27"]
        actual={r["repositoryId"]:r["pushed_at"] for r in joined["rows"]}
        expected={r["repositoryId"]:r["pushed_at"] for r in self.observation["rows"]}
        self.assertEqual(len(actual),27)
        self.assertEqual(actual,expected)
        self.assertEqual(joined["pushedAtReadback"]["exactIdentityAndUtcTimestampMatches"],27)
        self.assertEqual(actual[1462184350],"2026-12-06T07:00:09Z")
        self.assertEqual(actual[1405940793],"2026-12-07T05:35:45Z")

    def test_exact_delta_no_existing_plan_policy_or_values_changed(self):
        base=copy.deepcopy(self.base);observation=copy.deepcopy(self.observation)
        actual=self.join()
        joined=copy.deepcopy(actual)
        self.assertTrue(joined["archive27"].pop("pushedAtReadback")["timestampIsNotMutationOrder"])
        for row in joined["archive27"]["rows"]:row.pop("pushed_at")
        self.assertEqual(joined,base)
        self.assertEqual(self.base,base)
        self.assertEqual(self.observation,observation)
        self.assertEqual(actual["g1ActualOwnerConfirmation"],"0/1")
        self.assertEqual(actual["phaseBActualCutover"],"0/2")
        self.assertEqual(len(actual["existingPlannerUnsupplied"]),17)

    def test_actual_provenance_not_independent_or_invented_observation_time(self):
        p=self.join()["archive27"]["pushedAtReadback"]
        self.assertEqual(p["source"],"Muse_supplied_gh_readback")
        self.assertFalse(p["independentlyRetrievedByDot"])
        self.assertIsNone(p["observedAtJst"])
        self.assertEqual(p["inputSHA256"],d.INPUT_SHA)

    def test_missing_extra_duplicate_rejected(self):
        original=self.observation
        for mode in ("missing","extra","duplicate"):
            with self.subTest(mode=mode):
                self.observation=copy.deepcopy(original)
                rows=self.observation["rows"]
                if mode=="missing":rows.pop()
                elif mode=="duplicate":rows.append(copy.deepcopy(rows[0]))
                else:rows.append({**rows[0],"repositoryId":1,"fullName":"pgextwin/fixture"})
                with self.assertRaises(ValueError):self.join()
        self.observation=original

    def test_id_name_visibility_archive_state_mismatch_rejected(self):
        original=self.observation
        for k,v in (("repositoryId",1405931353),("fullName","pgextwin/fixture"),
                   ("visibility","private"),("archived",False)):
            with self.subTest(field=k):
                self.observation=copy.deepcopy(original)
                self.observation["rows"][0][k]=v
                with self.assertRaises(ValueError):self.join()
        self.observation=original

    def test_invalid_or_non_utc_pushed_at_rejected(self):
        original=self.observation
        for value in (None,"2026-12-06","2026-12-06T07:21:41+00:00","2026-02-30T07:21:41Z","2026-12-06T25:21:41Z"):
            with self.subTest(value=value):
                self.observation=copy.deepcopy(original);self.observation["rows"][0]["pushed_at"]=value
                with self.assertRaises(ValueError):self.join()
        self.observation=original

    def test_four_id_mutation_scope_disjoint_and_no_archive_approval(self):
        x=self.join();archive=x["archive27"]
        four={r["repositoryId"] for l in x["lines"] for r in l["targets"]}
        self.assertEqual(len(four),4)
        self.assertFalse(four & {r["repositoryId"] for r in archive["rows"]})
        self.assertEqual(archive["conditionalLaterArchiveHandling"],self.base["archive27"]["conditionalLaterArchiveHandling"])
        self.assertTrue(all(not r["actualOperation"] for r in archive["rows"]))
        self.assertIsNone(archive["laterDecision"])

    def test_existing_policy_change_rejected(self):
        self.base["archive27"]["conditionalLaterArchiveHandling"]["actualPrivateAuthorization"]=True
        with self.assertRaises(ValueError):self.join()

    def test_pinned_bytes_reject_mutation(self):
        with tempfile.TemporaryDirectory() as td:
            file=Path(td)/"fixture.json"
            file.write_bytes(d.INPUT.read_bytes()+b" ")
            with self.assertRaises(ValueError):d.load_pinned(file,d.INPUT_SHA)

    def test_cli_returns_deterministic_existing_input_plus_timestamps(self):
        p=subprocess.run([sys.executable,"-B",str(d.HERE/"archive27_pushed_at_join.py")],
                         capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(p.stdout),self.join())

if __name__=="__main__":unittest.main()
