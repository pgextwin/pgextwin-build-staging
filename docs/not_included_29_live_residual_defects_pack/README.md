# Published Non-Included 29 Items (EN/JA) & README Navigation — Residual Defects Direct-Apply Pack

- **Checked Date**: `2026-12-28` (JST)
- **Non-Duplication Scope**: Excludes defects already handled in `#1681` and `#1686` (56 site relative links + 10 README hunks).
- **Live Verification Summary**:
  - **Checked pages / sources**: **7** (`https://pgextwin.github.io/catalog/en/`, `/ja/`, `pgextwin/catalog` `README.md`, `README_ja.md`, `site/data/not-included.json`, `pgextwin/build` `README.md`, `README_ja.md`) — all HTTP `200`
  - **EN/JA paired non-included items**: **29/29** exact 1-to-1 parity across `site_en`, `site_ja`, `catalog/README.md`, `catalog/README_ja.md` (IDs, last-checked dates, official URLs all identical; **0 mismatches**)
  - **Official item links checked**: **28/28 unique URLs HTTP `200`** (29 items total; `pg_lockout` & `pg_prohibit_commands` share `https://www.cybertec-postgresql.com/`; **0 broken links**)
  - **Residual defects found (direct-apply ready)**: **5/5**
    1. `NONINC-01` (`pgextwin/catalog` `site/data/not-included.json`): `plpgsql_sec` JA typo `対象バイトの適用条件` → `対象バイナリの適用条件`
    2. `NONINC-02` (`pgextwin/catalog` `site/ja/index.html`): `plpgsql_sec` JA typo `対象バイトの適用条件` → `対象バイナリの適用条件`
    3. `NONINC-03` (`pgextwin/catalog` `README_ja.md`): `plpgsql_sec` JA typo `対象バイトの適用条件` → `対象バイナリの適用条件`
    4. `NONINC-04` (`pgextwin/build` `README.md`): add Section 4 navigation link to published 29-item Non-included list (anchored to `## 5.` so it does not conflict with `#1686`)
    5. `NONINC-05` (`pgextwin/build` `README_ja.md`): add Section 4 navigation link to published 29-item 非収録一覧 (anchored to `## 5.` so it does not conflict with `#1686`)

## Files
- `not-included-residual-5-hunks-direct-apply.json` — 5 exact 1-to-1 `(target_repo, file_path, before_string, after_string, evidence_url)` hunks verified verbatim against live `main` files.
- `test_not_included_residual_defects_pack.py` — Automated schema, count, typo-fix, and leak-prevention tests.
