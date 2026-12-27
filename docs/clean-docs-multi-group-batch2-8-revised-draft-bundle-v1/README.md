# blocked 複数群16文書 改訂ドラフト束 第2バッチ（最終）8文書（v1）

- **対象4テーマ × EN/JA = 8文書（8ファイル・10書込枠）**:
  1. `changelog`（`changelog-en` / `changelog-ja`、build 2枠 + catalog 2枠 = 4枠）
  2. `reference-catalog-feed`（`reference-catalog-feed-en` / `reference-catalog-feed-ja`、catalog 2枠）
  3. `api-json-automation`（`api-json-automation-en` / `api-json-automation-ja`、catalog 2枠）
  4. `docs-hub`（`docs-hub-en` / `docs-hub-ja`、catalog 2枠）
- **進捗分子**: 複数群改訂ドラフト **`8/16 → 16/16`文書（完了）**（第2バッチ単体 `8/8`）
- **現状維持**: `ready実測 14/68`・`見込み 20/68`・`clean本適用 0/68`。一括切替手順厳守・段階公開なし。
- **オーナー決定反映**: 公開日・施行日・レビュー日の正式切替日統一、廃止告知90日（セキュリティ緊急時例外）、セキュリティ初回応答7日以内ベストエフォート、個人メール非公開（GitHub Private Vulnerability Reporting／Discussions集約）、GA4有効化方針（測定IDはSEO工程発行）、正式切替時の Discussions／Private Vulnerability Reporting 有効化を本文へ反映済み。未確定の CLI／切替日／Phase B 公開URL 9種は `null` 維持・解消条件明記。

## 試験実行
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-multi-group-batch2-8-revised-draft-bundle-v1/test_multi_group_batch2_8_revised_draft_bundle.py
```
