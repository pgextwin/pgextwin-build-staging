# Clean Website Single vs. Bulk Download / Configuration Management Integration / Help Desk L1 Triage Guides (EN/JA) Direct-Input Pack v1

公開ドキュメント第42弾（pack42・テーマ切替）として、pgextwin 公開 Website 向けの以下3テーマ（英語版・日本語版 計6文書）を clean リポジトリへそのまま適用できる直接入力パックとして整備しました。

## 重複確認とテーマ切替の根拠

着工前に `pgextwin/pgextwin-build-staging` の既存公開ドキュメントパック（第1〜41弾、PR `#1312`〜`#1365`）を確認した結果、候補3テーマは既存 open ドラフトPRとすべて重複していました。

- `Accessibility & Inclusive Documentation Standards` → **#1322**（第5弾 `accessibility-en/ja.md`）および **#1349**（第25弾 `inclusive-design-readability-en/ja.md`, `documentation-style-voice-en/ja.md`）と重複
- `Data Residency, Sovereignty & Regional Deployment Guide` → **#1352**（第28弾 `compliance-regulatory-mapping-en/ja.md`, `data-retention-privacy-ops-en/ja.md`）と重複
- `End-of-Life, Deprecation & Sunset Communication Playbook` → **#1324**（第6弾 `deprecation` ポリシー）および **#1351**（第27弾 `support-lifecycle-eol-en/ja.md`）と重複

そのため、第1〜41弾（`#1365` まで）および関連PR（`#930`, `#1120`, `#1224`, `#1291`, `#1307`, `#1308`, `#1309`）と重複しない、未着手の公開面文書3テーマ（EN/JA 計6文書）へ切り替えました。

1. **Single-Package vs. Bulk Download (`--all`) Decision Guide**（`drafts/website/single-vs-bulk-download-guide-en.md` / `drafts/website/single-vs-bulk-download-guide-ja.md`）
2. **Idempotent Configuration Management Integration (Ansible / DSC / Chef / Puppet)**（`drafts/website/config-mgmt-integration-patterns-en.md` / `drafts/website/config-mgmt-integration-patterns-ja.md`）
3. **Internal Help Desk & Level-1 Support Triage Guide**（`drafts/website/helpdesk-l1-triage-guide-en.md` / `drafts/website/helpdesk-l1-triage-guide-ja.md`）

## 同梱ファイル（9ファイル）

- `README.md`（本ファイル：適用手順・制約・重複確認記録）
- `website-singlebulk-cfgmgmt-triage-manifest.json`（文書メタデータ・テーマ切替記録・未確定プレースホルダー一覧）
- `drafts/website/single-vs-bulk-download-guide-en.md` / `single-vs-bulk-download-guide-ja.md`
- `drafts/website/config-mgmt-integration-patterns-en.md` / `config-mgmt-integration-patterns-ja.md`
- `drafts/website/helpdesk-l1-triage-guide-en.md` / `helpdesk-l1-triage-guide-ja.md`
- `test_clean_website_singlebulk_cfgmgmt_triage_pack.py`（オフライン検証ユニットテスト 5件）

## 検証済み CLI 1.0 契約と非捏造方針

- 記載するコマンドは検証済み CLI 1.0 契約（`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, `pgextwin --version`）のみに限定しています。
- 未確定の公開 URL・サポート窓口・更新日等は一切捏造せず、マニフェスト内で `null` としてプレースホルダー管理しています。

## ローカル検証

```bash
python3 -m unittest docs/clean-website-singlebulk-cfgmgmt-triage-pack-v1/test_clean_website_singlebulk_cfgmgmt_triage_pack.py -v
```
