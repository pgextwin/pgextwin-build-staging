# 公開ドキュメント68文書パッチ統合・clean本適用 最終直接入力束

## 概要

全9件の W2 候補適用パッチ束（`#1470`, `#1478`, `#1480`, `#1483`, `#1484`, `#1486`, `#1487`, `#1489`, `#1491`）を統合照合し、公開ドキュメント **68文書・84配置** について **重複0・欠落0・配置先一意性・18種 `null` トークン維持・適用順序（Phase 1〜5 / applyOrder 1〜84）・切り戻し手順** を1つにまとめた最終直接入力束です。

- **分子の進捗**:
  - 68文書統合直接入力: **`0/1 → 1/1` 件**
  - 統合カバレッジ: **`68/68` 文書（EN 34 / JA 34）・`84/84` 配置**（`build-clean-candidate` 24配置 / `catalog-clean-candidate` 60配置、`create` 82 / `overwrite` 2）
  - clean本適用: **`0/68` 文書維持**（実適用なし）
  - ready実測: **`14/68` 文書維持**
- **非重複**: dot 担当の CLI 作業・切替前点検（`#1490` 等）とは一切重複しません。

## 収録ファイル

- `patches/build-clean-candidate-all-24-slots-integrated.patch` — `build-clean-candidate` 向け全24配置統合パッチ（62,915 bytes）
- `patches/catalog-clean-candidate-all-60-slots-integrated.patch` — `catalog-clean-candidate` 向け全60配置統合パッチ（201,890 bytes）
- `integrated-68-docs-84-slots-final-direct-input-manifest.json` — 全9パッチ束照合結果、applyOrder 1..84 配置一覧、preimage/postimage（SHA-256・bytes）、18種 `null` トークン台帳、適用順序・切り戻し・ガバナンス状態
- `verify_integrated_68_docs_patch.py` — オフライン検証スクリプト
- `INTEGRATED-68-DOCS-CLEAN-APPLY-RUNBOOK.md` — 事前点検・ドライラン・適用・検証・切り戻し手順
- `test_integrated_68_docs_patch.py` — オフライン単体試験（6ケース）
- `README.md` — 本書

## 維持されている `null` トークン（全18種・すべて `UNINJECTED_NULL`）

`{{CLI_EXE_URL}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_RELEASE_VERSION}}`, `{{CLI_SHA256}}`, `{{CLI_SHA256_UPPER}}`, `{{CLI_VERSION}}`, `{{DISCUSSIONS_URL}}`, `{{EFFECTIVE_DATE}}`, `{{EXIT_CODE_SPEC_URL}}`, `{{GA4_MEASUREMENT_ID}}`, `{{JSON_SCHEMA_URL}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{REVIEW_DATE}}`, `{{SECURITY_ADVISORY_URL}}`, `{{SIGNED_FEED_ENDPOINT_URL}}`, `{{SIGNED_FEED_URL}}`

## 実行検証

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_integrated_68_docs_patch.py
PYTHONDONTWRITEBYTECODE=1 python3 verify_integrated_68_docs_patch.py --self-test-catalog-in-temp
```
