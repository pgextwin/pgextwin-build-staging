# 公開ドキュメント68文書 改訂ドラフト統合・clean本適用 直接入力束（v1）

- **進捗分子**: 公開ドキュメント改訂ドラフト統合照合 **`0/1 → 1/1`件**
- **統合結果**: 68文書中 **64文書（80/84書込配置）** の改訂・準備済みドラフトを統合照合、不足 **4文書（4/84書込配置：`terms-en/ja`, `troubleshooting-en/ja`）** を明示。
- **残存 `null` トークン**: **18種**（全件 `null` 維持・解消条件明記・捏造ゼロ）。
- **現状維持**: `ready実測 14/68`・`ready見込み 20/68`・`clean本適用 0/68`。

## 収録ファイル
- `integrated-68-docs-84-slots-direct-input-manifest.json`: 全68文書・全84書込配置の統合正本マニフェストおよび機械監査結果
- `null-tokens-resolution-ledger.json`: 残存18トークンの `null` 維持台帳・解消条件・該当文書/配置一覧
- `CLEAN-DOCS-68-INTEGRATION-REPORT.md`: 日本語統合照合レポート
- `test_clean_docs_68_integration_direct_input.py`: オフライン機械検証テスト

## 試験実行
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-68-revised-draft-integration-direct-input-v1/test_clean_docs_68_integration_direct_input.py
```
