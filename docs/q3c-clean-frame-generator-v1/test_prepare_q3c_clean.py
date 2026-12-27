#!/usr/bin/env python3
"""Synthetic in-memory checks; no real approvals, dispatch or artifact writes."""
import hashlib
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import prepare_q3c_clean as g

class GenerateTests(unittest.TestCase):
    def test_sdk_measurement(self):
        raw = b"fixture-sdk-not-real"
        metadata = {"pgMajor": 15, "pgVersion": "15.20", "sha256": g.sha(raw), "bytes": len(raw)}
        class Archive:
            def open(self, mode): return io.BytesIO(raw)
        self.assertEqual(g.sdk_facts(15, "15.20", metadata, Archive())["sha256"], g.sha(raw))
        with self.assertRaisesRegex(ValueError, "SDK_METADATA_SLOT_OR_VERSION"):
            g.sdk_facts(16, "16.16", metadata)
        bad = dict(metadata, bytes=1)
        with self.assertRaisesRegex(ValueError, "SDK_ARCHIVE_OBSERVATION_MISMATCH"):
            g.sdk_facts(15, "15.20", bad, Archive())

    def test_generation(self):
        head = "a"*40
        root = Path.cwd().resolve()
        out = root.parent/"q3c-fixture-output"
        controls = [g.PROFILE, g.RECIPE, g.WORKFLOW, "metadata/postgresql.json"] + [
            "scripts/control%02d.py" % i for i in range(31)]
        profile = {"schema":"pgextwin.q3c-corresponding-source/v3",
                   "upstreamCommit":g.Q3C_COMMIT,"correspondingBuildFiles":controls}
        recipe = {"name":"q3c","upstream":{"commit":g.Q3C_COMMIT,"ref":"v2.0.6"},
                  "postgresql":{"majors":[15,16,17,18,19]}}
        versions = {15:"15.20",16:"16.16",17:"17.12",18:"18.7",19:"19.0"}
        pg = {"postgresql":[{"major":m,"minor":v} for m,v in versions.items()]}
        fixtures = {p:("fixture "+p).encode() for p in controls}
        fixtures.update({g.PROFILE:g.canonical(profile),g.RECIPE:g.canonical(recipe),
                         "metadata/postgresql.json":g.canonical(pg)})
        def fake_git(root, *args):
            if args[:2] == ("rev-parse","HEAD"): return (head+"\n").encode()
            if args[0] == "show": return b"2026-12-27\n"
            raise AssertionError(args)
        for major,version in versions.items():
            outputs={}
            meta={"pgMajor":major,"pgVersion":version,"sha256":"b"*64,"bytes":100}
            with patch.object(g,"git",side_effect=fake_git), patch.object(g,"git_bytes",side_effect=lambda root,h,p:fixtures[p]), patch.object(Path,"mkdir"), patch.object(g,"write_exclusive",side_effect=lambda p,b:outputs.update({p.name:b})):
                result=g.prepare(root,head,major,meta,out)
            lock=json.loads(outputs["q3c-control-lock.json"])
            frame=json.loads(outputs["private-frame.json"])
            material=json.loads(outputs["recipe-material.json"])
            self.assertEqual(set(lock["buildFilesSHA256"]),set(controls))
            self.assertEqual(lock["candidateSourceHead"],head)
            self.assertEqual(frame["slot_key"],"q3c|"+str(major))
            self.assertEqual(frame["q3c_control_lock_sha256"],g.sha(outputs["q3c-control-lock.json"]))
            self.assertEqual(frame["effective_recipe_sha256"],g.sha(g.canonical(material)))
            self.assertEqual(frame["candidate_source_head"],head)
            self.assertFalse(result["genuineApprovalCreated"])
            self.assertEqual(result["formalBindingCount"],0)
            self.assertNotIn("approval.json",outputs)
        with patch.object(g,"git",side_effect=fake_git), self.assertRaisesRegex(ValueError,"ACTUAL_NEW_CLEAN_HEAD_REQUIRED"):
            g.prepare(root,"c"*40,15,meta,out)

if __name__ == "__main__":
    unittest.main()
