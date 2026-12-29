#!/usr/bin/env python3
"""Run the unchanged K4 verifier with exact fixed source checkouts; originals remain local."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from materialize_upstream_k4 import CONFIG, materialize, verify_sources, HERE, sha

parser = argparse.ArgumentParser()
for p in ("pg-jsonschema-source", "vectorscale-source", "pg-jsonschema-template", "vectorscale-template", "verifier"):
    parser.add_argument("--"+p, type=Path, required=True)
args = parser.parse_args()
TARGETS = {"pg_jsonschema": (args.pg_jsonschema_template, args.pg_jsonschema_source),
           "vectorscale": (args.vectorscale_template, args.vectorscale_source)}

class ExistingK4Tests(unittest.TestCase):
    def check(self, target, count):
        template, source = TARGETS[target]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/"partial"
            result = materialize(target, template, source, args.verifier, root)
            self.assertEqual(result["upstreamReferencesVerified"], count)
            self.assertFalse(result["formalPackageReady"])
            self.assertFalse(result["aggregateNoticeSupplied"])
            self.assertFalse(result["formalTemplateEmitted"])
            self.assertFalse((root/"extension.json").exists())
            self.assertFalse((root/"licenses/THIRD-PARTY-NOTICES.md").exists())
            for r in CONFIG["targets"][target]["refs"]:
                self.assertEqual(sha((root/r["repositoryPath"]).read_bytes()), r["sha256"])

    def test_pg_jsonschema_original(self):
        self.check("pg_jsonschema", 1)

    def test_vectorscale_originals(self):
        self.check("vectorscale", 2)

    def test_tampered_reference_rejected(self):
        target = "vectorscale"
        template, source = TARGETS[target]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(HERE/"upstream-references", root/"upstream-references")
            (root/"upstream-references/vectorscale/NOTICE").write_bytes(b"not the original")
            with self.assertRaises(ValueError):
                verify_sources(target, template, source, root)

    def test_wrong_existing_template_rejected(self):
        target = "pg_jsonschema"
        template, source = TARGETS[target]
        with tempfile.TemporaryDirectory() as tmp:
            wrong = Path(tmp)/"template.json"
            wrong.write_bytes(template.read_bytes()+b"\n")
            with self.assertRaises(ValueError):
                verify_sources(target, wrong, source)

    def test_existing_output_rejected(self):
        template, source = TARGETS["pg_jsonschema"]
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                materialize("pg_jsonschema", template, source, args.verifier, Path(tmp))

if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(ExistingK4Tests))
    raise SystemExit(not result.wasSuccessful())
