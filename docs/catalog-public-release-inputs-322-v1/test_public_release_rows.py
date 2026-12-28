"""Actual frozen public metadata snapshot regression; no new synthetic releases."""
import copy
import unittest
from pathlib import Path
from collect_public_release_rows import strict_json,verify_table,summarize,bind_reviewed_templates,sha

HERE=Path(__file__).resolve().parent

class PublicMetadataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pins=strict_json(HERE/"roster-pins.json")
        cls.table=strict_json(HERE/"asset-table.json")
    def test_actual_snapshot(self):
        rows=verify_table(self.pins,self.table)
        stats=summarize(rows)
        self.assertEqual(stats["supplyRows"],322)
        self.assertEqual(stats["counts"],{"central":296,"external":23,"standalone":3})
        self.assertEqual(stats["distinctSlotKeys"],318)
        self.assertEqual(stats["actualBytesDownloaded"],0)
        self.assertFalse(stats["registryCreated"])
        self.assertEqual(stats["pinConnected"],322)
        self.assertEqual(stats["currentApiSha"],309)
        self.assertEqual(stats["historicalShaLiveSizeOnly"],13)
        self.assertEqual(stats["unresolved"],0)
        self.assertTrue(all(sha(r["asset"]["sha256"]) for r in rows))
    def test_current_external_digest_matches_existing_pin(self):
        rows=verify_table(self.pins,self.table)
        current=[r for r in rows if r["status"]=="CURRENT_API_SHA_MATCHES_INTAKE"]
        self.assertEqual(len(current),13)
        self.assertTrue(all(r["historicalPin"]==r["currentMetadata"]==r["asset"] for r in current))
    def test_direct_provider_not_current_sha_observation(self):
        rows=verify_table(self.pins,self.table)
        direct=[r for r in rows if r["status"]=="HISTORICAL_SHA_LIVE_SIZE_MATCH"]
        self.assertEqual(len(direct),13)
        self.assertTrue(all(r["currentMetadata"]["digestHeader"] is None and
                            r["currentMetadata"]["bytes"]==r["asset"]["bytes"] and
                            r["historicalPin"]==r["asset"] for r in direct))
    def test_missing_duplicate_or_wrong_slot_rejected(self):
        for mutation in ("missing","duplicate","wrong-slot"):
            bad=copy.deepcopy(self.table)
            if mutation=="missing": bad["rows"].pop()
            if mutation=="duplicate": bad["rows"][-1]=copy.deepcopy(bad["rows"][0])
            if mutation=="wrong-slot": bad["rows"][0]["key"]="central|not-a-frozen-slot|15|x64"
            with self.assertRaises(ValueError): verify_table(self.pins,bad)
    def test_changed_metadata_rejected(self):
        for kind in ("central-url","external-hash","external-current","direct-head"):
            bad=copy.deepcopy(self.table)
            if kind=="central-url": bad["rows"][0]["asset"]["downloadUrl"]="https://example.invalid/not-the-asset.zip"
            if kind=="external-hash":
                r=next(r for r in bad["rows"] if r["status"]=="CURRENT_API_SHA_MATCHES_INTAKE")
                r["asset"]["sha256"]="0"*64
            if kind=="external-current":
                r=next(r for r in bad["rows"] if r["status"]=="CURRENT_API_SHA_MATCHES_INTAKE")
                r["currentMetadata"]["bytes"]+=1
            if kind=="direct-head":
                r=next(r for r in bad["rows"] if r["status"]=="HISTORICAL_SHA_LIVE_SIZE_MATCH")
                r["currentMetadata"]["bytes"]+=1
            with self.assertRaises(ValueError): verify_table(self.pins,bad)
    def test_reviewed_templates_must_be_explicit_and_complete(self):
        for template in ({},{"centralInventory":{"packages":[]},"externalInventory":{"providers":[],"packages":[]}}):
            with self.assertRaises(ValueError):bind_reviewed_templates(self.pins,self.table,template)

if __name__=="__main__":unittest.main()
