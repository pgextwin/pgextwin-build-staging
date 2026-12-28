import json
import pathlib
import re
import unittest
import urllib.request

PACK_DIR = pathlib.Path(__file__).resolve().parent
PACK_JSON = PACK_DIR / "cli-install-docs-fact-check-direct-apply.json"
PACK_README = PACK_DIR / "README.md"
USER_AGENT = (
    "Mozilla/5.0 (compatible; Google-Agent; "
    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
)


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read().decode("utf-8")


class TestCliInstallDocsFactCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = json.loads(PACK_JSON.read_text(encoding="utf-8"))
        cls.readme_text = PACK_README.read_text(encoding="utf-8")

        # Load upstream direct-apply packs for downstream 1-to-1 match verification
        cls.upstream_packs: dict[int, dict] = {}
        for entry in cls.pack["audited_packs"]:
            if entry["discrepancy_count"] > 0:
                url = (
                    "https://raw.githubusercontent.com/pgextwin/pgextwin-build-staging/"
                    f"{entry['head_sha']}/{entry['pack_path']}"
                )
                cls.upstream_packs[entry["pr"]] = json.loads(fetch_text(url))

        # Load live CLI implementation files from pgextwin/catalog@main
        cls.impl_sources: dict[str, str] = {}
        for item in cls.pack["audited_implementation_files"]:
            url = f"https://raw.githubusercontent.com/{item['repo']}/{item['branch']}/{item['path']}"
            cls.impl_sources[item["path"]] = fetch_text(url)

    def test_01_en_ja_symmetry_and_uncompleted_premise(self) -> None:
        self.assertIs(self.pack["install_completion_claim"], False)
        hunks = self.pack["hunks"]
        self.assertEqual(len(hunks), 6)
        pairs: dict[str, set[str]] = {}
        for h in hunks:
            pairs.setdefault(h["pair_id"], set()).add(h["lang"])
            self.assertNotEqual(h["before_string"], h["after_string"])
        self.assertEqual(len(pairs), 3)
        for pair_id, langs in pairs.items():
            self.assertEqual(langs, {"en", "ja"}, f"Asymmetric pair: {pair_id}")

    def test_02_downstream_before_string_exact_match(self) -> None:
        for h in self.pack["hunks"]:
            upstream = self.upstream_packs[h["upstream_pr"]]
            matched_hunks = [
                uh
                for uh in upstream["hunks"]
                if (uh.get("hunk_id") or uh.get("id")) == h["upstream_hunk_id"]
            ]
            self.assertEqual(
                len(matched_hunks),
                1,
                f"Upstream hunk {h['upstream_hunk_id']} not found in PR #{h['upstream_pr']}",
            )
            upstream_after = matched_hunks[0].get("after_string") or matched_hunks[0].get("after")
            count = upstream_after.count(h["before_string"])
            self.assertEqual(
                count,
                1,
                f"{h['hunk_id']} before_string must match PR #{h['upstream_pr']} "
                f"{h['upstream_hunk_id']} after_string exactly once (got {count})",
            )

    def test_03_live_cli_implementation_facts_verified(self) -> None:
        program_cs = self.impl_sources["dotnet/src/PgExtWin.Cli/Program.cs"]
        install_cmd_cs = self.impl_sources["dotnet/src/PgExtWin.Cli/InstallCommand.cs"]
        install_cand_cs = self.impl_sources["dotnet/src/PgExtWin.Cli/InstallCandidate.cs"]
        plan_res_cs = self.impl_sources["dotnet/src/PgExtWin.Cli/InstallPlanResult.cs"]
        win_apply_cs = self.impl_sources["dotnet/src/PgExtWin.Cli/WindowsProtectedApplyCandidate.cs"]

        # Verify actual CLI flags & help signature
        self.assertIn(
            'pgextwin install NAME --version VERSION --revision NUMBER --pg-config ABSOLUTE_PATH --proof-dir DIR [--apply [--replace]] [--json]',
            program_cs,
        )
        self.assertIn(
            'pgextwin install NAME --version VERSION --revision NUMBER --pg-config ABSOLUTE_PATH --offline (--cache DIR | --bundle DIR) --proof-dir DIR [--apply [--replace]] [--json]',
            program_cs,
        )
        self.assertIn('"--version" or "--revision" or "--pg-config" or "--bundle" or "--cache" or "--proof-dir"', install_cand_cs)
        self.assertNotIn('"--pg-home"', install_cand_cs)

        # Verify JSON vs plain dry-run output
        self.assertIn('Verified plan only:', install_cmd_cs)
        self.assertIn('writer.WriteString("phase", "plan");', plan_res_cs)
        self.assertIn('writer.WriteBoolean("dryRun", true);', plan_res_cs)

        # Verify exit code mapping (Win32Exception -> exit 1 internal_error, InvalidDataException -> exit 5)
        self.assertIn('return Fail(json, verb, 1, "internal_error", "Unexpected internal error.");', program_cs)
        self.assertIn('return Fail(json, verb, 5, "verification_failed"', program_cs)
        self.assertIn('return Fail(json, verb, 6, "local_io_error"', program_cs)
        self.assertIn('throw new Win32Exception(err, "Protected lock acquisition failed.");', win_apply_cs)

    def test_04_fixed_hunks_eliminate_all_invalid_flags_and_mismatches(self) -> None:
        all_after = "\n".join(h["after_string"] for h in self.pack["hunks"])
        self.assertNotIn("--pg-home", all_after)
        self.assertIsNone(re.search(r"pgextwin\s+install[^\n]*--pg\s+\d+", all_after))
        self.assertIsNone(re.search(r"pgextwin\s+install[^\n]*--arch\b", all_after))
        self.assertIn('--pg-config "C:\\Program Files\\PostgreSQL\\18\\bin\\pg_config.exe"', all_after)
        self.assertIn('pgextwin install NAME --version VERSION --revision NUMBER --pg-config ABSOLUTE_PATH --offline (--bundle DIR | --cache DIR) --proof-dir PROOF_DIR --apply', all_after)
        self.assertIn('"phase":"plan"', all_after)
        self.assertIn('"dryRun":true', all_after)
        self.assertIn('internal_error', all_after)

    def test_05_all_seven_packs_accounted_for(self) -> None:
        prs = [p["pr"] for p in self.pack["audited_packs"]]
        self.assertEqual(prs, [1703, 1705, 1707, 1708, 1710, 1711, 1712])

    def test_06_no_private_leak_and_zero_of_one_preserved(self) -> None:
        combined = (PACK_JSON.read_text(encoding="utf-8") + "\n" + self.readme_text).lower()
        for forbidden in ("private-prep", "hold48", "hold-live-01"):
            self.assertNotIn(forbidden, combined)
        self.assertIn("0/1", self.readme_text)
        self.assertIn("5/6", self.readme_text)


if __name__ == "__main__":
    unittest.main()
