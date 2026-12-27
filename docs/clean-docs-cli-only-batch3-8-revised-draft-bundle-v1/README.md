# `cli_1_0_release` 単独28文書 第3バッチ8文書 改訂ドラフト束（v1）

- **対象4テーマ × EN/JA = 8文書（8ファイル・8書込枠、すべて `pgextwin/catalog-clean-candidate`）**:
  1. `architecture-overview`（`architecture-overview-en` / `architecture-overview-ja`）
  2. `glossary`（`glossary-en` / `glossary-ja`）
  3. `use-cases`（`use-cases-en` / `use-cases-ja`）
  4. `examples`（`examples-en` / `examples-ja`）
- **進捗分子**: 第3バッチ改訂ドラフト **`0/8 → 8/8`文書**（`cli_1_0_release` 単独28文書の累計 **`16/28 → 24/28`文書**）
- **現状維持**: `clean本適用 0/68`・`ready実測 14/68`（見込み `20/68`）。CLI 1.0 実値（`{{CLI_RELEASE_VERSION}}`）は未確定のため `null` 維持。
- **重複回避**: 第1バッチ（`#1440`）・第2バッチ（`#1442`）・dot 担当（`#1441`）・複数群16文書とは重複なし。

## 試験実行
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-cli-only-batch3-8-revised-draft-bundle-v1/test_cli_only_batch3_8_revised_draft_bundle.py
```
