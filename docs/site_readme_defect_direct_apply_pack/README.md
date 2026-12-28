# Published Site & README Defect Direct-Apply Input Pack (1-to-1)

- **Source Findings**: Draft PR `#1681` (`d8302f9bc7e57468a2b4c872292268efe50d1d48`) — whereas `#1681` provided pattern-level rules and section drafts, this pack provides exact 1-to-1 `(target_repo, file_path, before_string, after_string)` direct-apply inputs verified verbatim against live `pgextwin/catalog` and `pgextwin/build` `main` files on `2026-12-28`.
- **Direct-Apply Readiness**:
  - **Pages root-escaping relative links (`../../../`)**: **56/56 か所**（26ファイル：`site/en/docs/*.md` 13件・`site/ja/docs/*.md` 13件、不足 **0件**）
  - **README 欠陥ハンク（catalog README 見出し/EN-JA 対称性＋build README 未リンク URL）**: **10/10 件**（4ファイル：`pgextwin/catalog` `README.md` / `README_ja.md` 各2件、`pgextwin/build` `README.md` / `README_ja.md` 各3件、不足 **0件**）
  - **公開URL HTTP 200 実測**: 置換先・参照先の一意URL **26/26件 すべて HTTP `200`**
- **Scope Notes**: 文意を変えずリンク切れ・見出し崩れ・未リンク表記のみを修正します。`privacy.md`（Wave B `#1674`・GA4 発行待ち）および `{{CLI_SHA256}}`（`install.md`）は本パックの対象外として維持します。

## Files
- `site-56-links-direct-apply.json` — 56 occurrences (`SITE-LINK-01`..`SITE-LINK-56`) with exact `target_repo`, `file_path`, `line_number`, `before_string`, `after_string`, `target_url`, and verified `target_http_status: 200`.
- `readme-10-hunks-direct-apply.json` — 10 exact verbatim-unique hunks (`README-01`..`README-10`) for `pgextwin/catalog` and `pgextwin/build` EN/JA READMEs.
- `test_site_readme_defect_direct_apply_pack.py` — Automated schema, count, HTTP 200 metadata, and leak-prevention tests.
