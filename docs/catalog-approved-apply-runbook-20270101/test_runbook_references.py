import pathlib
import unittest

DIR = pathlib.Path(__file__).resolve().parent


class TestCatalogApprovedApplyRunbook(unittest.TestCase):
    def setUp(self):
        self.text = (DIR / "README.md").read_text(encoding="utf-8")

    def test_required_order_and_pins_present(self):
        for token in [
            "ea8a8715b4ecfb2584d6df335e077994287a4fce",
            "3f7751cb235c259470e19fb6489c0931fc92d0d0",
            "1ed2bb8b863560cacba4bbbb32f20261e3b47ced",
            "f557310892b297b95f30a2900e434ee7ae6466ba",
            "cb9d76a5d119eda25b56eb12f2e57e18f1fb3c21",
            "251fe0f1d16f5744efa2d09025ca5bee6d89020321385fe4a5028bd06532c1d6",
            "312a5be9e0fbb0023a487de8c6d722a47b6fdb13159004c4ca969da62c798f6f",
            "c1327ca9ecfe6f195bd338526dd83bfd611c395a7b7d2a1d11d5faa40941e1f1",
            "32b5bd438cf630005f3bbb88210293d0d5ac55891a7dabfcf69ff09836bd29f4",
            "combined-2104-2108.patch",
        ]:
            self.assertIn(token, self.text)

    def test_staging_windows_candidate_run_and_artifact_recorded(self):
        for token in [
            "cli-exact-release-candidate-windows.yml",
            "53044230610",
            "1ed2bb8b863560cacba4bbbb32f20261e3b47ced",
            "18362472959",
            "cli-exact-release-windows-candidate-53044230610",
            "4,925,159",
            "sha256:1072122b981164cb56adff24f0d2219d95e634ede69eb4e979639e90a68630a4",
        ]:
            self.assertIn(token, self.text)

    def test_all_16_sha_update_targets_listed(self):
        targets = [
            "README.md",
            "README_ja.md",
            "docs/website/website-copy-en.md",
            "docs/website/website-copy-ja.md",
            "site/en/docs/install.md",
            "site/en/docs/quickstart.md",
            "site/ja/docs/install.md",
            "site/ja/docs/quickstart.md",
            "site/en/index.html",
            "site/en/cli.html",
            "site/ja/index.html",
            "site/ja/cli.html",
            "site/en/docs/install.html",
            "site/en/docs/quickstart.html",
            "site/ja/docs/install.html",
            "site/ja/docs/quickstart.html",
        ]
        for t in targets:
            self.assertIn(f"`{t}`", self.text)
        self.assertIn("bdef87b82d668cbb14696a26a7af1b03e27113c10eb478e080a8f3f09a8d72e9", self.text)

    def test_exe_replacement_rollback_and_live_verification_present(self):
        for token in [
            "gh release download cli-v1.0.0",
            "cli-release.yml",
            "build_only=true",
            "replace_existing=true",
            "git revert -m 1",
            "246e4e08f4a61a69b58d497a9fb383ca078e9cfe",
            "369/369",
            "52/52",
            "https://pgextwin.github.io/catalog/feed/v1/current.json",
            "https://pgextwin.github.io/catalog/grant/v1/current.json",
            "https://pgextwin.github.io/catalog/grant/v2/current.json",
            "cli-production-e2e.yml",
        ]:
            self.assertIn(token, self.text)


if __name__ == "__main__":
    unittest.main()
