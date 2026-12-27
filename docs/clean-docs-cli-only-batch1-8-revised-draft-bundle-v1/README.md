# `cli_1_0_release` 単独28文書 第1バッチ8文書 改訂ドラフト束（v1）

- **対象4テーマ × EN/JA = 8文書（10ファイル・16書込枠）**:
  1. `website-copy`（`website-copy-en` / `website-copy-ja`）
  2. `install`（`install-en` / `install-ja`）
  3. `issue-templates`（`issue-templates-en` / `issue-templates-ja`：各 `bug_report` + `feature_request`）
  4. `versioning`（`versioning-en` / `versioning-ja`）
- **進捗分子**: 改訂ドラフト束 **`0/8 → 8/8`文書**（CLI 1.0 実値投入のみで ready 化できる改訂文面実体）
- **現状維持**: `clean本適用 0/68`・`ready実測 14/68`（見込み `20/68`）。CLI 1.0 実値4種（`{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}`, `{{CLI_VERSION}}`）は未確定のため `null`/未投入のまま保持。
- **重複回避**: 複数群16文書や dot 担当の CLI 1.0・署名フィード機械的棚卸しには手を付けず、第1バッチ8文書の改訂文面実体のみを収容。

## 試験実行
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-cli-only-batch1-8-revised-draft-bundle-v1/test_cli_only_batch1_8_revised_draft_bundle.py
```
