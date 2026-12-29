#!/usr/bin/env python3
import argparse
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('rebuild',HERE/'prepare-rebuild-input.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def suite(build):
    class Check(unittest.TestCase):
        def test_actual_fixed_tree_and_four_dispatch_inputs(self):
            r=m.prepare(build,m.INPUT['observedRefTargets'])
            self.assertFalse(r['publicationTagMatchesCandidate'])
            self.assertFalse(r['dispatchPerformed'])
            self.assertEqual([x['inputs']['pg_majors'] for x in r['dispatchInputs']],['15','16','17','18'])
            self.assertTrue(all(x['ref']=='vectorscale/v0.9.1-windows.1' and x['expectedCheckoutCommit']==m.INPUT['candidateBuildCommit'] for x in r['dispatchInputs']))
        def test_future_ref_shape_fixture_does_not_authorize(self):
            refs=dict(m.INPUT['observedRefTargets'])
            refs[m.INPUT['publicationTagRef']]=m.INPUT['candidateBuildCommit']
            r=m.prepare(build,refs)
            self.assertTrue(r['publicationTagMatchesCandidate'])
            self.assertFalse(r['ownerExplicitTagMutationApprovalSupplied'])
            self.assertFalse(r['candidateCommitFinalized'])
            self.assertFalse(r['dispatchPerformed'])
        def test_immutable_environment_patch_applies_and_reverses(self):
            old=m.INPUT['correctionHistory'][0]['commit']
            path='scripts/pgrx-build.ps1'
            patch=HERE/m.INPUT['pgrxEnvironmentPatch']['path']
            with tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp);(p/'scripts').mkdir()
                f=p/path
                f.write_bytes(m.blob(build,old,path))
                subprocess.run(['git','apply','--check',str(patch)],cwd=p,check=True)
                subprocess.run(['git','apply',str(patch)],cwd=p,check=True)
                self.assertEqual(f.read_bytes(),m.blob(build,m.INPUT['candidateBuildCommit'],path))
                subprocess.run(['git','apply','--reverse','--check',str(patch)],cwd=p,check=True)
                subprocess.run(['git','apply','--reverse',str(patch)],cwd=p,check=True)
                self.assertEqual(f.read_bytes(),m.blob(build,old,path))
        def test_existing_run_states_remain_historical(self):
            r=m.INPUT['correctionHistory']
            self.assertEqual([x['runId'] for x in r],[52473035290,52474625391,52475669122])
            self.assertEqual([x['conclusion'] for x in r],['failure','failure',None])
            self.assertFalse(r[-1]['formalProductionCounted'])
        def test_ref_parser_rejects_duplicate(self):
            with self.assertRaises(ValueError):
                m.read_refs('a\trefs/tags/x\nb\trefs/tags/x')
    return unittest.defaultTestLoader.loadTestsFromTestCase(Check)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--build-root',type=Path,required=True)
    result=unittest.TextTestRunner(verbosity=2).run(suite(p.parse_args().build_root.resolve()))
    raise SystemExit(not result.wasSuccessful())
