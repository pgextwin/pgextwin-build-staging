import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
PATCH_FILE = PACK_DIR / "catalog-pr33-step6.patch"
MANIFEST_FILE = PACK_DIR / "step6-catalog-apply-patch-direct-input.json"
DOC_FILE = PACK_DIR / "STEP6-CATALOG-APPLY-PATCH-DIRECT-INPUT.md"

EXPECTED_TARGET_FILES = [
    "docs/website/in-progress-candidate/en/in-progress.html",
    "docs/website/in-progress-candidate/ja/in-progress.html",
    "site/data/in-progress-candidate.json",
    "site/data/not-included.json",
    "site/en/not-included.html",
    "site/ja/not-included.html",
    "tools/site/build_site.py",
    "tools/site/render_in_progress_candidate.py",
    "tools/site/test_in_progress_candidate.py",
    "tools/site/test_not_included_classification.py",
]

STRICT_FORBIDDEN = ("PRIVATE_MASTER", "private_master", "HOLD-GROUP-", "TBD", "TODO", "FIXME")
PUBLIC_ONLY_FORBIDDEN = ("hold48", "private-prep")


class TestStep6CatalogApplyPatchDirectInput(unittest.TestCase):
    def test_patch_integrity_and_target_paths(self):
        self.assertTrue(PATCH_FILE.is_file(), "catalog-pr33-step6.patch must exist")
        manifest = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
        patch_bytes = PATCH_FILE.read_bytes()
        patch_text = patch_bytes.decode("utf-8")

        sha = hashlib.sha256(patch_bytes).hexdigest()
        self.assertEqual(sha, manifest["patchArtifact"]["sha256"])
        self.assertEqual(len(patch_bytes), manifest["patchArtifact"]["bytes"])
        self.assertEqual(len(patch_text.splitlines()), manifest["patchArtifact"]["lines"])

        headers = re.findall(r"^diff --git a/(.+?) b/(.+)$", patch_text, flags=re.MULTILINE)
        actual_paths = [b for _, b in headers]
        self.assertEqual(actual_paths, EXPECTED_TARGET_FILES)
        self.assertEqual(len(actual_paths), manifest["patchArtifact"]["fileCount"])

        additions = sum(
            1
            for line in patch_text.splitlines()
            if line.startswith("+") and not line.startswith("+++")
        )
        deletions = sum(
            1
            for line in patch_text.splitlines()
            if line.startswith("-") and not line.startswith("---")
        )
        self.assertEqual(additions, manifest["patchArtifact"]["additions"])
        self.assertEqual(deletions, manifest["patchArtifact"]["deletions"])

    def test_manifest_safety_guards_and_counts(self):
        manifest = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
        guards = manifest["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertFalse(guards["published"])
        self.assertFalse(guards["merged"])
        self.assertFalse(guards["formallyIncluded"])
        self.assertFalse(guards["signed"])
        self.assertFalse(guards["sendUpstream"])
        self.assertFalse(guards["containsPrivateMaster"])

        self.assertEqual(manifest["progressDelta"]["directInput"]["before"], "0/2")
        self.assertEqual(manifest["progressDelta"]["directInput"]["after"], "2/2")
        self.assertEqual(len(manifest["directInputItems"]), 2)
        self.assertEqual(
            [item["id"] for item in manifest["directInputItems"]],
            ["STEP6-PATCH-01", "STEP6-PATCH-02"],
        )

        cats = manifest["enJaCoverage"]["categories"]
        self.assertEqual(len(cats["in-progress"]), 10)
        self.assertEqual(len(cats["planned"]), 7)
        self.assertEqual(len(cats["ineligible-by-terms"]), 5)
        self.assertEqual(len(cats["out-of-scope"]), 8)

        all_ids = [item_id for group in cats.values() for item_id in group]
        self.assertEqual(len(all_ids), 30)
        self.assertEqual(len(set(all_ids)), 30)
        self.assertGreaterEqual(len(manifest["unverifiedItems"]), 5)

    def test_markdown_doc_references_and_sections(self):
        doc = DOC_FILE.read_text(encoding="utf-8")
        manifest = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))

        for required in [
            "pgextwin/pgextwin-build-staging#1850",
            "pgextwin/catalog#33",
            "pgextwin/catalog#32",
            "STEP6-PATCH-01",
            "STEP6-PATCH-02",
            manifest["patchArtifact"]["sha256"],
            "git apply --check",
            "build_site.py --check",
            "リンク切れ確認方法",
            "未検証事項",
        ]:
            self.assertIn(required, doc, f"Missing required text in doc: {required}")

        for path in EXPECTED_TARGET_FILES:
            self.assertIn(path, doc, f"Missing target path in doc: {path}")

    def test_no_mojibake_or_private_leaks(self):
        for file_path in (MANIFEST_FILE, DOC_FILE):
            text = file_path.read_text(encoding="utf-8")
            self.assertNotIn("\ufffd", text, f"Mojibake found in {file_path.name}")
            for token in STRICT_FORBIDDEN + PUBLIC_ONLY_FORBIDDEN:
                self.assertNotIn(
                    token.lower(),
                    text.lower(),
                    f"Forbidden token {token!r} found in {file_path.name}",
                )

        # Verify patch itself has no mojibake and no forbidden tokens outside test_in_progress_candidate.py's FORBIDDEN tuple
        patch_text = PATCH_FILE.read_text(encoding="utf-8")
        self.assertNotIn("\ufffd", patch_text)
        current_file = None
        for lineno, line in enumerate(patch_text.splitlines(), start=1):
            if line.startswith("diff --git "):
                m = re.match(r"diff --git a/(.+?) b/(.+)", line)
                current_file = m.group(2) if m else None
                continue
            if current_file == "tools/site/test_in_progress_candidate.py" and "FORBIDDEN = (" in line:
                continue
            for token in STRICT_FORBIDDEN + PUBLIC_ONLY_FORBIDDEN:
                self.assertNotIn(
                    token.lower(),
                    line.lower(),
                    f"Forbidden token {token!r} found in patch line {lineno} ({current_file})",
                )


if __name__ == "__main__":
    unittest.main()
