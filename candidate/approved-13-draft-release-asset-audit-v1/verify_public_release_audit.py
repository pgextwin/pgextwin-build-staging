#!/usr/bin/env python3
"""Recheck the recorded published asset identities against prior independent CI evidence."""
import csv, hashlib, json, re, unittest
from pathlib import Path
D=Path(__file__).resolve().parent
F=json.loads((D/"public-release-audit.json").read_bytes())
O=json.loads((D/"audit.json").read_bytes())
A=json.loads((D/"official-ci-addendum.json").read_bytes())
R=O["rows"]+A["rows"]+[F["pgStatsinfoIndependentCi"]]
AS=F["assets"];S=F["slots"];E=F["releases"]
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def table(name):
    with (D/name).open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f,delimiter="\t"))
class PublishedIdentityEvidence(unittest.TestCase):
    def test_preserved_originals_and_scope(self):
        for name,expected in F["priorFilesGitBlobs"].items():
            self.assertEqual(blob((D/name).read_bytes()),expected)
        self.assertEqual(len(O["rows"]),46);self.assertEqual(len(A["rows"]),9)
        self.assertEqual(len(R),56);self.assertEqual(len(E),16)
        self.assertEqual(F["scope"]["approvedSlots"],56)
        self.assertEqual({(r["extension"],r["pg"]) for r in R},{(s["extension"],s["pgMajor"]) for s in S})
        self.assertEqual([r["pg"] for r in R if r["extension"]=="pg_statsinfo"],[18])
        self.assertTrue(all(not v for v in F["mutations"].values()))
    def test_public_asset_identity(self):
        expected={(r["tag"],a["name"]):(a["bytes"],a["sha256"],r["run"],r["head"],r["artifact"]) for r in R for a in r["artifactMembers"] if not a["name"].endswith(".zip.sha256")}
        actual={(a["tag"],a["name"]):(a["bytes"],a["sha256"],a["ciReference"]["run"],a["ciReference"]["head"],a["ciReference"]["artifact"]) for a in AS if a["role"]!="SHA256SUMS"}
        self.assertEqual(len(expected),168);self.assertEqual(actual,expected)
        self.assertEqual(len(AS),184);self.assertEqual(len({a["assetId"] for a in AS}),184)
        self.assertTrue(all(a["state"]=="uploaded" and a["match"] and a["bytes"]>0 and re.fullmatch("[a-f0-9]{64}",a["sha256"]) for a in AS))
        for role in ("ZIP","SPDX","SLSA"):
            self.assertEqual(sum(a["role"]==role for a in AS),56)
        self.assertEqual(sum(a["role"]=="SHA256SUMS" for a in AS),16)
    def test_tag_and_pg_scope(self):
        by_id={a["assetId"]:a for a in AS}
        for e in E:
            rr=[r for r in R if r["tag"]==e["tag"]]
            self.assertFalse(e["draft"])
            self.assertTrue(e["tagRef"]["match"] and e["allAssetsMatch"] and e["rosterMatch"])
            self.assertEqual({r["head"] for r in rr},{e["tagRef"]["sha"]})
            self.assertEqual(sorted(r["pg"] for r in rr),e["pgSlots"])
            self.assertEqual(e["assetsObserved"],3*len(rr)+1)
        for s in S:
            self.assertTrue(s["allThreeAssetsMatch"] and s["tagIdentityMatch"] and s["requiredPackageInfo"] and s["zipCrc"])
            self.assertEqual(s["ciIndependentZipStatus"],"PASS")
            self.assertEqual(set(s["memberAssetIds"]),{"ZIP","SPDX","SLSA"})
            for role,id in s["memberAssetIds"].items():
                a=by_id[id];self.assertEqual((a["pg"],a["tag"],a["role"]),(s["pgMajor"],s["tag"],role))
    def test_actual_public_checksum_bytes_and_every_line(self):
        entries_total=0
        for e in E:
            c=e["actualChecksum"];self.assertEqual(c["httpStatus"],200)
            asc=next(a for a in AS if a["assetId"]==c["assetId"])
            b=c["exactText"].encode("utf-8")
            self.assertEqual((len(b),sha(b)),(asc["bytes"],asc["sha256"]))
            self.assertEqual((c["bytes"],c["sha256"]),(asc["bytes"],asc["sha256"]))
            self.assertTrue(c["metadataMatches"] and c["allListedEntriesMatch"] and c["zipCoverageComplete"])
            parsed={}
            for line in c["exactText"].splitlines():
                if not line.strip():continue
                m=re.fullmatch(r"([a-fA-F0-9]{64})\s+\*?(.+?)\s*",line);self.assertIsNotNone(m);self.assertNotIn(m.group(2),parsed);parsed[m.group(2)]=m.group(1).lower()
            self.assertEqual(parsed,{x["name"]:x["sha256"] for x in c["entries"]})
            actual={a["name"]:a["sha256"] for a in AS if a["tag"]==e["tag"] and a["role"]!="SHA256SUMS"}
            expected=actual if e["extension"]=="odbc_fdw" else {k:v for k,v in actual.items() if k.endswith(".zip")}
            self.assertEqual(parsed,expected);entries_total+=len(parsed)
        self.assertEqual(entries_total,66)
    def test_new_statsinfo_tag_and_direct_assets(self):
        r=F["pgStatsinfoIndependentCi"];self.assertEqual(r["run"],52532900257)
        self.assertEqual(r["tag"],"pg_statsinfo/v18.0-windows.1")
        self.assertEqual(r["head"],"1c5c61060a755b3e8f806bb55984adcc54e691e1")
        self.assertEqual(r["zip"]["memberCount"],16);self.assertEqual(r["zip"]["installMembers"],8)
        self.assertTrue(r["zip"]["innerCrc"] and r["zip"]["metaIdentity"])
        self.assertEqual(r["zip"]["packageInfo"]["workflowRun"]["ref"],"refs/tags/"+r["tag"])
        self.assertEqual(r["oldOtherRef"]["run"],52530688171);self.assertTrue(r["oldOtherRef"]["notSelected"])
        self.assertEqual({a["assetId"] for a in AS if a["extension"]=="pg_statsinfo" and a["role"]!="SHA256SUMS"},{965357173,965357181,965357180})
        for a in AS:
            if a["extension"]=="pg_statsinfo":
                self.assertIsNotNone(a["actualPublicDownload"])
                self.assertEqual((a["actualPublicDownload"]["bytes"],a["actualPublicDownload"]["sha256"]),(a["bytes"],a["sha256"]))
    def test_tsv_and_no_unconfirmed(self):
        ea=table("public-release-assets-184.tsv");ss=table("public-release-slots-56.tsv");ee=table("public-release-extensions-16.tsv")
        self.assertEqual((len(ea),len(ss),len(ee)),(184,56,16))
        self.assertEqual({(int(a["asset_id"]),a["asset_name"],int(a["actual_bytes"]),a["actual_sha256"]) for a in ea},{(a["assetId"],a["name"],a["bytes"],a["sha256"]) for a in AS})
        self.assertTrue(all(a["match"]=="MATCH" for a in ea))
        self.assertTrue(all(s["identity"]=="MATCH" for s in ss))
        self.assertTrue(all(e["verdict"]=="PASS" for e in ee))
        self.assertEqual(F["observed"]["unconfirmedAssets"],0)
if __name__=="__main__":unittest.main(verbosity=2)
