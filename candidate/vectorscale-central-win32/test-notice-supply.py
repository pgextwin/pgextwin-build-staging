#!/usr/bin/env python3
"""Test the existing generated NOTICE handoff with explicitly synthetic bytes."""
import copy
import importlib.util
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("notice_supply", HERE / "notice-supply.py")
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)
BODY = b"NOTICE transfer-only fixture; not a vectorscale license input.\r\n"
PIN = dict(M.PIN, noticeSha256=M.sha(BODY))
HEAD = "1" * 40
RUN_ID = 1


def receipt():
    return {
        "candidateCommit": HEAD, "sourceCommit": PIN["sourceCommit"], "extension": "vectorscale",
        "pgMajor": 18, "stage": "complete", "success": True, "candidateOnly": True,
        "formalInclusion": False, "signature": False,
        "lock": {"sha256": PIN["lockSha256"], "bytes": PIN["lockBytes"],
                 "packages": PIN["lockPackages"], "historicalMatch": True},
        "notices": {"licenseTexts": PIN["licenseTexts"], "noticeSha256": PIN["noticeSha256"],
                    "licenseJsonSha256": "2" * 64},
        "centralContract": {"aggregateSameRunnerSha256": PIN["noticeSha256"],
                            "historicalAggregateNoticeMatch": False, "existingK4": True,
                            "centralResolverUsed": True, "zipCrcPassed": True, "formalPackageReady": False,
                            "formalRedistribution": False, "productionApplied": False,
                            "persistentAggregateSupplied": False, "sourceTextExported": False,
                            "zipUploaded": False, "sameRunnerVerifiedLicenseReferences": 22},
        "zip": {"uploaded": False}, "isolatedCentralAdapter": True, "isolatedCentralSmoke": True,
        "functional": {"serverStopped": True, "txRolledBack": True},
    }


def archive(files):
    f = io.BytesIO()
    with zipfile.ZipFile(f, "w") as z:
        for name, data in files:
            z.writestr(name, data)
    return f.getvalue()


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.owned = self.root / "bounded-probe-vectorscale"
        self.a = self.owned / "central-build/Release/licenses" / M.BODY
        self.b = self.owned / "central-package-stage/licenses" / M.BODY
        for f in (self.a, self.b):
            f.parent.mkdir(parents=True)
            f.write_bytes(BODY)
        self.out = self.root / "vectorscale-notice-supply"
        self.candidate = self.root / "candidate"
        (self.candidate / "licenses").mkdir(parents=True)

    def fit(self):
        r = receipt()
        meta = M.export(self.owned, self.out, r, HEAD, RUN_ID, PIN)
        artifact = archive([(name, (self.out / name).read_bytes()) for name in (M.BODY, M.BINDING)])
        r.update(cleanup=True, noticeSupply={"generatedBodyExported": True, "binding": meta})
        return artifact, r

    def mat(self, artifact, r, **kwargs):
        rec = archive([(M.RECEIPT, M.json_bytes(r))])
        opts = {"head": HEAD, "run_id": RUN_ID, "archive_sha": M.sha(artifact),
                "receipt_sha": M.sha(rec), "candidate_dir": self.candidate, "pin": PIN}
        opts.update(kwargs)
        return M.materialize(artifact, rec, **opts)

    def test_exact_export_and_persistent_replay(self):
        artifact, r = self.fit()
        evidence = self.mat(artifact, r)
        self.assertEqual((self.candidate / "licenses" / M.BODY).read_bytes(), BODY)
        self.assertTrue(evidence["persistentAggregateSupplied"])
        self.assertFalse(evidence["formalRedistribution"])
        self.assertEqual(evidence["licenseReference"]["sha256"], M.sha(BODY))
        self.assertEqual(self.mat(artifact, r), evidence)
        self.assertEqual(json.loads((self.candidate / M.PERSISTENT).read_bytes()), evidence)

    def test_reject_different_adapter_and_stage_bytes(self):
        self.b.write_bytes(BODY + b"x")
        with self.assertRaisesRegex(ValueError, "differs from adapter"):
            M.export(self.owned, self.out, receipt(), HEAD, RUN_ID, PIN)
        self.assertFalse(self.out.exists())

    def test_exact_real_pin_does_not_accept_fixture_or_old_digest(self):
        with self.assertRaisesRegex(ValueError, "measured current bytes"):
            M.binding(receipt(), BODY, HEAD, RUN_ID, M.PIN)
        r = receipt()
        r["notices"]["noticeSha256"] = r["centralContract"]["aggregateSameRunnerSha256"] = PIN["historicalNoticeSha256"]
        with self.assertRaisesRegex(ValueError, "measured current bytes"):
            M.binding(r, BODY, HEAD, RUN_ID, PIN)

    def test_reject_wrong_dispatch_or_artifact_identity(self):
        artifact, r = self.fit()
        with self.assertRaises(ValueError):
            self.mat(artifact, r, head="3" * 40)
        with self.assertRaises(ValueError):
            self.mat(artifact, r, run_id=2)
        with self.assertRaises(ValueError):
            self.mat(artifact, r, archive_sha="0" * 64)

    def test_reject_additional_members_or_changed_binding(self):
        artifact, r = self.fit()
        bad = archive([(M.BODY, BODY), (M.BINDING, M.json_bytes(r["noticeSupply"]["binding"])), ("payload.dll", b"fixture")])
        with self.assertRaisesRegex(ValueError, "artifact members"):
            self.mat(bad, r)
        r["noticeSupply"]["binding"]["noticeBytes"] += 1
        with self.assertRaisesRegex(ValueError, "binding/receipt"):
            self.mat(artifact, r)

    def test_reject_failed_cleanup_and_scope_change(self):
        artifact, r = self.fit()
        r["cleanup"] = False
        with self.assertRaisesRegex(ValueError, "cleanup"):
            self.mat(artifact, r)
        r["cleanup"] = True
        r["centralContract"]["formalRedistribution"] = True
        with self.assertRaisesRegex(ValueError, "candidate scope"):
            self.mat(artifact, r)

    def test_refuse_to_overwrite(self):
        artifact, r = self.fit()
        existing = self.candidate / "licenses" / M.BODY
        existing.write_bytes(b"existing different input")
        with self.assertRaisesRegex(ValueError, "refusing replacement"):
            self.mat(artifact, r)
        self.assertEqual(existing.read_bytes(), b"existing different input")

    def test_workflow_is_opt_in_and_only_license_paths(self):
        w = (HERE.parents[1] / ".github/workflows/vectorscale-win32-probe.yml").read_text()
        self.assertIn("supply_notice:", w)
        self.assertIn("default: false", w)
        self.assertIn("success() && inputs.supply_notice", w)
        self.assertIn("vectorscale-notice-supply/THIRD_PARTY_NOTICES.txt", w)
        self.assertIn("vectorscale-notice-supply/notice-binding.json", w)
        self.assertNotIn("candidate.zip", w)
        self.assertNotIn("contents: write", w)
        self.assertNotIn("id-token: write", w)


if __name__ == "__main__":
    unittest.main(verbosity=2)
