import json
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
AUDIT_PATH = os.path.join(HERE, "packageinfo-wording-gap-audit.json")


class TestPackageInfoWordingGapResolution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(AUDIT_PATH, "r", encoding="utf-8") as f:
            cls.audit = json.load(f)

    def _load_package_info(self, ext):
        path = os.path.join(REPO_ROOT, "extensions", ext, "extension.json")
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        pi = data["packaging"]["packageInfo"]
        self.assertIsInstance(pi, list)
        self.assertGreater(len(pi), 0)
        for line in pi:
            self.assertIsInstance(line, str)
            self.assertNotIn("\r", line)
            self.assertNotIn("\n", line)
        return "\n".join(pi)

    def test_wave_extensions_meet_finalize_package_and_unofficial_wording(self):
        required = self.audit["requiredFinalizePackageLabels"]
        for ext in ["plpgsql_check", "rum", "pg_partman", "pg_bigm"]:
            text = self._load_package_info(ext)
            for lbl in required:
                self.assertRegex(text, rf"(?m)^{re.escape(lbl)}\s*:")
            self.assertRegex(text, r"(?m)^License\s*:")
            self.assertIn("unofficial", text.lower(), f"{ext} missing unofficial wording")

    def test_plpgsql_check_license_matches_actual_license_file(self):
        lic_path = os.path.join(REPO_ROOT, "extensions", "plpgsql_check", "licenses", "LICENSE")
        with open(lic_path, "r", encoding="utf-8") as f:
            lic_text = f.read()
        self.assertIn("Permission is hereby granted, free of charge", lic_text)
        pi_text = self._load_package_info("plpgsql_check")
        self.assertIn("MIT (see LICENSE)", pi_text)
        self.assertNotIn("BSD 3-Clause", pi_text)

    def test_numerator_transition_is_1_to_2_of_6(self):
        nt = self.audit["numeratorTransition"]
        self.assertEqual(nt["before"], "1/6")
        self.assertEqual(nt["after"], "2/6")
        self.assertEqual(nt["delta"], 1)

    def test_zero_execution_governance_guards(self):
        gov = self.audit["governance"]
        for k in [
            "formalInclusionExecuted",
            "publicationExecuted",
            "signingExecuted",
            "mergeExecuted",
            "dispatchExecuted",
            "upstreamSent",
            "pr930Restarted",
        ]:
            self.assertIs(gov[k], False)


if __name__ == "__main__":
    unittest.main()
