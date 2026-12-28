import json
import pathlib
import re
import unittest
import urllib.request
from collections import defaultdict

PACK_DIR = pathlib.Path(__file__).resolve().parent
PACK_JSON = PACK_DIR / "cli-install-unified-direct-apply.json"
PACK_README = PACK_DIR / "README.md"
USER_AGENT = (
    "Mozilla/5.0 (compatible; Google-Agent; "
    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
)


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read().decode("utf-8")


class TestCliInstallUnifiedDirectApply(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = json.loads(PACK_JSON.read_text(encoding="utf-8"))
        cls.readme_text = PACK_README.read_text(encoding="utf-8")
        cls.raw_cache: dict[tuple[str, str], str] = {}
        for h in cls.pack["hunks"]:
            key = (h["target_repo"], h["target_path"])
            if key not in cls.raw_cache:
                url = f"https://raw.githubusercontent.com/{h['target_repo']}/{h['target_branch']}/{h['target_path']}"
                cls.raw_cache[key] = fetch_text(url)

    def test_01_deduplication_and_en_ja_symmetry(self) -> None:
        self.assertIs(self.pack["install_completion_claim"], False)
        summary = self.pack["deduplication_summary"]
        hunks = self.pack["hunks"]
        self.assertEqual(len(hunks), 63)
        self.assertEqual(summary["raw_hunks_across_8_source_prs"] - summary["superseded_or_folded_hunks_removed"], 63)
        self.assertEqual(len({h["hunk_id"] for h in hunks}), 63)

        doc_hunks = [h for h in hunks if h["lang"] in ("en", "ja")]
        code_hunks = [h for h in hunks if h["lang"] == "code"]
        self.assertEqual(len(doc_hunks), 62)
        self.assertEqual(len(code_hunks), 1)
        self.assertEqual(code_hunks[0]["target_path"], "dotnet/src/PgExtWin.Cli/Program.cs")

        pairs: dict[str, set[str]] = defaultdict(set)
        for h in doc_hunks:
            pairs[h["pair_id"]].add(h["lang"])
            self.assertNotEqual(h["before_string"], h["after_string"])
        self.assertEqual(len(pairs), 31)
        for pair_id, langs in pairs.items():
            self.assertEqual(langs, {"en", "ja"}, f"Asymmetric pair: {pair_id}")

        self.assertEqual(len(self.raw_cache), 45)

    def test_02_all_63_hunks_match_live_main_1to1_without_overlap(self) -> None:
        spans_by_file: dict[tuple[str, str], list[tuple[int, int, str]]] = defaultdict(list)
        for h in self.pack["hunks"]:
            key = (h["target_repo"], h["target_path"])
            live_text = self.raw_cache[key]
            count = live_text.count(h["before_string"])
            self.assertEqual(
                count,
                1,
                f"{h['hunk_id']} must match live main exactly once (got {count}) in {key}",
            )
            start = live_text.index(h["before_string"])
            end = start + len(h["before_string"])
            for s0, e0, hid0 in spans_by_file[key]:
                self.assertTrue(
                    end <= s0 or start >= e0,
                    f"Overlapping hunks in {key}: {h['hunk_id']} ({start}-{end}) vs {hid0} ({s0}-{e0})",
                )
            spans_by_file[key].append((start, end, h["hunk_id"]))

    def test_03_token_to_hunk_mapping_exact_and_substitution_complete(self) -> None:
        declared = {t["token"]: t for t in self.pack["unresolved_tokens"]}
        self.assertEqual(len(declared), 10)

        actual_hunks: dict[str, list[str]] = defaultdict(list)
        actual_files: dict[str, set[str]] = defaultdict(set)
        for h in self.pack["hunks"]:
            found = sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", h["after_string"])))
            self.assertEqual(found, h["tokens_used"], f"tokens_used mismatch on {h['hunk_id']}")
            for tok in found:
                self.assertIn(tok, declared, f"Undeclared token {tok} in {h['hunk_id']}")
                actual_hunks[tok].append(h["hunk_id"])
                actual_files[tok].add(f"{h['target_repo']}:{h['target_path']}")

        self.assertEqual(set(declared.keys()), set(actual_hunks.keys()))
        for tok, spec in declared.items():
            self.assertEqual(spec["affected_hunk_ids"], actual_hunks[tok], f"Hunk list mismatch for {tok}")
            self.assertEqual(spec["affected_hunk_count"], len(actual_hunks[tok]))
            self.assertEqual(spec["affected_files"], sorted(actual_files[tok]))
            self.assertIn(tok, self.readme_text, f"Missing token {tok} in README")

        # Dry-run substitution check: replacing all 10 tokens leaves 0 leftover {{...}}
        synthetic_values = {tok: f"RESOLVED_{i}" for i, tok in enumerate(sorted(declared.keys()), 1)}
        for h in self.pack["hunks"]:
            rendered = h["after_string"]
            for tok, val in synthetic_values.items():
                rendered = rendered.replace(tok, val)
            leftover = re.findall(r"\{\{[A-Z0-9_]+\}\}", rendered)
            self.assertEqual(leftover, [], f"Leftover tokens in {h['hunk_id']}: {leftover}")

    def test_04_neon_and_cli_implementation_invariants(self) -> None:
        all_after = "\n".join(h["after_string"] for h in self.pack["hunks"])
        for forbidden in (
            "1405931353",
            "cli-v1.0.1",
            "--pg-home",
            "postgis --origin central",
            "EXAMPLE_VECTOR_",
        ):
            self.assertNotIn(forbidden, all_after, f"Forbidden string present in unified after_string: {forbidden}")
        self.assertIsNone(re.search(r"pgextwin\s+install[^\n]*--pg\s+\d+", all_after))
        self.assertIsNone(re.search(r"pgextwin\s+install[^\n]*--arch\b", all_after))

    def test_05_all_eight_source_prs_consolidated(self) -> None:
        prs = [p["pr"] for p in self.pack["source_prs_consolidated"]]
        self.assertEqual(prs, [1703, 1705, 1707, 1708, 1710, 1711, 1712, 1713])

    def test_06_no_private_leak_and_zero_of_one_preserved(self) -> None:
        combined = (PACK_JSON.read_text(encoding="utf-8") + "\n" + self.readme_text).lower()
        for forbidden in ("private-prep", "hold48", "hold-live-01"):
            self.assertNotIn(forbidden, combined)
        self.assertIn("0/1", self.readme_text)
        self.assertIn("5/6", self.readme_text)


if __name__ == "__main__":
    unittest.main()
