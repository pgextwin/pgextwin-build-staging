import json
import pathlib
import re
import time
import unittest
import urllib.request

PACK_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = PACK_DIR / "public-known-defects-13-direct-apply.json"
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
        except Exception as exc:  # pragma: no cover - transient retry
            last_err = exc
            time.sleep(0.5 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


class TestPublicKnownDefects13DirectApply(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.readme_text = README_PATH.read_text(encoding="utf-8")
        cls.raw_json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.live_files = {}
        for h in cls.data["hunks"]:
            key = (h["target_repo"], h["target_branch"], h["target_path"])
            if key not in cls.live_files:
                cls.live_files[key] = fetch_raw_file(*key)

    def test_01_fixed_13_defect_denominator_and_zero_unresolved_tokens(self) -> None:
        d = self.data
        self.assertEqual(d["pack_id"], "public-known-defects-13-direct-apply-v1")
        self.assertEqual(d["status"], "direct-apply-input-only")

        tally = d["defect_tally"]
        self.assertEqual(tally["total_known_defects"], 13)
        self.assertEqual(tally["resolved_on_live_main"], 0)
        self.assertEqual(tally["unresolved_and_direct_apply_ready"], 13)
        self.assertEqual(tally["ready_including_resolved"], "13/13")
        self.assertEqual(tally["new_defects_or_gates_added"], 0)
        self.assertEqual(tally["unresolved_tokens_count"], 0)

        hunks = d["hunks"]
        self.assertEqual(len(hunks), 13)
        by_pr = {}
        for h in hunks:
            by_pr[h["source_pr"]] = by_pr.get(h["source_pr"], 0) + 1
            self.assertEqual(TOKEN_RE.findall(h["after_string"]), [], f"Unexpected token in {h['defect_id']}")
        self.assertEqual(by_pr, {1688: 5, 1690: 4, 1691: 4})
        self.assertEqual(len(self.live_files), 9)

    def test_02_all_13_unpatched_on_live_main_exact_once_no_overlap(self) -> None:
        by_file = {}
        for h in self.data["hunks"]:
            key = (h["target_repo"], h["target_branch"], h["target_path"])
            by_file.setdefault(key, []).append(h)

        for key, items in sorted(by_file.items()):
            content = self.live_files[key]
            spans = []
            for h in items:
                before = h["before_string"]
                after = h["after_string"]
                self.assertEqual(content.count(before), 1, f"{h['defect_id']} before_string not uniquely matched")
                self.assertEqual(content.count(after), 0, f"{h['defect_id']} appears already resolved on live main")
                self.assertNotEqual(before, after)
                start = content.index(before)
                spans.append((start, start + len(before), h["defect_id"]))
            spans.sort()
            for a, b in zip(spans, spans[1:]):
                self.assertLessEqual(a[1], b[0], f"Overlap in {key}: {a[2]} vs {b[2]}")

    def test_03_in_memory_dry_run_apply_resolves_all_13_cleanly(self) -> None:
        patched = dict(self.live_files)
        for h in self.data["hunks"]:
            key = (h["target_repo"], h["target_branch"], h["target_path"])
            patched[key] = patched[key].replace(h["before_string"], h["after_string"], 1)

        # 1. Valid JSON after patching site/data/not-included.json
        not_inc = patched[("pgextwin/catalog", "main", "site/data/not-included.json")]
        parsed = json.loads(not_inc)
        self.assertIsInstance(parsed, (dict, list))

        # 2. All 3 JA typos removed
        for path in ["site/data/not-included.json", "site/ja/index.html", "README_ja.md"]:
            txt = patched[("pgextwin/catalog", "main", path)]
            self.assertNotIn("対象バイトの適用条件", txt)
            self.assertIn("対象バイナリの適用条件", txt)

        # 3. Both build READMEs gain non-included links
        self.assertIn("Non-included Extensions (29 items)", patched[("pgextwin/build", "main", "README.md")])
        self.assertIn("非収録一覧（29件）", patched[("pgextwin/build", "main", "README_ja.md")])

        # 4. All 4 stale headings replaced
        for path in ["site/en/index.html", "README.md"]:
            txt = patched[("pgextwin/catalog", "main", path)]
            self.assertNotIn("## Central candidates\n", txt)
            self.assertIn("## Central extensions\n", txt)
        for path in ["site/ja/index.html", "README_ja.md"]:
            txt = patched[("pgextwin/catalog", "main", path)]
            self.assertNotIn("## 中央ビルド候補\n", txt)
            self.assertIn("## 中央ビルド収録拡張\n", txt)

        # 5. All 4 postgis --origin central mismatches replaced
        for repo, path in [
            ("pgextwin/catalog", "site/en/docs/index.md"),
            ("pgextwin/catalog", "site/ja/docs/index.md"),
            ("pgextwin/build", "README.md"),
            ("pgextwin/build", "README_ja.md"),
        ]:
            txt = patched[(repo, "main", path)]
            self.assertNotIn("pgextwin download postgis --origin central", txt)
            self.assertIn("pgextwin download vector --origin central", txt)

    def test_04_no_private_prep_leak(self) -> None:
        combined = (self.raw_json_text + "\n" + self.readme_text).lower()
        for forbidden in ["private-prep", "hold48", "hold_48"]:
            self.assertNotIn(forbidden, combined, f"Forbidden private marker found: {forbidden}")


if __name__ == "__main__":
    unittest.main()
