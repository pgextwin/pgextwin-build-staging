#!/usr/bin/env python3
"""Exercise the real fixed reference bytes and missing-input/rejection paths."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
import unittest
import materialize_static_license_inputs as supply

def run(source):
    class StaticLicenseInputTests(unittest.TestCase):
        def test_measured_static_refs_and_missing_aggregate(self):
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / "candidate"
                status = supply.materialize(source, out)
                self.assertEqual(status["referenceBytesAvailable"], 13)
                self.assertEqual(status["missing"], ["THIRD_PARTY_NOTICES.txt"])
                self.assertFalse(status["formalPackageReady"])
                self.assertFalse(status["completeStaticLicenseInputs"])
                self.assertEqual(len(json.loads((out / "partial-license-files.json").read_bytes())), 13)
                self.assertEqual(len(list((out / "licenses").iterdir())), 13)
                self.assertFalse((out / "extension.template.with-static-licenses.json").exists())
                self.assertFalse((out / "license-files.json").exists())

        def test_wrong_aggregate_refuses_before_output(self):
            with tempfile.TemporaryDirectory() as tmp:
                x = Path(tmp)
                a = x / "aggregate.txt"
                a.write_bytes(b"not authentic")
                out = x / "candidate"
                with self.assertRaisesRegex(ValueError, "Fixed reference bytes mismatch"):
                    supply.materialize(source, out, a)
                self.assertFalse(out.exists())

        def test_tampered_static_reference_refuses_before_output(self):
            with tempfile.TemporaryDirectory() as tmp:
                x = Path(tmp)
                refs = x / "refs"
                shutil.copytree(supply.HERE / "static-license-references", refs)
                p = refs / "cached-0.46.1-COPYRIGHT"
                p.write_bytes(p.read_bytes() + b"x")
                out = x / "candidate"
                with self.assertRaisesRegex(ValueError, "Fixed reference bytes mismatch"):
                    supply.materialize(source, out, refs=refs)
                self.assertFalse(out.exists())

        def test_no_overwrite(self):
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / "candidate"
                out.mkdir()
                (out / "marker").write_text("unchanged")
                with self.assertRaises(FileExistsError):
                    supply.materialize(source, out)
                self.assertEqual((out / "marker").read_text(), "unchanged")

    return unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(StaticLicenseInputTests))

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path, required=True)
    raise SystemExit(not run(p.parse_args().source).wasSuccessful())
