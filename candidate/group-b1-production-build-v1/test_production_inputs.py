#!/usr/bin/env python3
"""Mechanical checks of the exact, unsigned production Build definitions."""
import hashlib
import json
from pathlib import Path
import unittest

HERE=Path(__file__).resolve().parent
INDEX=json.loads((HERE/"production-input-index.json").read_bytes())
MANDATORY=("Upstream repository:","Upstream ref:","Upstream commit:","PostgreSQL major:","PostgreSQL tested:","Architecture:")
EXPECTED={"icu_ext":(16,22,4,13),"hll":(14,18,2,7),"pg_hashids":(6,11,3,8),"sqlite_fdw":(4,11,3,8)}
def sha(b):return hashlib.sha256(b).hexdigest()

class Tests(unittest.TestCase):
    def test_four_actual_definitions(self):
        self.assertEqual(set(INDEX["extensions"]),set(EXPECTED))
        for n,(install,zipcount,k4,cases) in EXPECTED.items():
            with self.subTest(n=n):
                root=HERE/"extensions"/n
                cfg=json.loads((root/"extension.json").read_bytes())
                facts=json.loads((root/"input.json").read_bytes())
                self.assertEqual(cfg["name"],n)
                self.assertEqual(cfg["postgresql"]["majors"],INDEX["extensions"][n]["pgMajors"])
                self.assertEqual(cfg["postgresql"]["majors"],facts["pgMajors"])
                self.assertEqual(cfg["upstream"]["commit"],facts["sourceCommit"])
                self.assertEqual(sum("install" in r["targets"] for r in cfg["packaging"]["files"]),install)
                self.assertEqual(sum("zip" in r["targets"] for r in cfg["packaging"]["files"])+2,zipcount)
                self.assertEqual(len(cfg["license"]["files"]),k4)
                self.assertIs(cfg["license"]["verifyAgainstUpstream"],True)
                lines=cfg["packaging"]["packageInfo"]
                self.assertTrue(all(sum(x.startswith(key) for x in lines)==1 for key in MANDATORY))
                self.assertFalse(any("candidate" in x.lower() or "not yet a formal" in x.lower() for x in lines))
                self.assertEqual(len(facts["functionalAssertions"]),cases)
                self.assertIs(facts["formalInclusion"],False)
                self.assertIs(facts["formalRedistribution"],False)
    def test_exact_new_generated_notice_pins(self):
        for n,spec in INDEX["extensions"].items():
            with self.subTest(n=n):
                root=HERE/"extensions"/n
                cfg=json.loads((root/"extension.json").read_bytes())
                facts=json.loads((root/"input.json").read_bytes())
                prior={r["name"]:r for r in facts["priorTextMembers"]}
                new={r["name"]:r for r in facts["productionTextMembers"]}
                self.assertEqual(set(prior),set(new))
                changed=set()
                for rel,pin in spec["generatedNoticePins"].items():
                    content=(root/rel).read_bytes()
                    self.assertEqual(sha(content),pin["sha256"])
                    self.assertEqual(len(content),pin["bytes"])
                    row=next(x for x in cfg["license"]["files"] if x["repositoryPath"]==rel)
                    self.assertEqual(row["origin"],"build")
                    self.assertEqual(row["generatedPath"],rel)
                    self.assertEqual(row["sha256"],pin["sha256"])
                    dest=next(x["destination"] for x in cfg["packaging"]["files"] if x["source"]=="license" and x["path"]==rel)
                    changed.add(dest)
                    self.assertEqual({k:new[dest][k] for k in ("bytes","sha256")},pin)
                self.assertEqual({k for k in new if prior[k]!=new[k]},changed)
                for row in cfg["license"]["files"]:
                    if row.get("origin")=="build":
                        self.assertEqual(sha((root/row["repositoryPath"]).read_bytes()),row["sha256"])
    def test_exact_runtime_contract_and_approved_scope(self):
        for n,spec in INDEX["extensions"].items():
            with self.subTest(n=n):
                root=HERE/"extensions"/n
                c=json.loads((root/"tests/test-contract.json").read_bytes())
                self.assertTrue(all(r["postgresqlMajors"]==spec["pgMajors"] for r in c["functionalScenarios"]))
                a=(root/"adapter.ps1").read_text()
                self.assertIn("$PostgreSqlMajor -notin @($c.pgMajors)",a)
                self.assertIn("$c.productionTextMembers",a)
                self.assertNotIn("!$c.candidateOnly",a)
        self.assertEqual(INDEX["extensions"]["icu_ext"]["pgMajors"],[18])
        self.assertEqual(INDEX["extensions"]["sqlite_fdw"]["pgMajors"],[18])
        self.assertEqual(INDEX["extensions"]["hll"]["pgMajors"],[15,16,17,18,19])
        self.assertEqual(INDEX["extensions"]["pg_hashids"]["pgMajors"],[15,16,17,18,19])
    def test_existing_nested_source_and_icu_boundary(self):
        sqlite=(HERE/"extensions/sqlite_fdw/tests/verify_nested_sources.py").read_text()
        self.assertIn('root+"pgextwin/THIRD-PARTY-NOTICES.md"',sqlite)
        self.assertIn('root+"pgextwin/patches/pg18-api.patch"',sqlite)
        icu=(HERE/"extensions/icu_ext/build-candidate.ps1").read_text()
        self.assertIn("de8a5576714c2308536eb4f1cc7908acf189bc46095ebc6df134341a6ff21e24",icu)
        self.assertIn("icuRedistributed=$false",icu)
        self.assertFalse(INDEX["formalInclusion"] or INDEX["publication"] or INDEX["signature"])

if __name__=="__main__":
    unittest.main(verbosity=2)
