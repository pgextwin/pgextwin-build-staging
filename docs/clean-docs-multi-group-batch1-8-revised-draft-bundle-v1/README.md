# blocked 複数群16文書 改訂ドラフト束 第1バッチ8文書（v1）

- **対象4テーマ × EN/JA = 8文書（8ファイル・8書込枠）**:
  1. `release-notes`（`release-notes-en` / `release-notes-ja`、build 2枠）
  2. `security`（`security-en` / `security-ja`、build 2枠）
  3. `support`（`support-en` / `support-ja`、build 2枠）
  4. `privacy`（`privacy-en` / `privacy-ja`、catalog 2枠）
- **進捗分子**: 複数群改訂ドラフト **`0/16 → 8/16`文書**（第1バッチ単体 `8/8`）
- **現状維持**: `ready実測 14/68`・`見込み 20/68`・`clean本適用 0/68`。一括切替手順厳守・段階公開なし。
- **オーナー固定決定反映**: `{{SECURITY_CONTACT_EMAIL}}`・`{{SECURITY_RESPONSE_SLA}}`・`{{PRIVACY_CONTACT_EMAIL}}` の3種を本文へ確定反映し解消済み。未確定の CLI／署名フィード／切替日／GA4／Phase B URL 11種は `null` 維持・解消条件明記。

## 試験実行
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-multi-group-batch1-8-revised-draft-bundle-v1/test_multi_group_batch1_8_revised_draft_bundle.py
```
