#!/usr/bin/env python3
"""Consistency of recorded staging observations only; not a formal build, release or approval gate."""
import csv, json, re, unittest
from pathlib import Path
D=Path(__file__).resolve().parent
S=json.loads((D/"staging-audit.json").read_bytes())
F=json.loads((D/"audit.json").read_bytes())
ROWS=S["stagingRows"]
def sha(value): return bool(re.fullmatch(r"[0-9a-f]{64}",value))
class StagingEvidence(unittest.TestCase):
    def test_separate_observations(self):
        self.assertEqual(S["scope"]["pg_tokenizer"],[15,16,17,18])
        self.assertEqual(S["scope"]["pg_parquet"],[15,16,17,18,19])
        self.assertEqual(len(ROWS),9);self.assertEqual(len(F["rows"]),46)
        self.assertEqual(S["priorFormalCIObserved"],{"source":"audit.json","extensions":13,"slots":46,"unchanged":True})
        self.assertEqual(S["artifactsObserved"],23)
        self.assertEqual(len({(r["extension"],r["pgMajor"]) for r in ROWS}),9)
        for flag in ("formalInclusion","publication","signing","merge","tagMutation","registryMutation","grantGeneration","feedGeneration"):
            self.assertFalse(S[flag])
    def test_actual_artifact_and_run_binding(self):
        for r in ROWS:
            self.assertEqual(r["verdict"],"PASS")
            self.assertEqual(r["conclusion"],"success")
            self.assertTrue(all(r["checks"].values()))
            self.assertTrue(r["candidateOnly"])
            self.assertFalse(r["formalInclusion"])
            self.assertIsNone(r["formalReleaseAsset"])
            self.assertTrue(r["packageArtifact"]["crcPass"] and r["receiptArtifact"]["crcPass"] and r["zip"]["crcPass"])
            self.assertTrue(sha(r["packageArtifact"]["sha256"]) and sha(r["receiptArtifact"]["sha256"]) and sha(r["zip"]["sha256"]))
            self.assertTrue(r["zip"]["bytes"]>0)
            self.assertTrue(r["receipt"]["rawPackageUploaded"] and r["receipt"]["cleanup"])
            self.assertIn(f"-pg{r['pgMajor']}-windows-x64.zip",r["zip"]["name"])
    def test_tokenizer_receipt_and_fixed_notice(self):
        for r in (x for x in ROWS if x["extension"]=="pg_tokenizer"):
            self.assertEqual(r["head"],"7103e35be41873fd62c2568bb032e1b5e356def5")
            self.assertEqual(len(r["zip"]["members"]),10)
            actual={m["name"]:(m["bytes"],m["sha256"]) for m in r["zip"]["members"]}
            for n,m in r["receipt"]["members"].items():
                self.assertEqual(actual[n],(m["bytes"],m["sha256"]))
            self.assertEqual((r["zip"]["bytes"],r["zip"]["sha256"]),(r["receipt"]["zipBytes"],r["receipt"]["zipSha256"]))
            self.assertEqual(r["notice"]["sha256"],"9096705b9a4a0549d5032567417b60c086947bf5f383893614d0b35af655172e")
            self.assertEqual(actual[r["notice"]["path"]],(734533,r["notice"]["sha256"]))
            self.assertFalse(r["receipt"]["formalLicenseClosure"])
            self.assertEqual(r["receipt"]["sourceOriginalMissing"],13)
    def test_parquet_redistribution_notice_present(self):
        for r in (x for x in ROWS if x["extension"]=="pg_parquet"):
            self.assertEqual(r["head"],"adb26079cf4c45f7a7b63e84f32583afc2340a32")
            self.assertEqual(r["zip"]["memberCount"],22)
            self.assertTrue(r["noticeCollectionArtifact"]["crcPass"])
            self.assertTrue(r["notice"]["redistributionNoticePresentInZip"])
            self.assertTrue(r["notice"]["pinnedExact"])
            self.assertEqual((r["notice"]["bytes"],r["notice"]["sha256"],r["notice"]["originals"],r["notice"]["missing"]),(687098,"af75f36c85469b0f787d4088f9e93aaed8752d2e3a816723d0f7a907c3fffea0",279,0))
    def test_tsv_exact(self):
        with (D/"staging-assets.tsv").open(encoding="utf-8",newline="") as f:
            table=list(csv.DictReader(f,delimiter="\t"))
        self.assertEqual(len(table),9)
        self.assertEqual({(a["extension"],int(a["pg_major"]),int(a["run"]),a["head"],a["status"],int(a["zip_bytes"]),a["zip_sha256"],a["notice_sha256"]) for a in table},{(r["extension"],r["pgMajor"],r["runId"],r["head"],r["verdict"],r["zip"]["bytes"],r["zip"]["sha256"],r["notice"]["sha256"]) for r in ROWS})
        self.assertTrue(all(not a["formal_asset_id"] for a in table))
if __name__=="__main__": unittest.main(verbosity=2)
