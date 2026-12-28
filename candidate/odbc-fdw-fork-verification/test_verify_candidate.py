#!/usr/bin/env python3
"""Regression suite against the ten original Actions artifact ZIPs (no originals retained)."""
import argparse
import copy
import io
import json
import unittest
import warnings
import zipfile
from pathlib import Path

def suite(api,m,artifacts,sources,expected):
    class Contract(unittest.TestCase):
        def test_real_five_slots(self):
            result=api["verify_all"](m,artifacts,sources)
            self.assertEqual(result,expected)
            self.assertEqual(result["candidateVerified"],5)
            self.assertEqual([r["pgMajor"] for r in result["slots"]],[15,16,17,18,19])
            self.assertTrue(all(r["innerMembers"]==15 and r["releaseAsset"] is None for r in result["slots"]))
            self.assertEqual(result["formalBindingCount"],0)
            self.assertFalse(result["provenanceSignatureVerified"])
        def test_missing_original_rejected(self):
            changed=dict(artifacts);changed.pop(m["slots"][0]["package"]["id"])
            with self.assertRaisesRegex(ValueError,"artifact ID inventory"):
                api["verify_all"](m,changed,sources)
        def test_outer_mutation_rejected(self):
            changed=dict(artifacts);id=m["slots"][0]["package"]["id"]
            changed[id]=changed[id]+b"\0"
            with self.assertRaisesRegex(ValueError,"outer artifact size/SHA mismatch"):
                api["verify_all"](m,changed,sources)
        def test_swap_two_slots_rejected(self):
            changed=dict(artifacts);a,b=[row["package"]["id"] for row in m["slots"][:2]]
            changed[a],changed[b]=changed[b],changed[a]
            with self.assertRaisesRegex(ValueError,"outer artifact size/SHA mismatch"):
                api["verify_all"](m,changed,sources)
        def test_duplicate_slots_rejected(self):
            changed=copy.deepcopy(m);changed["slots"][1]["pgMajor"]=15
            with self.assertRaisesRegex(ValueError,"slot inventory"):
                api["verify_all"](changed,artifacts,sources)
        def test_validator_mutation_rejected(self):
            changed=dict(sources);path="scripts/validate-sbom.py";changed[path]+=b"\n"
            with self.assertRaisesRegex(ValueError,"validator Git blob mismatch"):
                api["verify_all"](m,artifacts,changed)
        def test_release_promotion_rejected(self):
            changed=copy.deepcopy(m);changed["releaseAsset"]={"testOnly":True}
            with self.assertRaisesRegex(ValueError,"not candidate-only"):
                api["verify_all"](changed,artifacts,sources)
        def test_wrong_subject_rejected(self):
            row=m["slots"][0];p=api["check_outer"](artifacts[row["package"]["id"]],row["package"])
            proof=next(n for n in p if n.endswith(".slsa.sigstore.json"))
            zname=next(n for n in p if n.endswith(".zip"))
            with self.assertRaisesRegex(ValueError,"provenance subject"):
                api["check_subject"](api["read_json"](p[proof]),zname,"0"*64,m)
        def test_notice_mixed_context_rejected(self):
            row=m["slots"][0];n=api["check_outer"](artifacts[row["notice"]["id"]],row["notice"])
            p=api["check_outer"](artifacts[row["package"]["id"]],row["package"])
            z=next(data for name,data in p.items() if name.endswith(".zip"))
            r=api["read_json"](n["notice-producer-receipt.json"])
            e=api["read_json"](n["notice-producer-evidence.json"])
            verification={k:e["verification"][k] for k in ("context","upstreamResult","zipSha256","licenseSetSha256")}
            expected_observations={"run":e["run"],"recipe":e["recipe"],"verification":verification,"package":e["package"]}
            expected_observations["package"]["context"]["slot"]="odbc_fdw|16"
            check=api["existing_notice_check"](sources["scripts/notice-receipt/receipt.py"],sources["scripts/notice-receipt/schema.json"])
            with self.assertRaisesRegex(ValueError,"mixed builds"):
                check(r,expected_observations,z)
        def test_wrong_sbom_version_rejected(self):
            row=m["slots"][0];p=api["check_outer"](artifacts[row["package"]["id"]],row["package"])
            zip_name=next(n for n in p if n.endswith(".zip"));sbom_name=next(n for n in p if n.endswith(".spdx.json"))
            with self.assertRaisesRegex(ValueError,"existing SBOM validator rejected"):
                api["run_existing_sbom"](sources["scripts/validate-sbom.py"],zip_name,p[zip_name],sbom_name,p[sbom_name],"0.0.0")
        def test_duplicate_zip_member_rejected(self):
            b=io.BytesIO()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore",UserWarning)
                with zipfile.ZipFile(b,"w") as z:
                    z.writestr("x","a");z.writestr("x","b")
            with self.assertRaisesRegex(ValueError,"duplicate ZIP member"):
                api["zip_members"](b.getvalue())
    return unittest.defaultTestLoader.loadTestsFromTestCase(Contract)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--artifact-dir",required=True,type=Path)
    p.add_argument("--build-tree",required=True,type=Path)
    a=p.parse_args()
    loc=Path(__file__).resolve().parent
    api={"__name__":"candidate_verify"}
    exec(compile((loc/"verify_candidate.py").read_bytes(),"verify_candidate.py","exec"),api)
    m=json.loads((loc/"artifact-input.json").read_bytes())
    out=json.loads((loc/"verified-candidate-input.json").read_bytes())
    ids=[row[k]["id"] for row in m["slots"] for k in ("package","notice")]
    artifacts={id:(a.artifact_dir/f"{id}.zip").read_bytes() for id in ids}
    sources={n:(a.build_tree/n).read_bytes() for n in m["tools"]}
    result=unittest.TextTestRunner(verbosity=2).run(suite(api,m,artifacts,sources,out))
    raise SystemExit(not result.wasSuccessful())
