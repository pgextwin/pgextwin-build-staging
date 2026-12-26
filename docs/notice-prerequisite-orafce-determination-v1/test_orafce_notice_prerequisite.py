import csv
import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "orafce-notice-prerequisite-determination.json"
CSV_PATH = BASE_DIR / "orafce-notice-prerequisite-slots.csv"
README_PATH = BASE_DIR / "README.md"

FORBIDDEN_SUBSTRINGS = [
    "OWNER_PRIVATE_EVIDENCE_STORE",
    "bbcb6e440e",
    "9cad39bc0e",
    "candidate/final-296-v1",
    "98b2e6a9a3823ce136765a99dd03ec967a0fff8e",
    "1717da22",
]

EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


class TestOrafceNoticePrerequisiteDetermination(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        with CSV_PATH.open(encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_increment_and_governance(self):
        inc = self.data["moleculeIncrement"]
        self.assertEqual(inc["delta"], 1)
        self.assertEqual(inc["slotCount"], 5)
        self.assertEqual(
            inc["slotsCovered"],
            ["orafce|15", "orafce|16", "orafce|17", "orafce|18", "orafce|19"],
        )
        self.assertTrue(self.data["headIndependent"])

        gov = self.data["governance"]
        self.assertTrue(gov["publicPrimarySourcesOnly"])
        self.assertTrue(gov["draftPrOnly"])
        self.assertFalse(gov["actualUpstreamSendPerformed"])
        self.assertFalse(gov["formalInclusionOrPublicationPerformed"])
        self.assertFalse(gov["signingOrMergePerformed"])
        self.assertFalse(gov["dispatchPerformed"])
        self.assertFalse(gov["noticeBoundReadyBatchRestarted"])
        self.assertFalse(gov["bridge1033Touched"])
        self.assertFalse(gov["privateMasterTranscribed"])
        self.assertFalse(gov["personalEmailPublished"])

    def test_02_subject_and_license_parity(self):
        subj = self.data["subject"]
        self.assertEqual(subj["extensionName"], "orafce")
        self.assertEqual(subj["upstreamRepository"], "orafce/orafce")
        self.assertEqual(subj["postgresqlMajors"], [15, 16, 17, 18, 19])
        self.assertEqual(
            subj["baseline"]["commit"], "c03eefe5fcfe59c4a5b564676be3ffb33e191e5d"
        )
        self.assertEqual(
            subj["candidate"]["commit"], "273288a02a6996882ff1b32b325241e9c85fc861"
        )
        self.assertEqual(
            subj["candidate"]["candidateHeadOid"],
            "d2f6710d1b4e31255fc3c03c51eda9e2d96464a2",
        )
        self.assertEqual(subj["candidate"]["ciChecksPassed"], 9)
        self.assertEqual(subj["candidate"]["ciChecksTotal"], 9)

        lic = subj["licenseAndNoticeAudit"]
        self.assertEqual(lic["spdx"], "0BSD")
        self.assertEqual(lic["licenseBytes"], 713)
        self.assertEqual(
            lic["licenseSha256"],
            "d4896998c79c09e70cf3404ad6c6b5451b366e049b3f7dc989019e5f86182aeb",
        )
        self.assertTrue(lic["fourWayExactMatch"])
        self.assertFalse(lic["upstreamNoticeFilePresent"])
        self.assertEqual(len(self.data["determination"]["options"]), 2)
        self.assertFalse(self.data["overlapCheck"]["duplicateFound"])

    def test_03_csv_json_parity(self):
        self.assertEqual(len(self.csv_rows), 5)
        majors = [int(r["pg_major"]) for r in self.csv_rows]
        self.assertEqual(majors, [15, 16, 17, 18, 19])
        expected_sha = self.data["subject"]["licenseAndNoticeAudit"]["licenseSha256"]
        for row in self.csv_rows:
            self.assertEqual(row["extension_name"], "orafce")
            self.assertEqual(row["baseline_version"], "4.17.3")
            self.assertEqual(row["candidate_version"], "4.17.4")
            self.assertEqual(row["license_spdx"], "0BSD")
            self.assertEqual(row["license_sha256"], expected_sha)
            self.assertEqual(
                row["recommended_option"], "OPTION_A_HOLD_4_17_3_FOR_NOTICE_WAVE"
            )

    def test_04_no_private_master_leak_and_no_email(self):
        for path in (JSON_PATH, CSV_PATH, README_PATH):
            text = path.read_text(encoding="utf-8")
            for forbidden in FORBIDDEN_SUBSTRINGS:
                self.assertNotIn(forbidden, text, f"Forbidden token in {path.name}")
            self.assertIsNone(
                EMAIL_PATTERN.search(text), f"Email address found in {path.name}"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
