#!/usr/bin/env python3
"""Local consistency check for the observed CI/draft-readback evidence only; no publication or registry operations."""
import csv
import hashlib
import json
import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE/"audit.json").read_bytes())
EXPECTED = {
    "pg_stat_kcache": [15,16,17,18,19], "pg_uuidv7": [15,16,17,18,19],
    "pg_similarity": [15,16,17,18,19], "pg_jieba": [15,16,17,18,19],
    "vectorscale": [15,16,17,18], "odbc_fdw": [15,16,17,18,19],
    "pg_jsonschema": [15,16,17,18], "pg_graphql": [15,16,17,18],
    "zhparser": [15,16,17,18,19], "icu_ext": [18], "hll": [18],
    "pg_hashids": [18], "sqlite_fdw": [18],
}
def sha(b): return hashlib.sha256(b).hexdigest()
def valid_sha(s): return bool(re.fullmatch(r"[0-9a-f]{64}",s or ""))
def valid_head(s): return bool(re.fullmatch(r"[0-9a-f]{40}",s or ""))

class AuditEvidence(unittest.TestCase):
    def test_requested_scope_and_no_formal_writes(self):
        self.assertEqual({(r["extension"],r["pg"]) for r in DATA["rows"]},
                         {(n,m) for n,pgs in EXPECTED.items() for m in pgs})
        self.assertEqual(len(DATA["rows"]),46)
        self.assertEqual(len(DATA["extensions"]),13)
        self.assertEqual(DATA["scope"]["museReportedTotalApprovedSlots"],56)
        self.assertTrue(DATA["candidateOnly"])
        for key in ("formalInclusion","publication","signing","merge","tagMutation","registryMutation","grantGeneration","feedGeneration"):
            self.assertFalse(DATA[key])
        self.assertTrue(DATA["prior1964"]["readOnly"])

    def test_real_ci_asset_roster_and_identity(self):
        counts={"zip":0,"spdx":0,"slsa":0,"zipsha":0}
        for r in DATA["rows"]:
            self.assertEqual(r["status"],"PASS")
            self.assertTrue(r["outerCrc"] and r["zip"]["innerCrc"] and r["zip"]["metaIdentity"])
            self.assertTrue(r["zip"]["packageInfoText"] and r["zip"]["packageInfoJson"] and r["zip"]["packageInfoNoPlaceholders"])
            self.assertTrue(valid_head(r["head"]) and valid_sha(r["outerSHA"]) and r["outerBytes"]>0)
            self.assertEqual(len(r["artifactMembers"]),4)
            a={x["name"]:x for x in r["artifactMembers"]}
            base=r["zip"]["name"].removesuffix(".zip")
            self.assertEqual(set(a),{base+".zip",base+".zip.sha256",base+".spdx.json",base+".slsa.sigstore.json"})
            for x in a.values(): self.assertTrue(valid_sha(x["sha256"]) and x["bytes"]>0)
            self.assertEqual((a[base+".zip"]["bytes"],a[base+".zip"]["sha256"]),(r["zip"]["bytes"],r["zip"]["sha256"]))
            self.assertIn(f"-pg{r['pg']}-windows-x64.zip",r["zip"]["name"])
            self.assertTrue(r["sidecars"]["checksum"] and r["sidecars"]["slsaSubject"] and r["sidecars"]["spdxDllMatches"]>0)
            self.assertFalse(r["sidecars"]["signatureCryptographicVerification"])
            self.assertFalse(r["formalInclusion"])
            self.assertIsNone(r["currentDraftZip"])
            self.assertFalse(r["currentDraftAssetIdentityVerified"])
            for k in counts: counts[k]+=1
        self.assertEqual(counts,{"zip":46,"spdx":46,"slsa":46,"zipsha":46})

    def test_conditional_payloads_in_actual_zip(self):
        for r in DATA["rows"]:
            n=r["extension"];z=r["zip"]
            if n=="pg_uuidv7":
                [a]=z["conditionalMembers"]
                self.assertEqual(a["path"],"SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip")
                self.assertTrue(a["nestedCrc"]);self.assertEqual(a["nestedMembers"],49)
                self.assertEqual(a["sha256"],"e446c59b54cfd5f19e830514b423cd9a8279604f8c0c6ff18478a40b08454b5b")
                self.assertEqual(z["conditionalReusedOriginalMatch"],{"upstream":40,"build":9})
            elif n=="pg_jieba":
                self.assertEqual(len(z["conditionalMembers"]),5)
                self.assertEqual(z["conditionalReusedOriginalMatch"]["dictionaryBlobMatches"],5)
                self.assertTrue(all(x["path"].startswith("share/tsearch_data/") and valid_sha(x["sha256"]) and x["bytes"]>0 for x in z["conditionalMembers"]))
            elif n=="vectorscale":
                expected="ff93875812b81f02b69424c604508cff1fa88e2e39a9aaf65d51873c04c08b63"
                if r["reuse"]: self.assertEqual(z["priorNoticeSha256"],expected)
                else: self.assertIn(["licenses/THIRD_PARTY_NOTICES.txt",1383095,expected],z["notices"])
            elif n=="zhparser":
                self.assertEqual(z["conditionalMembers"]["dictionarySha"],"fd76a689f996c4e68ce53325a6a24dc652a678b1e7f676e4c5ca76265609a3e2")
            elif n=="sqlite_fdw":
                self.assertTrue(z["conditionalMembers"]["correspondingSourceZip"]["crc"])

    def test_previous_evidence_distinct_from_current_release(self):
        prev=[r for r in DATA["rows"] if r["prior1964"]["comparison"]=="SAME_BYTES"]
        dif=[r for r in DATA["rows"] if r["prior1964"]["assetShaMatches"] is False]
        missing=[r for r in DATA["rows"] if r["prior1964"]["comparison"]=="NO_PRIOR_INDEPENDENT_ZIP"]
        self.assertEqual((len(prev),len(dif),len(missing)),(28,13,5))
        self.assertEqual(sum(bool(r.get("priorDraftZip") and r["priorDraftZip"]["ciBytesShaMatch"]) for r in DATA["rows"]),25)
        self.assertEqual(DATA["currentDraftReadback"]["status"],"UNAVAILABLE")
        self.assertTrue(DATA["currentDraftReadback"]["notEvidenceOfDraftAbsence"])

    def test_derived_checksums_and_draft_scope(self):
        for s in DATA["extensions"]:
            rows=[r for r in DATA["rows"] if r["extension"]==s["extension"]]
            self.assertEqual(s["approvedPgSlots"],EXPECTED[s["extension"]])
            self.assertEqual((s["ciZipCount"],s["ciSpdxCount"],s["ciSlsaCount"],s["ciPerZipSha256Count"]),(len(rows),)*4)
            self.assertTrue(s["checksumCandidatesAreNotActualDraftFile"])
            items=[(a["name"],a["sha256"]) for r in rows for a in r["artifactMembers"] if not a["name"].endswith(".zip.sha256")]
            for k,a in (("zipOnly",[x for x in items if x[0].endswith(".zip")]),("zipSpdxSlsa",items)):
                b="".join(f"{h}  {n}\n" for n,h in sorted(a)).encode()
                self.assertEqual(s["ciChecksumReconstructionCandidates"][k],{"bytes":len(b),"sha256":sha(b),"entryCount":len(a)})
            if s["priorMuseDraftReadback"]:
                p=s["priorMuseDraftReadback"];self.assertFalse(p["currentReadback"])
                self.assertEqual(p["matchedChecksumReconstruction"],["zipSpdxSlsa" if s["extension"]=="odbc_fdw" else "zipOnly"])
            self.assertIsNone(s["currentDraftRelease"])
            self.assertIsNone(s["currentDraftAssets"])
            self.assertEqual(s["draftAssetVerdict"],"CURRENT_DRAFT_READBACK_UNAVAILABLE")

    def test_machine_tables_match_observations(self):
        with (HERE/"assets.tsv").open(encoding="utf-8",newline="") as f:
            assets=list(csv.DictReader(f,delimiter="\t"))
        with (HERE/"extensions.tsv").open(encoding="utf-8",newline="") as f:
            summaries=list(csv.DictReader(f,delimiter="\t"))
        self.assertEqual(len(assets),184);self.assertEqual(len(summaries),13)
        actual={(r["extension"],str(r["pg_major"]),r["ci_asset_name"],int(r["ci_bytes"]),r["ci_sha256"]) for r in assets}
        expected={(r["extension"],str(r["pg"]),a["name"],a["bytes"],a["sha256"]) for r in DATA["rows"] for a in r["artifactMembers"]}
        self.assertEqual(actual,expected)
        self.assertTrue(all(not a["current_draft_asset_id"] for a in assets))
        self.assertEqual({r["extension"] for r in summaries},set(EXPECTED))
if __name__=="__main__": unittest.main(verbosity=2)
