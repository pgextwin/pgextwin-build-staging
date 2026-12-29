#!/usr/bin/env python3
"""Read the prepared overlay and verify the exact observed inputs mechanically."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
CENTRAL = HERE.parent / "vectorscale-central-win32"
EXT = HERE / "extension"
DECL = json.loads((EXT / "extension.json").read_bytes())
CFG = json.loads((EXT / "adapter-input.json").read_bytes())
INPUT = json.loads((HERE / "execution-input.json").read_bytes())
META = json.loads((CENTRAL / "notice-supply-evidence.json").read_bytes())
NAMED = json.loads((EXT / "named-notices.json").read_bytes())
spec = importlib.util.spec_from_file_location("notice_closure", EXT / "compare-notice-closure.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)


def sha(b):
    return hashlib.sha256(b).hexdigest()


class Tests(unittest.TestCase):
    def test_exact_current_permanent_source_and_ordinary_k4_origin(self):
        body = (CENTRAL / "licenses/THIRD_PARTY_NOTICES.txt").read_bytes()
        self.assertEqual((sha(body), len(body)), (INPUT["persistentNoticeSha256"], INPUT["persistentNoticeBytes"]))
        self.assertEqual(META["licenseReference"]["sha256"], sha(body))
        self.assertEqual(META["licenseReference"]["origin"], "build")
        self.assertIn({"origin": "packaging", "repositoryPath": "licenses/THIRD_PARTY_NOTICES.txt",
                       "sha256": sha(body)}, DECL["license"]["files"])
        self.assertEqual(len(DECL["license"]["files"]), 22)
        self.assertFalse(INPUT["formalInclusionPerformed"])

    def test_real_named_source_bytes_and_existing_build_origin(self):
        self.assertEqual(NAMED["verified"], NAMED["expected"])
        self.assertEqual(NAMED["verified"], 264)
        self.assertEqual(len(NAMED["entries"]), 19)
        self.assertFalse(NAMED["errors"])
        for n in NAMED["entries"]:
            rel = "licenses/" + n["file"]
            b = (EXT / rel).read_bytes()
            self.assertEqual((sha(b), len(b)), (n["sha256"], n["bytes"]))
            self.assertIn({"origin": "build", "repositoryPath": rel, "generatedSource": "buildOutput",
                           "generatedPath": "Release/" + rel, "sha256": sha(b)}, DECL["license"]["files"])

    def test_existing_approved_pg_scope_and_pinned_dependency(self):
        self.assertEqual(DECL["postgresql"]["majors"], [15, 16, 17, 18])
        self.assertEqual(CFG["pgMajors"], [15, 16, 17, 18])
        self.assertEqual(set(CFG["vectorDependencies"]), {"15", "16", "17", "18"})
        self.assertEqual({d["repositoryId"] for d in CFG["vectorDependencies"].values()}, {1512723678})
        self.assertEqual(CFG["expectedGeneratedLockSha256"], META["lockSha256"])
        self.assertEqual(CFG["expectedGeneratedLockBytes"], META["lockBytes"])
        s = (EXT / "adapter.ps1").read_text()
        self.assertIn("$feature='pg'+$PostgreSqlMajor", s)
        self.assertEqual(s.count("'--features',$feature"), 3)
        self.assertIn("--features $feature --filter-platform", s)
        self.assertIn("pgvector prerequisite digest/bytes mismatch", s)

    def test_measured_placement_and_pinned_fixture_unchanged(self):
        rows = DECL["packaging"]["files"]
        self.assertEqual(sum("install" in x["targets"] for x in rows), 3)
        sql = next(x for x in rows if "expectedCount" in x)
        self.assertEqual(sql["expectedCount"], 70)
        self.assertEqual(len(set(sql["requiredMatches"])), 70)
        self.assertEqual(sum(x.get("expectedCount", 1) for x in rows if "install" in x["targets"]), 72)
        self.assertEqual(sum(x.get("expectedCount", 1) for x in rows if "zip" in x["targets"]), 94)
        self.assertFalse(any(x["destination"].startswith("lib/vector.dll") for x in rows))
        for n in ("smoke.sql", "smoke-test.ps1", "functional-cases.json", "test-contract.json"):
            self.assertEqual((EXT / "tests" / n).read_bytes(), (CENTRAL / "tests" / n).read_bytes())

    def test_semantic_byte_check_only_ignores_runner_path_metadata(self):
        body = (CENTRAL / "licenses/THIRD_PARTY_NOTICES.txt").read_bytes()
        original = C.closure(body)
        self.assertEqual(sum(original.values()), 110)
        # The real generated input has paths which depend on the owned runner.
        # This is a test-only in-memory path transform, never a supplied body.
        old = b'bounded-probe-vectorscale'
        self.assertIn(old, body)
        moved = body.replace(old, b'different-owned-root')
        self.assertEqual(C.closure(moved), original)
        self.assertNotEqual(sha(moved), sha(body))
        old_text = b"Licensed under the Apache License"
        self.assertIn(old_text, body)
        changed = body.replace(old_text, b"Changed text under the Apache License", 1)
        self.assertNotEqual(C.closure(changed), original)

    def test_no_direct_build_dispatch_or_release(self):
        self.assertFalse(INPUT["productionDispatchPerformed"])
        self.assertFalse(INPUT["signaturePerformed"])
        self.assertFalse(INPUT["productionZipOrSignatureClaimed"])
        self.assertEqual(INPUT["productionWorkflow"]["inputs"]["pg_majors"], "18")


if __name__ == "__main__":
    unittest.main(verbosity=2)
