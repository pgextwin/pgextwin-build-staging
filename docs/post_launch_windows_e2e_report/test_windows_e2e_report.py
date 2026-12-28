from pathlib import Path
import unittest

BASE_DIR = Path(__file__).resolve().parent


class TestWindowsE2EReport(unittest.TestCase):
    def test_verified_hashes_and_sizes_present_in_en_and_ja(self):
        required = (
            "c83dbc86efda9b4ec965127f636fbdaff1ee578eec33d05376ac1736d17f8233",
            "f887ec27d5080432125db6311b227439c3fae522080116127c90ebc1ae3fa09b",
            "dfafe08bd54ad2a9d782521d86d7ad0b3bbb094d83b6b2386874c40b05e89fda",
            "b123198dd1f56d54359d6e197aba258e2aa96d87866a11613eea1f2a0e26726b",
            "9,881,600",
            "1,421,486",
            "123,574",
            "https://pgextwin.github.io/catalog/feed/v1/current.json",
        )
        for fname in ("report-en.md", "report-ja.md"):
            text = (BASE_DIR / fname).read_text(encoding="utf-8")
            for token in required:
                self.assertIn(token, text, f"Missing {token!r} in {fname}")

    def test_windows_unavailability_explicitly_stated(self):
        en = (BASE_DIR / "report-en.md").read_text(encoding="utf-8")
        ja = (BASE_DIR / "report-ja.md").read_text(encoding="utf-8")
        self.assertIn("0/1", en)
        self.assertIn("No Windows x64 host available", en)
        self.assertIn("0/1", ja)
        self.assertIn("Windows x64 実機なし", ja)

    def test_no_private_prep_or_stale_leaks(self):
        forbidden = ("private-prep", "hold48", "noindex", "private preview", "G-XXXXXXXX")
        for path in BASE_DIR.iterdir():
            if path.suffix == ".md":
                text = path.read_text(encoding="utf-8")
                for word in forbidden:
                    self.assertNotIn(word, text, f"Unexpected {word!r} in {path.name}")


if __name__ == "__main__":
    unittest.main()
