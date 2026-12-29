#!/usr/bin/env python3
"""Verify the recorded additions against the existing CI and staging tables; no publication or formal release gates."""
import csv, json, re, hashlib, unittest
from pathlib import Path
D=Path(__file__).resolve().parent
OLD=json.loads((D/"audit.json").read_bytes())
PREV=json.loads((D/"staging-audit.json").read_bytes())
ADD=json.loads((D/"official-ci-addendum.json").read_bytes())
ROWS=ADD["rows"]
ALL_ROWS=OLD["rows"] + ROWS
def sha(b):return hashlib.sha256(b).hexdigest()
def gitblob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def valid(s):return bool(re.fullmatch("[a-f0-9]{64}",s or ""))
class RecordedEvidence(unittest.TestCase):
    def test_preserve_previous_files_and_scope(self):
        for name,blob in ADD["priorFilesGitBlobs"].items():
            self.assertEqual(gitblob((D/name).read_bytes()),blob)
        self.assertEqual(len(OLD["rows"]),46)
        self.assertEqual(len(PREV["stagingRows"]),9)
        self.assertEqual(len(ROWS),9)
        self.assertEqual(len(ALL_ROWS),55)
        self.assertEqual(len({r["extension"] for r in ALL_ROWS}),15)
        self.assertEqual(ADD["scope"]["museReportedTotalApprovedSlots"],56)
        self.assertEqual({(r["extension"],r["pg"]) for r in ROWS},{("pg_tokenizer",m) for m in range(15,19)}|{("pg_parquet",m) for m in range(15,20)})
    def test_actual_ci_observations(self):
        for r in ROWS:
            self.assertEqual(r["status"],"PASS")
            self.assertTrue(r["outerCrc"] and r["zip"]["innerCrc"] and r["zip"]["metaIdentity"] and r["zip"]["packageInfoNoPlaceholders"])
            self.assertTrue(r["zip"]["dlls"]>0 and r["zip"]["control"]>0 and r["zip"]["sql"]>0 and r["zip"]["licenseNoticeMembers"]>0)
            self.assertTrue(r["zip"]["packageInfoText"] and r["zip"]["packageInfoJson"])
            self.assertTrue(r["sidecars"]["checksum"] and r["sidecars"]["spdxZipSha"] and r["sidecars"]["spdxDllMatches"]>0 and r["sidecars"]["slsaSubject"] and r["sidecars"]["slsaRunRefHeadRepoId"])
            self.assertFalse(r["sidecars"]["signatureCryptographicVerification"])
            self.assertEqual(len(r["artifactMembers"]),4)
            b=r["zip"]["name"][:-4];a={x["name"]:x for x in r["artifactMembers"]}
            self.assertEqual(set(a),{b+".zip",b+".zip.sha256",b+".spdx.json",b+".slsa.sigstore.json"})
            self.assertEqual((a[b+".zip"]["bytes"],a[b+".zip"]["sha256"]),(r["zip"]["bytes"],r["zip"]["sha256"]))
            self.assertTrue(all(valid(x["sha256"]) and x["bytes"]>0 for x in a.values()))
            self.assertEqual(r["head"],ADD["builds"][r["extension"]]["tagHead"])
    def test_stage_and_draft_identity_separation(self):
        for r in ROWS:
            p=next(s for s in PREV["stagingRows"] if s["extension"]==r["extension"] and s["pgMajor"]==r["pg"])
            self.assertEqual(r["priorStaging"]["sha256"],p["zip"]["sha256"])
            self.assertEqual(r["priorStaging"]["runId"],p["runId"])
            self.assertEqual(r["priorStaging"]["sameZipIdentity"],r["zip"]["sha256"]==p["zip"]["sha256"] and r["zip"]["bytes"]==p["zip"]["bytes"])
            self.assertIsNone(r["currentDraftZip"])
            self.assertFalse(r["currentDraftAssetIdentityVerified"])
            self.assertFalse(r["formalInclusion"])
        for e in ADD["extensions"]:
            self.assertIsNone(e["currentDraftRelease"])
            self.assertIsNone(e["currentDraftAssets"])
            self.assertEqual(e["draftAssetVerdict"],"CURRENT_DRAFT_READBACK_UNAVAILABLE")
        for flag in ("formalInclusion","publication","signing","merge","tagMutation","registryMutation","grantGeneration","feedGeneration"):
            self.assertFalse(ADD[flag])
    def test_notice_payload(self):
        for r in ROWS:
            n=r["zip"]["notice"]
            if r["extension"]=="pg_parquet":
                self.assertEqual((n["bytes"],n["sha256"],n["originals"],n["missing"]),(687098,"af75f36c85469b0f787d4088f9e93aaed8752d2e3a816723d0f7a907c3fffea0",279,0))
                self.assertTrue(n["redistributionNoticePresentInZip"])
            else:
                self.assertEqual((n["bytes"],n["sha256"]),(734533,"9096705b9a4a0549d5032567417b60c086947bf5f383893614d0b35af655172e"))
                self.assertTrue(n["pinnedExact"])
    def test_reconstruction_is_not_draft_sha256sums(self):
        for e in ADD["extensions"]:
            v=[(x["name"],x["sha256"]) for r in ROWS if r["extension"]==e["extension"] for x in r["artifactMembers"] if not x["name"].endswith(".zip.sha256")]
            for key,values in (("zipOnly",[x for x in v if x[0].endswith(".zip")]),("zipSpdxSlsa",v)):
                buf="".join(f"{h}  {n}\n" for n,h in sorted(values)).encode()
                self.assertEqual(e["ciChecksumReconstructionCandidates"][key],{"bytes":len(buf),"sha256":sha(buf),"entryCount":len(values)})
            self.assertTrue(e["checksumCandidatesAreNotActualDraftFile"])
    def test_combined_table_55(self):
        with (D/"official-ci-assets-55.tsv").open(encoding="utf-8",newline="") as f:
            table=list(csv.DictReader(f,delimiter="\t"))
        with (D/"official-ci-extensions-15.tsv").open(encoding="utf-8",newline="") as f:
            exts=list(csv.DictReader(f,delimiter="\t"))
        self.assertEqual(len(table),220)
        self.assertEqual(len(exts),15)
        self.assertEqual({(r["extension"],int(r["pg_major"]),r["ci_asset_name"],int(r["ci_bytes"]),r["ci_sha256"]) for r in table},{(r["extension"],r["pg"],x["name"],x["bytes"],x["sha256"]) for r in ALL_ROWS for x in r["artifactMembers"]})
        self.assertTrue(all(not r["current_draft_asset_id"] for r in table))
if __name__=="__main__":unittest.main(verbosity=2)
