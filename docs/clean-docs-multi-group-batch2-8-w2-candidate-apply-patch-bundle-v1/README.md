# 公開ドキュメント blocked複数群16文書 第2バッチ最終8文書 W2候補適用パッチ束

## 概要

`blocked複数群16文書` の第2バッチ最終8文書（4テーマ×EN/JA・**10書込枠**）について、`pgextwin/build-clean-candidate` および `pgextwin/catalog-clean-candidate` へ即 `git apply --check` できる W2 候補適用パッチ束をまとめた直接入力パッケージです。

- **テーマ（4テーマ×EN/JA = 8文書 / 10書込枠）**:
  - `changelog`（`build`: `CHANGELOG.md`, `CHANGELOG_ja.md` ／ `catalog`: `CHANGELOG.md`, `CHANGELOG_ja.md` ※catalog側2枠は `#1460` cross-repo相対リンク調整版）
  - `reference-catalog-feed`（`catalog`: `site/en/docs/reference-catalog-feed.md`, `site/ja/docs/reference-catalog-feed.md`）
  - `api-json-automation`（`catalog`: `site/en/docs/api-json-automation.md`, `site/ja/docs/api-json-automation.md`）
  - `docs-hub`（`catalog`: `site/en/docs/index.md`, `site/ja/docs/index.md`）
- **進捗分子**:
  - 候補適用パッチ直接入力: **`56/68 → 64/68`文書**（**`70/84 → 80/84`書込枠**）
  - `multi_group_16` 累計: **`8/16 → 16/16`文書（完了）**
  - clean本適用: **`0/68`文書維持**
  - ready実測: **`14/68`文書維持**
- **基準PR**: `#1453` / `#1460` / `#1462` / `#1466`（先行パッチ束 `#1470`, `#1478`, `#1480`, `#1483`, `#1484`, `#1486`, `#1487` と非重複、dot担当PRと非重複）

## 収録ファイル

- `patches/build-clean-candidate-multi-group-b2-2-slots.patch` — `build-clean-candidate` 向け2書込枠（5,722 bytes）
- `patches/catalog-clean-candidate-multi-group-b2-8-slots.patch` — `catalog-clean-candidate` 向け8書込枠（34,850 bytes）
- `multi-group-batch2-8-w2-candidate-apply-patch-manifest.json` — 配置一覧、preimage/postimage（SHA-256・bytes）、`null` トークン台帳、ガバナンス状態
- `verify_multi_group_batch2_8_patch.py` — オフライン検証スクリプト（`--self-test-apply-in-temp` 対応）
- `MULTI-GROUP-BATCH2-8-W2-CANDIDATE-APPLY-RUNBOOK.md` — 事前点検・適用・検証・切り戻し手順
- `test_multi_group_batch2_8_patch.py` — オフライン単体試験（6ケース）
- `README.md` — 本書

## 維持されている `null` トークン（本バッチ9種／全68文書台帳18種）

本バッチ対象9種（全て `UNINJECTED_NULL` / 捏造なし）:
`{{CLI_RELEASE_TAG}}`, `{{CLI_RELEASE_VERSION}}`, `{{CLI_VERSION}}`, `{{EXIT_CODE_SPEC_URL}}`, `{{JSON_SCHEMA_URL}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{REVIEW_DATE}}`, `{{SIGNED_FEED_ENDPOINT_URL}}`

## 実行検証

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_multi_group_batch2_8_patch.py
PYTHONDONTWRITEBYTECODE=1 python3 verify_multi_group_batch2_8_patch.py --self-test-apply-in-temp
```
