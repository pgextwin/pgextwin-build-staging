# Clean Website Windows Long Paths & Sync Rules / Internal IT Bulletin Templates / CLI Upgrade Regression Checklist Guides (EN/JA) Direct-Input Pack v1

公開ドキュメント第40弾（pack40・テーマ切替）として、pgextwin 公開 Website 向けの以下3テーマ（英語版・日本語版 計6文書）を clean リポジトリへそのまま適用できる直接入力パックとして整備しました。

## 重複確認とテーマ切替の根拠

着工前に `pgextwin/pgextwin-build-staging` の既存公開ドキュメントパック（第1〜39弾、PR `#1312`〜`#1363`）を確認した結果、当初依頼された3題材は既存 open ドラフトPRとすべて重複していました。

- `Offline / Air-Gapped Installation & Media Transfer Checklist` → **#1346**（第22弾 `rehearsal/clean-website-offline-network-audit-pack-v1`: `offline-airgapped-en.md` / `offline-airgapped-ja.md`）と重複
- `Firewall, Proxy & TLS Certificate Trust for Windows Downloads` → **#1346**（第22弾 `rehearsal/clean-website-offline-network-audit-pack-v1`: `proxy-networking-en.md` / `proxy-networking-ja.md`）と重複
- `Backup, Restore & Disaster Recovery for PostgreSQL Extension Environments` → **#1336**（第14弾 `rehearsal/clean-website-backup-recovery-ha-pack-v1`: `backup-en/ja.md`, `recovery-en/ja.md`, `high-availability-en/ja.md`）と重複

そのため、第1〜39弾（`#1363` まで）および関連PR（`#930`, `#1120`, `#1224`, `#1291`, `#1307`, `#1308`, `#1309`）と重複しない、未着手の公開面文書3テーマ（EN/JA 計6文書）へ切り替えました。

1. **Windows Long Paths (`MAX_PATH`), OneDrive Sync & Reparse-Point Staging Rules**（`drafts/website/windows-long-paths-sync-rules-en.md` / `drafts/website/windows-long-paths-sync-rules-ja.md`）
2. **Internal IT Bulletin & Change-Window Announcement Templates**（`drafts/website/internal-bulletin-templates-en.md` / `drafts/website/internal-bulletin-templates-ja.md`）
3. **CLI Upgrade Smoke-Test & Regression Verification Checklist**（`drafts/website/cli-upgrade-regression-checklist-en.md` / `drafts/website/cli-upgrade-regression-checklist-ja.md`）

## 同梱ファイル（9ファイル）

- `README.md`（本ファイル：適用手順・制約・重複確認記録）
- `website-longpath-bulletin-regression-manifest.json`（文書メタデータ・テーマ切替記録・未確定プレースホルダー一覧）
- `drafts/website/windows-long-paths-sync-rules-en.md` / `windows-long-paths-sync-rules-ja.md`
- `drafts/website/internal-bulletin-templates-en.md` / `internal-bulletin-templates-ja.md`
- `drafts/website/cli-upgrade-regression-checklist-en.md` / `cli-upgrade-regression-checklist-ja.md`
- `test_clean_website_longpath_bulletin_regression_pack.py`（オフライン検証ユニットテスト 5件）

## 検証済み CLI 1.0 契約と非捏造方針

- 記載するコマンドは検証済み CLI 1.0 契約（`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, `pgextwin --version`）のみに限定しています。
- 未確定の公開 URL・サポート窓口・更新日等は一切捏造せず、マニフェスト内で `null` としてプレースホルダー管理しています。

## ローカル検証

```bash
python3 -m unittest docs/clean-website-longpath-bulletin-regression-pack-v1/test_clean_website_longpath_bulletin_regression_pack.py -v
```
