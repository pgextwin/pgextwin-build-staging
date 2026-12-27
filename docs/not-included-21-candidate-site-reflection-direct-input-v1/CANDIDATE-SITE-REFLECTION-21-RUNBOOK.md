# 非収録未表示21件 候補サイト反映 直接入力ランブック（v1）

- **生成時刻**: `2026-12-27T23:17:07+09:00`
- **進捗分子**: 非収録候補反映 直接入力 **`0/21 → 21/21`件 ready**（実表示 **`8/29`件維持**、Phase B 切替後目標 `29/29`件）
- **基準**: `#1433`（HEAD `9e062c8a`）・`#1412`（HEAD `62e27692`）・`pgextwin/catalog-clean-candidate` 現行HEAD `b78fbc6174011f611ddfffd77baa3bff1e709b8a`
- **非重複**: dot担当の `#1458`（非公開プレビューrenderer接続）・`#1459`・`#1461`・`#1463`・`#1464`・`#1465` とは完全分離。

## 1. 21件のカバー内訳・配置先（5ファイル・84項目×面ペア）

- **対象21件**: `semver`, `pg_uuidv7`, `hll`, `pg_jsonschema`, `periods`, `sqlite_fdw`, `icu_ext`, `pg_hashids`, `sslutils`, `file_textarray_fdw`, `pldotnet`, `timescaledb_toolkit`, `plpgsql_sec`, `pg_statsinfo`, `documentdb`, `citus`, `pg_similarity`, `pg_mooncake`, `pgsodium`, `vectors`, `pg_net`
- **非混入保証**: 既存実表示8件と重複0件、別枠公式監視5件（`timescaledb`, `hypopg`, `pg_qualstats`, `pg_permissions`, `pg_squeeze`）と重複0件、`pg_stat_kcache` は確定方針に従い非収録29件から除外。
- **検証済み preimage 5ファイル（`pgextwin/catalog-clean-candidate@b78fbc61`、全5ファイルのblob/SHA-256は `0d3ccb8b` 時点と完全一致）**:
  1. `site/data/not-included.json`（正本29件シード、SHA-256 `9e39d003...`）
  2. `site/en/index.html`（EN候補サイト、SHA-256 `1b1f03e3...`）
  3. `site/ja/index.html`（JA候補サイト、SHA-256 `6a15ffa1...`）
  4. `README.md`（ENリポREADME、SHA-256 `e3eaa8d8...`）
  5. `README_ja.md`（JAリポREADME、SHA-256 `0b8907fe...`）

## 2. 候補サイト反映後のEN/JA表示確認コマンド

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/not-included-21-candidate-site-reflection-direct-input-v1/verify_non_included_21_candidate_site_reflection.py \
  --catalog-dir /path/to/catalog-clean-candidate-checkout
```

## 3. 中止・切り戻し手順

- preimage競合・EN/JA欠落・重複・`pg_stat_kcache` 混入・個人メール混入を1件でも検出した場合は即時中止する。
- 切り戻し: `git checkout -- site/data/not-included.json site/en/index.html site/ja/index.html README.md README_ja.md`（未マージ作業ブランチは破棄）。
