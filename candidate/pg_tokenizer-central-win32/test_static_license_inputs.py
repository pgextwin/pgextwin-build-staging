import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path
import importlib.util

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("verify", HERE / "verify-static-license-inputs.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class StaticLicenseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "candidate"
        shutil.copytree(HERE, self.root)
        self.upstream = Path(self.tmp.name) / "upstream-LICENSE"
        shutil.copyfile(self.root / "licenses/LICENSE", self.upstream)

    def package(self, bad=False):
        p = Path(self.tmp.name) / "candidate.zip"
        with zipfile.ZipFile(p, "w") as z:
            z.write(self.root / "licenses/LICENSE", "LICENSE")
            if bad:
                z.writestr("THIRD-PARTY-NOTICES.md", "wrong")
            else:
                z.write(self.root / "licenses/THIRD-PARTY-NOTICES.md", "THIRD-PARTY-NOTICES.md")
        return p

    def test_static_refs(self):
        self.assertEqual(module.verify(self.root, self.upstream)["staticReferenceChecks"], 2)

    def test_zip_refs(self):
        self.assertEqual(module.verify(self.root, self.upstream, self.package())["zipReferenceChecks"], 2)

    def test_zip_mismatch(self):
        with self.assertRaises(ValueError):
            module.verify(self.root, self.upstream, self.package(True))

    def test_reference_mismatch(self):
        p = self.root / "licenses/THIRD-PARTY-NOTICES.md"
        p.write_bytes(p.read_bytes() + b"x")
        with self.assertRaises(ValueError):
            module.verify(self.root, self.upstream)

if __name__ == "__main__":
    unittest.main()
