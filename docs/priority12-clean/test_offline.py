"""Replay with python3 test_offline.py CLEAN_ROOT [artifact-names.txt]."""
import json
import sys
from pathlib import Path
import unittest

root = Path(sys.argv[1])
snapshot = json.loads(Path(__file__).with_name("manifest.json").read_text())


class Audit(unittest.TestCase):
    def test_inputs(self):
        workflow = (root / ".github/workflows/build-extension.yml").read_text()
        for token in ("      extension:", "      pg_majors:", "validate-package-metadata.py",
                      "validate-sbom.py", "dist/*.zip.sha256", "dist/*.spdx.json",
                      "extension_name }}-pg${{ matrix.major }}-windows-x64"):
            self.assertIn(token, workflow)
        expected = []
        for name in ("pg_cron", "pg_partman", "pgfr_record"):
            folder = root / "extensions" / name
            config = json.loads((folder / "extension.json").read_text())
            for major in range(15, 19):
                self.assertIn(major, config["postgresql"]["majors"])
                needs = {"pg_cron": [f"notice:pg_cron|{major}"],
                         "pg_partman": [],
                         "pgfr_record": [f"pg_cron|{major}", f"sdk:{major}"]}
                expected.append(dict(extension=name, pg_majors=str(major),
                                     artifact=f"{name}-pg{major}-windows-x64",
                                     requires=needs[name], productionReady=False))
        self.assertEqual(snapshot["slots"], expected)

    def test_runtime(self):
        driver = (root / "scripts/invoke-central-build.ps1").read_text()
        self.assertIn("$dependencyExtensions = @('pgfr_record',", driver)
        self.assertIn("throw 'DEPENDENCY_RUNTIME_HOLD:", driver)
        for name in ("pg_cron", "pg_partman", "pgfr_record"):
            smoke = (root / "extensions" / name / "tests/smoke-test.ps1").read_text()
            self.assertEqual("throw 'DEPENDENCY_RUNTIME_HOLD:" in smoke, name == "pgfr_record")

    @unittest.skipUnless(len(sys.argv) == 3, "provide one clean artifact name per line")
    def test_inventory(self):
        names = Path(sys.argv[2]).read_text().splitlines()
        self.assertTrue(names)
        self.assertFalse(set(names).intersection(row["artifact"] for row in snapshot["slots"]),
                         "New candidate found. Review its run and package before crediting.")


if __name__ == "__main__":
    unittest.main(argv=sys.argv[:1])
