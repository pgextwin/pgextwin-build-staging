import json
from pathlib import Path
import re
import unittest


PACK_DIR = Path(__file__).resolve().parent
README_PATH = PACK_DIR / "README.md"
WINGET_PATH = PACK_DIR / "SEO-4-WINGET-SUBMISSION-FINAL.md"
SCOOP_PATH = PACK_DIR / "SEO-5-SCOOP-SUBMISSION-FINAL.md"
AWESOME_PATH = PACK_DIR / "SEO-6-AWESOME-POSTGRES-SUBMISSION-FINAL.md"
MANIFEST_PATH = PACK_DIR / "seo-submission-copy-final-manifest.json"


def extract_fenced_blocks(markdown: str, lang: str) -> list[str]:
    pattern = re.compile(rf"```{re.escape(lang)}\n(.*?)\n```", re.DOTALL)
    return pattern.findall(markdown)


class TestSeoSubmissionCopyFinalPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.winget = WINGET_PATH.read_text(encoding="utf-8")
        cls.scoop = SCOOP_PATH.read_text(encoding="utf-8")
        cls.awesome = AWESOME_PATH.read_text(encoding="utf-8")
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_winget_three_manifests_and_no_stale_1_6_0_manifest_version(self) -> None:
        yaml_blocks = extract_fenced_blocks(self.winget, "yaml")
        self.assertEqual(len(yaml_blocks), 3, "winget must provide 3 multi-file YAML manifests")
        joined = "\n".join(yaml_blocks)
        for token in (
            "PackageIdentifier: pgextwin.pgextwin",
            'ManifestVersion: "{{WINGET_MANIFEST_VERSION}}"',
            "InstallerType: portable",
            "https://pgextwin.github.io/catalog/",
            "https://github.com/pgextwin/catalog",
        ):
            self.assertIn(token, joined)
        self.assertNotIn("ManifestVersion: 1.6.0", joined)
        self.assertIn("New package: pgextwin.pgextwin version {{CLI_VERSION}}", self.winget)

    def test_scoop_manifest_json_valid_and_both_paths_present(self) -> None:
        json_blocks = extract_fenced_blocks(self.scoop, "json")
        self.assertEqual(len(json_blocks), 1, "Scoop must include 1 bucket/pgextwin.json block")
        parsed = json.loads(json_blocks[0])
        self.assertEqual(parsed["homepage"], "https://pgextwin.github.io/catalog/")
        self.assertEqual(parsed["bin"], "pgextwin.exe")
        self.assertEqual(parsed["version"], "{{CLI_VERSION}}")
        self.assertEqual(parsed["architecture"]["64bit"]["hash"], "{{CLI_SHA256}}")
        self.assertIn("scoop-bucket", self.scoop)
        self.assertIn("pgextwin/scoop-pgextwin", self.scoop)
        self.assertIn("ScoopInstaller/Main", self.scoop)
        self.assertIn(">= 500 stars", self.scoop)

    def test_awesome_postgres_single_line_and_policy_checks(self) -> None:
        self.assertIn("dhamaniasad/awesome-postgres", self.awesome)
        self.assertIn("### CLI", self.awesome)
        self.assertIn("Add pgextwin to CLI", self.awesome)
        self.assertIn(
            "* [pgextwin](https://pgextwin.github.io/catalog/) - Unofficial Windows x64 CLI",
            self.awesome,
        )
        self.assertIn("CONTRIBUTING.md", self.awesome)

    def test_manifest_numerators_and_no_external_submission(self) -> None:
        self.assertFalse(self.manifest["external_submitted"])
        self.assertEqual(len(self.manifest["prepared_channels"]), 3)
        self.assertEqual(len(self.manifest["non_pre_preparable_ui_channels"]), 3)
        for ch in self.manifest["prepared_channels"]:
            self.assertTrue(ch["ready"])
            self.assertFalse(ch["submitted"])
        mv = self.manifest["numerator_movement"]
        self.assertEqual(mv["seo_submission_copy_ready_before"], "0/6")
        self.assertEqual(mv["seo_submission_copy_ready_after"], "3/6")
        unchanged = self.manifest["real_process_numerators_unchanged"]
        self.assertEqual(unchanged["seo_external_measures_executed"], "0/6")
        self.assertEqual(unchanged["g1_exact_target_final_confirmation"], "0/1")
        self.assertEqual(unchanged["phase_b_repos"], "0/2")
        self.assertEqual(unchanged["upstream_approval"], "0/79")
        self.assertEqual(unchanged["upstream_sent"], "0/79")


if __name__ == "__main__":
    unittest.main()
