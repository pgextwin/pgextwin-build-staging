# `cli_1_0_release` 単独28文書 最終第4バッチ4文書 改訂ドラフト束（v1）

- **対象2テーマ × EN/JA = 4文書（4ファイル・4書込枠、すべて `pgextwin/catalog-clean-candidate`）**:
  1. `recipes`（`recipes-en` / `recipes-ja`）
  2. `cli-reference`（`cli-reference-en` / `cli-reference-ja`）
- **進捗分子**: 最終第4バッチ単体 **`0/4 → 4/4`文書**、`cli_1_0_release` 単独28文書の累計 **`24/28 → 28/28`文書（完了）**
- **現状維持**: `ready実測 14/68`・`見込み 20/68`・`clean本適用 0/68`。CLI 1.0 実値（`{{CLI_RELEASE_VERSION}}`）は未確定のため `null` 維持・解消条件明記。
- **重複回避**: 第1〜第3バッチ（`#1440`/`#1442`/`#1447`）・dot 担当（`#1441` 等）・複数群16文書とは重複なし。

## 試験実行
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-cli-only-batch4-4-revised-draft-bundle-v1/test_cli_only_batch4_4_revised_draft_bundle.py
```
