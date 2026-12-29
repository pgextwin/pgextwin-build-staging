#!/usr/bin/env python3
"""Inspect the candidate input table only; never modify catalog, grants, or feed."""
import hashlib
import json
from pathlib import Path
import re
import unittest

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "catalog-input.json").read_bytes())
APPROVED = {
    "pg_statsinfo":[18],"pg_jieba":[15,16,17,18,19],"pg_tokenizer":[15,16,17,18],
    "zhparser":[15,16,17,18,19],"pg_graphql":[15,16,17,18],"pg_jsonschema":[15,16,17,18],
    "vectorscale":[15,16,17,18],"icu_ext":[18],"hll":[18],"pg_hashids":[18],"sqlite_fdw":[18],
    "pg_parquet":[18],"pg_stat_kcache":[15,16,17,18,19],"pg_uuidv7":[15,16,17,18,19],
    "pg_similarity":[15,16,17,18,19],"odbc_fdw":[15,16,17,18,19],
}
DRAFT = {"pg_stat_kcache":502029509,"pg_uuidv7":502029597,"pg_similarity":502029688,
         "pg_jieba":502032093,"odbc_fdw":501965282}
def valid_hash(x): return bool(re.fullmatch(r"[0-9a-f]{64}",x or ""))
def valid_blob(x): return bool(re.fullmatch(r"[0-9a-f]{40}",x or ""))

class CandidateTable(unittest.TestCase):
    def test_approved_scope_only(self):
        self.assertEqual(set(DATA["definitions"]),set(APPROVED))
        self.assertEqual({(r["extension"],r["pgMajor"]) for r in DATA["rows"]},
                         {(n,m) for n,majors in APPROVED.items() for m in majors})
        self.assertEqual(len(DATA["rows"]),sum(map(len,APPROVED.values())))
        for n,majors in APPROVED.items():
            self.assertEqual(DATA["definitions"][n]["approvedPgMajors"],majors)
        # A table row count is not a new formal gate/denominator.
        self.assertTrue(DATA["candidateOnly"])
        self.assertFalse(any(DATA[k] for k in ("formalInclusion","publication","signature","registryMutated","grantGenerated","feedGenerated")))

    def test_existing_definition_bindings(self):
        for r in DATA["rows"]:
            d = DATA["definitions"][r["extension"]]
            self.assertEqual(r["version"],d["upstreamVersion"])
            self.assertEqual(r["packagingRevision"],2 if r["extension"]=="odbc_fdw" else 1)
            self.assertTrue(valid_blob(d["source"]["commit"]) and valid_blob(d["source"]["gitBlob"]))
        base=DATA["catalogBase"]
        self.assertEqual(base["provider"]["id"],"pgextwin-build")
        self.assertEqual(base["provider"]["githubRepositoryId"],1512723678)
        self.assertEqual(base["existingOdbcRoute"]["packagingRevision"],1)
        self.assertEqual(base["existingOdbcRoute"]["releaseId"],500332741)
        self.assertEqual(base["existingNewExtensionsInCurrent"],0)
        self.assertTrue(all(valid_blob(x["gitBlob"]) for x in base["sourceBlobs"]))

    def test_draft_sha_matches_independent_ci_and_name_status(self):
        asset_ids=set()
        for r in DATA["rows"]:
            n=r["extension"];d=r["releaseAsset"];ci=r["verifiedCiZip"]
            if n not in DRAFT:
                self.assertIsNone(d);self.assertIsNone(r["licenseLabel"])
                if ci is not None and n=="vectorscale":
                    major=r["pgMajor"]
                    if ci["diagnosticOnly"]:
                        self.assertEqual((major,ci["runId"],ci["artifactId"]),(18,52479581228,18129345340))
                        self.assertEqual(ci["diagnosticRef"],"refs/heads/fix/adapter-output-decoding")
                    else:
                        self.assertIn(major,(15,16,17))
                        expected={15:18130930890,16:18131300070,17:18130192738}
                        self.assertEqual((ci["runId"],ci["artifactId"]),(52483875358,expected[major]))
                        self.assertEqual(ci["buildHead"],"b12d7f37e01ae9e3d7f8c61d4cb441df12aa7faa")
                        self.assertEqual(ci["artifactRef"],"refs/tags/vectorscale/v0.9.1-windows.1")
                        self.assertTrue(ci["firstPublicWindows1BuildVerified"])
                    self.assertTrue(ci["outerCrc"] and ci["innerCrc"] and ci["checksumSidecarMatch"])
                    self.assertFalse(ci["releaseAssetIdentityVerified"] or ci["firstPublicWindows1Verified"])
                    self.assertTrue(valid_blob(ci["buildHead"]) and valid_hash(ci["sha256"]) and ci["bytes"]>0)
                    self.assertEqual((ci["zipMembers"],ci["installMembers"],ci["licenseReferences"],ci["sqlMembers"]),(97,72,23,70))
                    self.assertEqual((ci["upstreamLicenseOriginalMatches"],ci["packagingLicenseOriginalMatches"],ci["generatedLicensePinMatches"]),(2,2,19))
                elif ci is not None:
                    self.assertEqual(n,"zhparser")
                    self.assertIn(r["pgMajor"],(15,16,17,18))
                    expected_ci={15:(52473930419,18124847278),16:(52473930419,18123734106),17:(52473930419,18124837492),18:(52473022559,18124887238)}
                    self.assertEqual((ci["runId"],ci["artifactId"]),expected_ci[r["pgMajor"]])
                    if r["pgMajor"] in (15,16,17):
                        major=r["pgMajor"]
                        job={15:162332146295,16:162332146286,17:162332146265}[major]
                        self.assertEqual((ci["artifactRunAttempt"],ci["artifactJobId"],ci["artifactJobConclusion"]),(1,job,"success"))
                        self.assertEqual((ci["latestRunAttempt"],ci["latestRunConclusion"],ci[f"latestPg{major}JobConclusion"]),(2,"cancelled","success"))
                    self.assertTrue(valid_blob(ci["buildHead"]) and valid_hash(ci["sha256"]) and ci["bytes"]>0)
                    self.assertTrue(ci["outerCrc"] and ci["innerCrc"] and ci["peX64"] and ci["checksumSidecarMatch"])
                    self.assertEqual((ci["zipMembers"],ci["installMembers"],ci["sourceMatches"],ci["licenseReferences"]),(18,13,12,3))
                    self.assertFalse(ci["releaseAssetIdentityVerified"])
                continue
            self.assertEqual(d["releaseId"],DRAFT[n])
            self.assertEqual(d["repositoryId"],1512723678)
            self.assertTrue(d["isDraft"])
            self.assertIsNone(d["assetName"])
            self.assertFalse(d["assetNameDirectReadback"])
            self.assertIsNone(d["downloadUrl"])
            self.assertTrue(valid_hash(d["sha256"]) and d["bytes"]>0)
            self.assertEqual(d["sha256"],ci["sha256"])
            self.assertEqual(d["bytes"],ci["bytes"])
            self.assertEqual(d["expectedAssetNameFromChecksumManifest"],ci["assetName"])
            self.assertIn(f'-pg{r["pgMajor"]}-windows-x64.zip',ci["assetName"])
            self.assertEqual(r["licenseLabel"],DATA["definitions"][n]["definitionLicenseLabel"])
            self.assertNotIn(d["assetId"],asset_ids);asset_ids.add(d["assetId"])
            self.assertTrue(ci["outerCrc"] and ci["innerCrc"] and ci["peX64"])
        self.assertEqual(len(asset_ids),25)

    def test_checksum_manifest_name_and_digest_bindings(self):
        for n,check in DATA["releaseChecks"].items():
            s=check["checksumAsset"]
            self.assertTrue(valid_hash(s["sha256"]))
            self.assertTrue(check["checksumVerifiedByReconstruction"] and check["zipNamesBoundByChecksumDigest"])
            self.assertFalse(check["assetNameDirectReadback"])
            rows=sorted((r for r in DATA["rows"] if r["extension"]==n),key=lambda r:r["pgMajor"])
            self.assertEqual(len(rows),5)
            if n=="odbc_fdw":
                # Existing delegated full 15-entry ZIP/SPDX/SLSA manifest verification.
                # Sidecar bytes/digests are not duplicated or fabricated by this input table.
                self.assertEqual(s["bytes"],2160)
                self.assertEqual(s["sha256"],"0db2ff83053e5091f4533f697fe34cd4544efb2907e8bf86cd8a45e9a3837541")
                continue
            raw="".join(f'{r["verifiedCiZip"]["sha256"]}  {r["verifiedCiZip"]["assetName"]}\n' for r in rows).encode("utf-8")
            self.assertEqual(len(raw),s["bytes"])
            self.assertEqual(hashlib.sha256(raw).hexdigest(),s["sha256"])
        self.assertEqual(DATA["releaseChecks"]["pg_jieba"]["checksumAsset"]["sha256"],"7bea789dfe7ce2266db277e8581fa393235fc10fd2ec938acaa5f44f803e2cc1")

    def test_staging_zip_not_a_release_asset(self):
        measured=[r for r in DATA["rows"] if r["verifiedStagingZip"] is not None]
        self.assertEqual({(r["extension"],r["pgMajor"]) for r in measured},{("pg_statsinfo",18),("pg_parquet",18),("pg_graphql",15),("pg_graphql",16),("pg_graphql",17),("pg_graphql",18),("pg_jsonschema",15),("pg_jsonschema",16),("pg_jsonschema",17),("pg_jsonschema",18)})
        self.assertEqual(len(measured),10)
        for r in measured:
            s=r["verifiedStagingZip"]
            self.assertIsNone(r["releaseAsset"]);self.assertIsNone(r["verifiedCiZip"]);self.assertIsNone(r["licenseLabel"])
            self.assertTrue(valid_hash(s["sha256"]) and s["outerCrc"] and s["innerCrc"])
            self.assertFalse(s["formalInclusion"] or s["signature"])
        stats=next(r["verifiedStagingZip"] for r in measured if r["extension"]=="pg_statsinfo")
        self.assertEqual(stats["artifactId"],18129003526)
        parquet=next(r["verifiedStagingZip"] for r in measured if r["extension"]=="pg_parquet")
        self.assertEqual((parquet["artifactId"],parquet["receiptArtifactId"],parquet["zipMembers"],parquet["installMembers"]),(18129758128,18130486671,22,16))
        self.assertTrue(valid_hash(parquet["receiptArtifactSha256"]))
        self.assertTrue(parquet["candidateOnly"] and parquet["rawPackageUploaded"])
        self.assertEqual(parquet["notice"]["crateClosure"],parquet["notice"]["crateClosureMatched"])
        for major,package_id,receipt_id in ((15,18131035045,18130266531),(16,18130782054,18130802069),(17,18132451417,18132401499),(18,18132379549,18134041136)):
            graphql=next(r["verifiedStagingZip"] for r in measured if r["extension"]=="pg_graphql" and r["pgMajor"]==major)
            self.assertEqual((graphql["artifactId"],graphql["receiptArtifactId"],graphql["zipMembers"],graphql["installMembers"],graphql["licenseReferences"],graphql["packageInfoFields"]),(package_id,receipt_id,19,3,14,6))
            self.assertTrue(graphql["candidateOnly"] and graphql["rawPackageUploaded"] and graphql["cleanup"])
            self.assertEqual(graphql["notice"]["sha256"],"c346b34347c6ea832c908c9e081222f2f5cf24614b32b409b5d60c4be992c3cc")
            self.assertEqual((graphql["fixedLicenseOriginalMatches"],graphql["manifestMemberMatches"],graphql["receiptMemberMatches"]),(14,19,19))
            self.assertTrue(graphql["peX64"])
        for major,pkg,receipt in ((15,18134627470,18134334466),(16,18136840305,18135348048),(17,18139280733,18138252717),(18,18134295129,18133233265)):
            schema=next(r["verifiedStagingZip"] for r in measured if r["extension"]=="pg_jsonschema" and r["pgMajor"]==major)
            self.assertEqual((schema["artifactId"],schema["receiptArtifactId"],schema["zipMembers"],schema["installMembers"],schema["licenseReferences"],schema["packageInfoFields"]),(pkg,receipt,19,3,14,6))
            self.assertTrue(schema["candidateOnly"] and schema["rawPackageUploaded"] and schema["cleanup"] and schema["peX64"])
            self.assertEqual((schema["manifestMemberMatches"],schema["receiptLicenseMemberMatches"],schema["fixedLicenseOriginalMatches"],schema["functionalChecks"]),(19,14,14,30))
            self.assertTrue(schema["receiptZipShaMatched"])
            self.assertIsNone(schema["receiptMemberMatches"])
            self.assertIsNone(schema["materializerPostimagesMatched"])
            if major==18:
                self.assertEqual(schema["priorReceiptOnlyEvidence"]["runId"],52485178375)
                self.assertFalse(schema["priorReceiptOnlyEvidence"]["rawZipUploaded"])

    def test_no_unsupported_production_inputs(self):
        for r in DATA["rows"]:
            for key in ("provenanceEvidence","sbomEvidence","registryReviewDigest","installGrantEvidence","feedGenerationEvidence"):
                self.assertIsNone(r[key])
        # The actual incomplete evidence remains null, not a synthetic approval or signed release.
        self.assertEqual(DATA["observationCounts"],{
          "selectedExtensions":len(APPROVED),"tableRows":len(DATA["rows"]),
          "verifiedDraftZipBytesAndShaRows":sum(r["releaseAsset"] is not None for r in DATA["rows"]),
          "draftAssetNameDirectReadbacks":0,"verifiedStagingZipRows":sum(r["verifiedStagingZip"] is not None for r in DATA["rows"]),
          "rowsWithoutVerifiedZipEvidence":sum(r["releaseAsset"] is None and r["verifiedCiZip"] is None and r["verifiedStagingZip"] is None for r in DATA["rows"])})
        self.assertEqual(DATA["observationCounts"]["rowsWithoutVerifiedZipEvidence"],9)
        by_key={(r["extension"],r["pgMajor"]):r for r in DATA["rows"]}
        for evidence in DATA["receiptOnlyNotPromoted"]:
            row=by_key[(evidence["extension"],evidence["pgMajor"])]
            self.assertIsNone(row["releaseAsset"]);self.assertIsNone(row["verifiedCiZip"]);self.assertIsNone(row["verifiedStagingZip"])
        for major in (15,16,17):
            receipt=next(x for x in DATA["receiptOnlyNotPromoted"] if x["extension"]=="pg_tokenizer" and x["pgMajor"]==major)
            self.assertTrue(receipt["receiptVerified"] and receipt["reportedMemberNamesMatchManifest"])
            self.assertFalse(receipt["rawZipUploaded"] or receipt["independentZipInspection"] or receipt["packageInfoMemberHashesReported"])
            self.assertEqual(receipt["pinnedPayloadTextsMatched"],4)
            self.assertTrue(valid_hash(receipt["receiptInnerSha256"]))
        self.assertFalse(any(x["extension"]=="pg_graphql" and x["pgMajor"]==15 for x in DATA["receiptOnlyNotPromoted"]))
        for pending in DATA["pendingRunBindings"]:
            self.assertTrue(valid_blob(pending["head"]))
            self.assertFalse(pending["zipVerificationPromoted"])

if __name__=="__main__":
    unittest.main(verbosity=2)
