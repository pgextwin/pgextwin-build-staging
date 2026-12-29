import copy
import hashlib
import json
import pathlib
import tempfile
import unittest
import materialize_production as materialize

HERE=pathlib.Path(__file__).resolve().parent
SOURCE=HERE/"extension"
CONFIG=json.loads((SOURCE/"central-input.json").read_bytes())

class Tests(unittest.TestCase):
    def test_real_scope_and_toolchain(self):
        self.assertEqual(set(CONFIG["pgVersions"]),{"15","16","17","18"})
        self.assertEqual([CONFIG["rust"],CONFIG["pgrx"],CONFIG["cargoAbout"],CONFIG["cargoDeny"]],
                         ["1.96.0","0.16.1","0.9.3","0.22.3"])
        self.assertEqual(CONFIG["lockPackages"],269)
        self.assertEqual(len(CONFIG["historicalNoticeReceipts"]),5)
        self.assertEqual(materialize.sha((SOURCE/"licenses/LICENSE").read_bytes()),CONFIG["rootLicenseSha256"])
        self.assertEqual(len(CONFIG["inventory"]["possibleNamedPins"]),14)
    def test_adapter_and_notice_route(self):
        a=(SOURCE/"adapter.ps1").read_text()
        n=(SOURCE/"collect-notice.ps1").read_text()
        self.assertIn("$PostgreSqlMajor -notin @(15,16,17,18)",a)
        self.assertIn("'--no-default-features','--features',$feature",a)
        self.assertIn("('--'+$feature)",a)
        self.assertIn("lock changed after package",a)
        self.assertIn("collect-notice.ps1",a)
        self.assertIn("Initialize-MsvcEnvironment",a)
        self.assertIn("'--locked','--offline','--fail'",n)
        self.assertIn("'--exclude-dev','--locked','--offline'",n)
        self.assertIn("$pin.archiveSha256",n)
        self.assertIn("$c.notice.aggregateSha256",n)
        self.assertIn("$c.notice.aboutJsonSha256",n)
    def test_historical_path_replay_without_digest_relaxation(self):
        w=(HERE.parents[1]/".github/workflows/pg_jsonschema-win32-probe.yml").read_text()
        n=(SOURCE/"collect-notice.ps1").read_text()
        self.assertIn("Join-Path $env:RUNNER_TEMP 'bounded-probe-pg_jsonschema'",w)
        self.assertIn("Join-Path $scratch 'source'",w)
        self.assertIn("Join-Path $scratch 'cargo'",w)
        self.assertIn("fetch --depth 1 $checkout "+CONFIG["sourceCommit"],w)
        self.assertIn("-UpstreamDir $src",w)
        self.assertIn("Historical NOTICE scratch must be new",w)
        self.assertIn("$actualAboutCount -ne $c.notice.licenseTexts -or $actualAboutSha -cne $c.notice.aboutJsonSha256",n)
        self.assertIn("$actualAggregateSha -cne $c.notice.aggregateSha256",n)
        self.assertEqual(CONFIG["notice"]["aboutJsonSha256"],"4e1e9aacaf7d75b6985157a9f922966cd094831bd322ef039db4193d351d0384")
        self.assertEqual(CONFIG["notice"]["aggregateSha256"],"dcd07aefd22aed184ba83ba37a68a364da7fda65984c8de198c99a04deac9cb1")
        self.assertEqual(CONFIG["notice"]["licenseTexts"],97)
    def fixture(self,root):
        cfg=copy.deepcopy(CONFIG)
        aggregate=b"synthetic license text\n"
        vendor=b"synthetic upstream license\n"
        cfg["notice"]["aggregateSha256"]=materialize.sha(aggregate)
        cfg["rootLicenseSha256"]=materialize.sha(vendor)
        cfg["inventory"]["possibleNamedPins"]=[]
        for i in range(12):
            name=f"synthetic-{i}-COPYRIGHT";body=str(i).encode()
            pin={"name":name,"bytes":len(body),"sha256":materialize.sha(body),
                 "archiveSha256":"0"*64,"source":"registry:synthetic@1.0.0","path":"COPYRIGHT"}
            cfg["inventory"]["possibleNamedPins"].append(pin);(root/name).write_bytes(body)
        head="a"*40;run="123"
        facts={"candidateHead":head,"runId":run,"pgMajor":18,"target":"x86_64-pc-windows-msvc",
               "feature":"pg18","sourceCommit":cfg["sourceCommit"],"lockSha256":cfg["lockSha256"],
               "lockPackages":269,"rust":cfg["rust"],"about":cfg["cargoAbout"],"deny":cfg["cargoDeny"],
               "licenseTextCount":97,"aboutJsonSha256":cfg["notice"]["aboutJsonSha256"],
               "aggregateSha256":cfg["notice"]["aggregateSha256"],"rootLicenseSha256":cfg["rootLicenseSha256"],
               "aggregateBytes":len(aggregate),"candidatePolicyOnly":True,"rawArchiveUploaded":False,
               "packageUploaded":False,"namedNoticeCount":12,"namedNotices":cfg["inventory"]["possibleNamedPins"]}
        (root/"THIRD_PARTY_NOTICES.txt").write_bytes(aggregate)
        (root/"UPSTREAM-LICENSE").write_bytes(vendor)
        (root/"notice-evidence.json").write_text(json.dumps(facts),encoding="utf-8")
        return cfg,head,run
    def test_exact_evidence_to_existing_build_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            root=pathlib.Path(temp);cfg,head,run=self.fixture(root)
            facts,root_license,members=materialize.verified_inputs(root,cfg,head,run)
            d=materialize.definition(cfg,members)
            self.assertEqual(d["postgresql"]["majors"],[15,16,17,18])
            self.assertEqual(d["build"]["toolchain"],{"kind":"pgrx","pgrxVersion":"0.16.1","rustToolchain":"1.96.0"})
            self.assertEqual(len(d["license"]["files"]),14)
            self.assertEqual(sum("install" in r["targets"] for r in d["packaging"]["files"]),3)
            self.assertEqual(sum("zip" in r["targets"] for r in d["packaging"]["files"])+2,19)
            self.assertEqual(sum(r.get("origin")=="build" for r in d["license"]["files"]),13)
    def test_tampered_aggregate_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=pathlib.Path(temp);cfg,head,run=self.fixture(root)
            (root/"THIRD_PARTY_NOTICES.txt").write_bytes(b"tampered")
            with self.assertRaisesRegex(ValueError,"aggregate"):
                materialize.verified_inputs(root,cfg,head,run)
    def test_unbound_named_file_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=pathlib.Path(temp);cfg,head,run=self.fixture(root)
            (root/"synthetic-0-COPYRIGHT").write_bytes(b"tampered")
            with self.assertRaisesRegex(ValueError,"named notice text"):
                materialize.verified_inputs(root,cfg,head,run)
    def test_wrong_run_and_unexpected_file_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=pathlib.Path(temp);cfg,head,run=self.fixture(root)
            with self.assertRaisesRegex(ValueError,"identity"):
                materialize.verified_inputs(root,cfg,head,"124")
            (root/"unrequested.exe").write_bytes(b"fixture")
            with self.assertRaisesRegex(ValueError,"roster"):
                materialize.verified_inputs(root,cfg,head,run)

if __name__=="__main__":
    unittest.main(verbosity=2)
