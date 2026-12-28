import json
import pathlib
import re
import time
import unittest
import urllib.request

PACK_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = PACK_DIR / "cli-install-final-master-direct-apply.json"
README_PATH = PACK_DIR / "README.md"
USER_AGENT = (
    "Mozilla/5.0 (compatible; Google-Agent; "
    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
)
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def fetch_raw_file(repo: str, branch: str, path: str) -> str:
    url = f"https://raw.githubusercontent.com/{repo}/{branch}/{path}"
    last_err = None
    for attempt in range(3):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read().decode("utf-8")
        except Exception as exc:  # pragma: no cover - transient network retry
            last_err = exc
            time.sleep(0.5 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


class TestCliInstallFinalMasterDirectApply(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.readme_text = README_PATH.read_text(encoding="utf-8")
        cls.raw_json_text = JSON_PATH.read_text(encoding="utf-8")

    def test_01_schema_counts_and_en_ja_symmetry(self) -> None:
        d = self.data
        self.assertEqual(d["pack_id"], "cli-install-final-master-direct-apply-v1")
        self.assertEqual(d["status"], "final-direct-apply-input-only")
        self.assertIs(d["install_completion_claim"], False)

        hunks = d["hunks"]
        self.assertEqual(len(hunks), 60)

        en_hunks = [h for h in hunks if h["lang"] == "en"]
        ja_hunks = [h for h in hunks if h["lang"] == "ja"]
        self.assertEqual(len(en_hunks), 30)
        self.assertEqual(len(ja_hunks), 30)

        pair_langs = {}
        for h in hunks:
            pair_langs.setdefault(h["pair_id"], set()).add(h["lang"])
        self.assertEqual(len(pair_langs), 30)
        for pid, langs in pair_langs.items():
            self.assertEqual(langs, {"en", "ja"}, f"Asymmetric pair: {pid}")

        unique_files = {(h["target_repo"], h["target_path"]) for h in hunks}
        self.assertEqual(len(unique_files), 44)

        repos = {}
        statuses = {}
        for h in hunks:
            repos[h["target_repo"]] = repos.get(h["target_repo"], 0) + 1
            statuses[h["owner_decision_status"]] = statuses.get(h["owner_decision_status"], 0) + 1
            self.assertNotIn("Program.cs", h["target_path"])
        self.assertEqual(repos, {"pgextwin/catalog": 52, "pgextwin/build": 8})
        self.assertEqual(statuses, {"corrected_by_1716": 36, "verified_unchanged_by_1716": 24})

        retired = d["zero_duplication_audit_against_10_prior_prs"]["retired_hunks_excluded"]
        self.assertEqual([r["upstream_hunk_id"] for r in retired], ["UNIFIED-19", "UNIFIED-20", "UNIFIED-63"])

    def test_02_all_60_before_strings_match_live_main_once_without_overlap(self) -> None:
        by_file = {}
        for h in self.data["hunks"]:
            key = (h["target_repo"], h["target_branch"], h["target_path"])
            by_file.setdefault(key, []).append(h)

        for (repo, branch, path), file_hunks in sorted(by_file.items()):
            content = fetch_raw_file(repo, branch, path)
            spans = []
            for h in file_hunks:
                before = h["before_string"]
                count = content.count(before)
                self.assertEqual(
                    count,
                    1,
                    f"{h['hunk_id']} ({repo}:{path}) expected 1 live match, got {count}",
                )
                self.assertNotEqual(
                    before,
                    h["after_string"],
                    f"{h['hunk_id']} has no-op before==after",
                )
                start = content.index(before)
                spans.append((start, start + len(before), h["hunk_id"]))

            spans.sort()
            for idx in range(len(spans) - 1):
                cur_start, cur_end, cur_id = spans[idx]
                nxt_start, nxt_end, nxt_id = spans[idx + 1]
                self.assertLessEqual(
                    cur_end,
                    nxt_start,
                    f"Overlapping spans in {repo}:{path}: {cur_id}({cur_start},{cur_end}) vs {nxt_id}({nxt_start},{nxt_end})",
                )

    def test_03_unresolved_tokens_exact_match_and_dry_run_substitution(self) -> None:
        tokens_meta = self.data["unresolved_tokens"]
        self.assertEqual(len(tokens_meta), 8)
        expected_tokens = {
            "{{CLI_INSTALL_SHA256}}",
            "{{PRODUCTION_EVIDENCE_46_SHA256}}",
            "{{INSTALL_APPROVAL_WORKFLOW}}",
            "{{INSTALL_BUILD_WORKFLOW}}",
            "{{INSTALL_SEQUENCE_FLOOR}}",
            "{{CATALOG_GRANT_HEAD}}",
            "{{HYPOPG_PG18_VERSION}}",
            "{{HYPOPG_PG18_REVISION}}",
        }
        actual_tokens = {t["token"] for t in tokens_meta}
        self.assertEqual(actual_tokens, expected_tokens)

        observed_hunks = {t: [] for t in expected_tokens}
        observed_files = {t: set() for t in expected_tokens}

        sample_values = {
            "{{CLI_INSTALL_SHA256}}": "a" * 64,
            "{{PRODUCTION_EVIDENCE_46_SHA256}}": "b" * 64,
            "{{INSTALL_APPROVAL_WORKFLOW}}": "central-install-grant-approve.yml",
            "{{INSTALL_BUILD_WORKFLOW}}": "central-extension-release.yml",
            "{{INSTALL_SEQUENCE_FLOOR}}": "1",
            "{{CATALOG_GRANT_HEAD}}": "c" * 40,
            "{{HYPOPG_PG18_VERSION}}": "1.4.6",
            "{{HYPOPG_PG18_REVISION}}": "1",
        }

        for h in self.data["hunks"]:
            found = set(TOKEN_RE.findall(h["after_string"]))
            self.assertEqual(found, set(h["tokens_used"]), f"Token mismatch in {h['hunk_id']}")
            for tok in found:
                self.assertIn(tok, expected_tokens, f"Unknown token {tok} in {h['hunk_id']}")
                observed_hunks[tok].append(h["hunk_id"])
                observed_files[tok].add(f"{h['target_repo']}:{h['target_path']}")

            rendered = h["after_string"]
            for k, v in sample_values.items():
                rendered = rendered.replace(k, v)
            leftover = TOKEN_RE.findall(rendered)
            self.assertEqual(leftover, [], f"Unresolved tokens remain in {h['hunk_id']}: {leftover}")

        for entry in tokens_meta:
            tok = entry["token"]
            self.assertEqual(entry["affected_hunk_ids"], observed_hunks[tok], f"Hunk list mismatch for {tok}")
            self.assertEqual(entry["affected_hunk_count"], len(observed_hunks[tok]), f"Count mismatch for {tok}")
            self.assertEqual(entry["affected_files"], sorted(observed_files[tok]), f"Files mismatch for {tok}")

    def test_04_sha256_sync_matrix_and_4_phase_apply_order(self) -> None:
        matrix = self.data["sha256_sync_matrix"]
        self.assertEqual(len(matrix), 5)
        surfaces = [m["surface"] for m in matrix]
        self.assertEqual(
            surfaces,
            [
                "SHA256SUMS",
                "Public Docs (EN/JA)",
                "Catalog Feed & Grant Metadata",
                "Scoop Manifest Input",
                "WinGet Manifest Input",
            ],
        )
        self.assertIn("SHA256SUMS.txt", matrix[0]["target_path"])
        self.assertEqual(len(matrix[1]["target_path"]), 10)
        self.assertIn(
            "dfafe08bd54ad2a9d782521d86d7ad0b3bbb094d83b6b2386874c40b05e89fda",
            matrix[2]["field_or_line"],
        )
        self.assertIn("pgextwin.json", matrix[3]["target_path"])
        self.assertEqual(matrix[3]["token"], "{{CLI_INSTALL_SHA256}}")
        self.assertIn("pgextwin.pgextwin.installer.yaml", matrix[4]["target_path"])
        self.assertIn("{{CLI_INSTALL_SHA256_UPPER}}", matrix[4]["token"])
        self.assertIn("UPPERCASE", matrix[4]["casing"])

        phases = self.data["execution_apply_order"]
        self.assertEqual([p["phase"] for p in phases], ["Phase 1", "Phase 2", "Phase 3", "Phase 4"])
        phase_tokens = set()
        for p in phases:
            phase_tokens.update(p["tokens_resolved_in_phase"])
        self.assertEqual(phase_tokens, {t["token"] for t in self.data["unresolved_tokens"]})

    def test_05_zero_duplication_vs_10_prior_prs_and_owner_decision_invariants(self) -> None:
        audit = self.data["zero_duplication_audit_against_10_prior_prs"]
        self.assertEqual(audit["staging_directory_overlap_count"], 0)
        self.assertEqual(audit["internal_duplicate_hunk_count"], 0)
        self.assertEqual(audit["live_main_span_overlap_count"], 0)

        prior_prs = audit["prior_prs_checked"]
        self.assertEqual(
            [p["pr"] for p in prior_prs],
            [1703, 1705, 1707, 1708, 1710, 1711, 1712, 1713, 1715, 1716],
        )
        new_dir = audit["new_staging_directory"]
        prior_dirs = {p["dir"] for p in prior_prs}
        self.assertNotIn(new_dir, prior_dirs)
        self.assertEqual(len(prior_dirs), 10)

        seen_keys = set()
        all_after = []
        for h in self.data["hunks"]:
            key = (h["target_repo"], h["target_path"], h["before_string"])
            self.assertNotIn(key, seen_keys, f"Duplicate hunk key in {h['hunk_id']}")
            seen_keys.add(key)
            all_after.append(h["after_string"])

        joined_after = "\n".join(all_after)
        for required in [
            "1405931353",
            "central-extension-attested.yml",
            "1512723737",
            "production-evidence-46.json",
            "cli-v1.0.0",
            "dfafe08bd54ad2a9d782521d86d7ad0b3bbb094d83b6b2386874c40b05e89fda",
        ]:
            self.assertIn(required, joined_after, f"Owner Decision invariant missing: {required}")

        for forbidden in ["cli-v1.0.1", "--pg-home", "re-signed feed", "windows.2"]:
            self.assertNotIn(forbidden, joined_after, f"Stale forbidden phrase leaked: {forbidden}")

    def test_06_no_private_prep_leak_and_production_counters_preserved(self) -> None:
        combined = (self.raw_json_text + "\n" + self.readme_text).lower()
        for forbidden in ["private-prep", "hold48", "hold_48"]:
            self.assertNotIn(forbidden, combined, f"Forbidden private marker found: {forbidden}")

        self.assertIn("5/6", self.data["production_cli_status"]["completed_commands"])
        self.assertIn("0/1", self.data["production_cli_status"]["install_status"])
        self.assertIn("5/6", self.readme_text)
        self.assertIn("0/1", self.readme_text)


if __name__ == "__main__":
    unittest.main()
