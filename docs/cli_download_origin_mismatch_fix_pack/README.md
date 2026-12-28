# Published Docs Download / Install / Feed Links & CLI 1.0 Command Alignment — Direct-Apply Fix Pack

- **Checked Date**: `2026-12-28` (JST)
- **Non-Duplication Scope**: Excludes defects already handled in `#1681`, `#1686`, `#1688`, and `#1690`.
- **Site Architecture Note**: As confirmed in `#1690`, `pgextwin.github.io/catalog` has no per-extension detail pages; download/install/verify/feed user journeys are served through the 42 live `site/{en,ja}/docs/*.md` pages (21 EN + 21 JA) and `pgextwin/build` `README.md` / `README_ja.md`.
- **Live Verification Summary**:
  - **Pages checked**: **44**（`site/{en,ja}/docs/*.md` 42ページ＋`pgextwin/build` `README.md` / `README_ja.md` 2ページ — すべて HTTP `200`）
  - **External download / install / feed / policy links checked**: 一意 **14/14件 HTTP `200`**（`cli-v1.0.0/pgextwin.exe`、`feed/v1/current.json`、`cli-result-v1.schema.json`、`SECURITY.md`、`SUPPORT.md` 等、リンク切れ **0件**）
  - **CLI 1.0 command examples verified**: **224行**
    - `pgextwin install` 誤記載: **0件**（CLI 1.0 の `list`/`download`/`verify` 仕様と整合）
    - 旧CLI版（`v0.8` / `v0.9`）残存: **0件**
    - `{{CLI_SHA256}}` 未置換残存: **0件**
    - **`--origin` 不整合欠陥**: **4件**（公開署名フィード `pgextwin.github.io/catalog/feed/v1/current.json` では `postgis` は `origin: external` であるにもかかわらず、クイックコマンド例で `pgextwin download postgis --origin central` と記載されておりそのまま実行すると失敗する。直前の `pgextwin list --origin central --pg 17 --arch x64` と整合する検証済み central 拡張 `vector` へ置換）

## Direct-Apply Hunks (4/4, Non-Conflicting with `#1686` / `#1688` / `#1690`)
- `CLI-CMD-01`: `pgextwin/catalog` `site/en/docs/index.md:17`
- `CLI-CMD-02`: `pgextwin/catalog` `site/ja/docs/index.md:17`
- `CLI-CMD-03`: `pgextwin/build` `README.md:16`
- `CLI-CMD-04`: `pgextwin/build` `README_ja.md:16`

## Files
- `cli-download-origin-mismatch-4-hunks-direct-apply.json` — 4 exact 1-to-1 `(target_repo, file_path, line_number, before_string, after_string, evidence_url)` hunks.
- `test_cli_download_origin_mismatch_fix_pack.py` — Automated schema, count, and leak-prevention tests.
