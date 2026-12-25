#!/usr/bin/env python3
"""Offline synthetic tests for the plpgsql_check component reader only."""
import io
import json
import runpy
import unittest
import zipfile
from pathlib import Path

M = runpy.run_path(str(Path(__file__).with_name("verify-plpgsql-check-final-metadata.py")))

class MemoryZip:
    def __init__(self, raw): self.raw = raw
    def open(self, mode):
        assert mode == "rb"
        return io.BytesIO(self.raw)

def archive(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for path, content in files.items():
            z.writestr(path, content)
    return buf.getvalue()

class ComponentTests(unittest.TestCase):
    def setUp(self):
        self.identity = {
            "packagingCommit": "1" * 40, "buildCommit": "2" * 40,
            "packagingRepository": "fixture/p", "buildRepository": "fixture/b",
            "testedVersion": "15.fixture", "run": 1, "attempt": 1,
        }
        self.files = {
            "LICENSE": b"license fixture", "UPSTREAM-README.md": b"readme fixture",
            "lib/plpgsql_check.dll": b"fixture.dll", "share/extension/plpgsql_check.control": b"fixture.control",
            "share/extension/plpgsql_check--2.12.sql": b"fixture.sql",
        }
        self.row = {"unchangedMembers": {p: M["describe_bytes"](v) for p, v in self.files.items()}}
        self.files["PACKAGE-INFO.txt"] = M["PLPGSQL_DISPLAY"].encode() + b"\r\n"
    def metadata(self):
        a = self.identity
        return {
            "package": {"name": "plpgsql_check", "platform": "windows", "architecture": "x64"},
            "upstream": M["PLPGSQL_SOURCE"],
            "postgresql": {"major": 15, "testedVersion": a["testedVersion"]},
            "source": {"packagingCommit": a["packagingCommit"], "packagingRepository": a["packagingRepository"]},
            "buildInfrastructure": {"commit": a["buildCommit"], "repository": a["buildRepository"]},
            "workflowRun": {"id": a["run"], "attempt": a["attempt"]},
        }
    def inspect(self, changes=None, meta=None):
        files = dict(self.files)
        files["PACKAGE-INFO.json"] = json.dumps(meta if meta is not None else self.metadata()).encode()
        raw = archive(files)
        d = M["describe_bytes"](raw)
        identity = dict(self.identity, zipBytes=d["bytes"], zipSha256=d["sha256"])
        identity.update(changes or {})
        return M["inspect"](MemoryZip(raw), 15, self.row, identity)
    def test_corrected(self):
        v = self.inspect()
        self.assertEqual(v["status"], "MATCH_PLPGSQL_DISPLAY_AND_FIXED_NOTICE")
        self.assertEqual(v["installComparisonToHistoricalReference"], "SAME_MEMBER_PATHS_AND_BYTES")
        self.assertTrue(v["freshSbomAndCurrentRecipeBindingStillRequired"])
        self.assertEqual(v["formalBindingCount"], 0)
    def test_stale_label(self):
        self.files["PACKAGE-INFO.txt"] = b"License:             BSD 3-Clause; see LICENSE"
        with self.assertRaises(ValueError): self.inspect()
    def test_duplicate_label(self):
        self.files["PACKAGE-INFO.txt"] *= 2
        with self.assertRaises(ValueError): self.inspect()
    def test_license_modified(self):
        self.files["LICENSE"] += b"x"
        with self.assertRaises(ValueError): self.inspect()
    def test_readme_missing(self):
        del self.files["UPSTREAM-README.md"]
        with self.assertRaises(ValueError): self.inspect()
    def test_case_duplicate(self):
        self.files["license"] = self.files["LICENSE"]
        with self.assertRaises(ValueError): self.inspect()
    def test_install_changed(self):
        self.files["lib/plpgsql_check.dll"] += b"x"
        self.assertEqual(self.inspect()["installComparisonToHistoricalReference"], "CHANGED_REVIEW_EXISTING_RETEST_RULE")
    def test_required_install_missing(self):
        del self.files["share/extension/plpgsql_check.control"]
        v = self.inspect()
        self.assertEqual(v["installComparisonToHistoricalReference"], "MISSING_REQUIRED_INSTALL_MEMBER_RETURN_TO_PACKAGE_VALIDATOR")
        self.assertEqual(v["missingRequiredInstallMembers"], ["share/extension/plpgsql_check.control"])
    def test_wrong_zip_identity(self):
        with self.assertRaises(ValueError): self.inspect(changes={"zipSha256":"0"*64})
    def test_wrong_major(self):
        m = self.metadata(); m["postgresql"]["major"] = 16
        with self.assertRaises(ValueError): self.inspect(meta=m)
    def test_wrong_source(self):
        m = self.metadata(); m["upstream"] = dict(M["PLPGSQL_SOURCE"], commit="3"*40)
        with self.assertRaises(ValueError): self.inspect(meta=m)
    def test_wrong_commit(self):
        with self.assertRaises(ValueError): self.inspect(changes={"packagingCommit":"4"*40})
    def test_wrong_repo(self):
        with self.assertRaises(ValueError): self.inspect(changes={"buildRepository":"fixture/fork"})
    def test_wrong_attempt(self):
        with self.assertRaises(ValueError): self.inspect(changes={"attempt":2})
    def test_wrong_run(self):
        with self.assertRaises(ValueError): self.inspect(changes={"run":2})
    def test_tampered_fixed_review(self):
        with self.assertRaises(ValueError): M["read_locked_review"](b"{}", 15)

if __name__ == "__main__":
    unittest.main()
