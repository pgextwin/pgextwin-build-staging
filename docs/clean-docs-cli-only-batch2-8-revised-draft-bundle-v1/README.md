# `cli_1_0_release` 単独28文書 第2バッチ8文書 改訂ドラフト束（v1）

- **対象4テーマ × EN/JA = 8文書（8ファイル・8書込枠、すべて `pgextwin/catalog-clean-candidate`）**:
  1. `download`（`download-en` / `download-ja`）
  2. `getting-started`（`getting-started-en` / `getting-started-ja`）
  3. `quickstart`（`quickstart-en` / `quickstart-ja`）
  4. `cli-quick-reference`（`cli-quick-reference-en` / `cli-quick-reference-ja`）
- **進捗分子**: 第2バッチ改訂ドラフト **`0/8 → 8/8`文書**（`cli_1_0_release` 単独28文書の累計 **`16/28`文書**）
- **現状維持**: `clean本適用 0/68`・`ready実測 14/68`（見込み `20/68`）。CLI 1.0 実値2種（`{{CLI_RELEASE_VERSION}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`）は未確定のため `null` 維持。
- **重複回避**: 第1バッチ8文書（`#1440`）・dot 担当の CLI 機械的棚卸し・複数群16文書とは重複なし。

## 試験実行
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-cli-only-batch2-8-revised-draft-bundle-v1/test_cli_only_batch2_8_revised_draft_bundle.py
```
