# 公開ドキュメント不足4文書 改訂ドラフト束（v1）

- **対象2テーマ × EN/JA = 4文書（4ファイル・4書込配置）**:
  1. `terms`（`terms-en` / `terms-ja`、`pgextwin/catalog-clean-candidate:site/{en,ja}/docs/terms.md`）
  2. `troubleshooting`（`troubleshooting-en` / `troubleshooting-ja`、`pgextwin/catalog-clean-candidate:site/{en,ja}/docs/troubleshooting.md`）
- **進捗分子**:
  - 改訂ドラフト統合: **`64/68 → 68/68`文書（完了）**
  - 書込配置カバー: **`80/84 → 84/84`配置（完了）**
- **現状維持**: `ready実測 14/68`・`見込み 20/68`・`clean本適用 0/68`。一括切替手順厳守・段階公開なし。
- **オーナー決定反映**: 施行日の正式切替日統一、廃止告知90日（セキュリティ緊急時例外）、個人メール非公開（GitHub Private Vulnerability Reporting／Discussions集約）、セキュリティ初回応答7日以内ベストエフォート、GA4利用のプライバシー方針明記を反映。未確定の `{{EFFECTIVE_DATE}}`・`{{DISCUSSIONS_URL}}` 2種は `null` 維持・捏造なし。

## 試験実行
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-missing-4-revised-draft-bundle-v1/test_missing_4_revised_draft_bundle.py
```
