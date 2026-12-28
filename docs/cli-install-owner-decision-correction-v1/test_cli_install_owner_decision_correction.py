import json
import pathlib
import re
import subprocess
import unittest
import urllib.request
from collections import defaultdict

PACK_DIR = pathlib.Path(__file__).resolve().parent
PACK_JSON = PACK_DIR / "cli-install-owner-decision-correction.json"
PACK_README = PACK_DIR / "README.md"
USER_AGENT = (
    "Mozilla/5.0 (compatible; Google-Agent; "
    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
)


def load_upstream_1715(sha: str, rel_path: str) -> dict:
    try:
        raw = subprocess.check_output(
            ["git", "show", f"{sha}:{rel_path}"],
            cwd=PACK_DIR.parent.parent,
            text=True,
            stderr=subprocess.DEVNULL,
        )
        return json.loads(raw)
    except Exception:
        url = f"https://raw.githubusercontent.com/pgextwin/pgextwin-build-staging/{sha}/{rel_path}"
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=25) as resp:
            return json.loads(resp.read().decode("utf-8"))


class TestCliInstallOwnerDecisionCorrection(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = json.loads(PACK_JSON.read_text(encoding="utf-8"))
        cls.readme_text = PACK_README.read_text(encoding="utf-8")
        up = cls.pack["upstream_unified_pack"]
        cls.p1715 = load_upstream_1715(up["head_sha"], up["pack_path"])
        cls.u1715 = {h["hunk_id"]: h for h in cls.p1715["hunks"]}

    def test_01_partition_symmetry_and_uncompleted_premise(self) -> None:
        self.assertIs(self.pack["install_completion_claim"], False)
        hunks = self.pack["hunks"]
        retired = self.pack["retired_hunks"]
        no_corr = self.pack["no_correction_needed_hunks"]

        self.assertEqual(len(hunks), 38)
        self.assertEqual(len(retired), 1)
        self.assertEqual(len(no_corr), 24)
        self.assertEqual(len(hunks) + len(retired) + len(no_corr), 63)

        # Partition of all 63 upstream hunks must be exact and disjoint
        covered = (
            {h["upstream_hunk_id"] for h in hunks}
            | {r["upstream_hunk_id"] for r in retired}
            | {n["upstream_hunk_id"] for n in no_corr}
        )
        self.assertEqual(covered, set(self.u1715.keys()))

        # Strict EN/JA pairing on all 38 correction hunks
        pairs: dict[str, set[str]] = defaultdict(set)
        for h in hunks:
            pairs[h["pair_id"]].add(h["lang"])
            self.assertNotEqual(h["before_string"], h["after_string"])
        self.assertEqual(len(pairs), 19)
        for pid, langs in pairs.items():
            self.assertEqual(langs, {"en", "ja"}, f"Asymmetric pair: {pid}")

        # UNIFIED-63 (Program.cs) must be retired because version stays 1.0.0
        self.assertEqual(retired[0]["upstream_hunk_id"], "UNIFIED-63")
        self.assertEqual(retired[0]["target_path"], "dotnet/src/PgExtWin.Cli/Program.cs")

    def test_02_exact_match_against_1715_after_strings(self) -> None:
        for h in self.pack["hunks"]:
            up_hunk = self.u1715[h["upstream_hunk_id"]]
            self.assertEqual(
                h["before_string"],
                up_hunk["after_string"],
                f"{h['hunk_id']} before_string does not match #1715 {h['upstream_hunk_id']} after_string",
            )
            self.assertEqual(h["target_repo"], up_hunk["target_repo"])
            self.assertEqual(h["target_path"], up_hunk["target_path"])

    def test_03_owner_decision_premises_enforced(self) -> None:
        corr_by_uid = {c["upstream_hunk_id"]: c for c in self.pack["hunks"]}
        effective_afters = []
        for h in self.p1715["hunks"]:
            uid = h["hunk_id"]
            if uid == "UNIFIED-63":
                continue
            effective_afters.append(
                corr_by_uid[uid]["after_string"] if uid in corr_by_uid else h["after_string"]
            )
        combined = "\n".join(effective_afters)

        # Forbidden contradicted premises & resolved tokens must be gone
        for forbidden in (
            "{{CLI_INSTALL_RELEASE_TAG}}",
            "{{CLI_INSTALL_VERSION}}",
            "{{SIGNED_FEED_SHA256}}",
            "{{CATALOG_GRANT_FEED_HEAD}}",
            "no legacy attestation pin is used",
            "旧リポジトリの legacy pin は使用しません",
            "re-signed feed",
            "feed 再署名",
            "cli-v1.0.1",
            "windows.2",
        ):
            self.assertNotIn(forbidden, combined, f"Contradicted text still present: {forbidden}")

        # Required Owner Decision anchors must appear
        for required in (
            "1405931353",
            "central-extension-attested.yml",
            "1512723737",
            "production-evidence-46.json",
            "cli-v1.0.0",
            "dfafe08bd54ad2a9d782521d86d7ad0b3bbb094d83b6b2386874c40b05e89fda",
        ):
            self.assertIn(required, combined, f"Missing Owner Decision anchor: {required}")

    def test_04_unchanged_24_hunks_have_zero_contradictions(self) -> None:
        for item in self.pack["no_correction_needed_hunks"]:
            txt = self.u1715[item["upstream_hunk_id"]]["after_string"]
            for forbidden in (
                "{{CLI_INSTALL_RELEASE_TAG}}",
                "{{CLI_INSTALL_VERSION}}",
                "{{SIGNED_FEED_SHA256}}",
                "{{CATALOG_GRANT_FEED_HEAD}}",
                "1512723678",
                "refs/tags/<releaseTag>",
                "cli-v1.0.1",
                "re-signed",
                "再署名",
            ):
                self.assertNotIn(
                    forbidden,
                    txt,
                    f"Unchanged hunk {item['upstream_hunk_id']} unexpectedly contains {forbidden}",
                )

    def test_05_updated_eight_token_map_exact_and_complete(self) -> None:
        declared = {t["token"]: t for t in self.pack["unresolved_tokens"]}
        self.assertEqual(len(declared), 8)
        corr_by_uid = {c["upstream_hunk_id"]: c for c in self.pack["hunks"]}
        actual_hunks: dict[str, list[str]] = defaultdict(list)
        actual_files: dict[str, set[str]] = defaultdict(set)

        for h in self.p1715["hunks"]:
            uid = h["hunk_id"]
            if uid == "UNIFIED-63":
                continue
            eff_after = corr_by_uid[uid]["after_string"] if uid in corr_by_uid else h["after_string"]
            eff_id = corr_by_uid[uid]["hunk_id"] if uid in corr_by_uid else uid
            for tok in sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", eff_after))):
                self.assertIn(tok, declared, f"Undeclared token {tok} in {eff_id}")
                actual_hunks[tok].append(eff_id)
                actual_files[tok].add(f"{h['target_repo']}:{h['target_path']}")

        self.assertEqual(set(declared.keys()), set(actual_hunks.keys()))
        for tok, spec in declared.items():
            self.assertEqual(spec["affected_hunk_ids"], actual_hunks[tok])
            self.assertEqual(spec["affected_hunk_count"], len(actual_hunks[tok]))
            self.assertEqual(spec["affected_files"], sorted(actual_files[tok]))
            self.assertIn(tok, self.readme_text)

    def test_06_no_private_leak_and_zero_of_one_preserved(self) -> None:
        combined = (PACK_JSON.read_text(encoding="utf-8") + "\n" + self.readme_text).lower()
        for forbidden in ("private-prep", "hold48", "hold-live-01"):
            self.assertNotIn(forbidden, combined)
        self.assertIn("0/1", self.readme_text)
        self.assertIn("5/6", self.readme_text)


if __name__ == "__main__":
    unittest.main()
