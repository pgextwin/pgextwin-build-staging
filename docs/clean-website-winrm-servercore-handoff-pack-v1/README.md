# Clean Website WinRM & OpenSSH Remote Staging / Windows Server Core Headless / Multi-Team Handoff Conventions Guides (EN/JA) Direct-Input Pack v1

公開ドキュメント第36弾（テーマ切替）として、pgextwin 公開 Website 向けの以下3テーマ（英語版・日本語版 計6文書）を clean リポジトリへそのまま適用できる直接入力パックとして整備しました。

## 重複確認とテーマ切替の根拠

着工前に `pgextwin/pgextwin-build-staging` の既存公開ドキュメントパック（第1〜35弾、PR `#1312`〜`#1359`）を確認した結果、当初依頼された3題材は既存 open ドラフトPRと重複していました。

- `Vendor & Third-Party Risk Management` → **#1358**（第34弾 `enterprise-procurement-review-en/ja.md`）、**#1346**（第22弾 `supply-chain-audit-en/ja.md`）、**#1340**（第17弾 `third-party-notices-en/ja.md`）と重複
- `Data Sovereignty & Cross-Border Operations` → **#1352**（第28弾 `compliance-regulatory-mapping-en/ja.md`, `data-retention-privacy-ops-en/ja.md`）と重複
- `Accessibility Conformance & VPAT Readiness` → **#1322**（第5弾 `accessibility-en/ja.md`）および **#1349**（第25弾 `inclusive-design-readability-en/ja.md`, `usability-navigation-en/ja.md`）と重複

そのため、第1〜35弾（`#1359` まで）および関連PR（`#930`, `#1120`, `#1224`, `#1291`, `#1307`, `#1308`, `#1309`）と重複しない、未着手の公開面文書3テーマ（EN/JA 計6文書）へ切り替えました。

1. **Remote Administration over WinRM & OpenSSH on Windows**（`drafts/website/winrm-openssh-remote-staging-en.md` / `drafts/website/winrm-openssh-remote-staging-ja.md`）
2. **Windows Server Core (Headless Console) Operations Guide**（`drafts/website/windows-server-core-headless-en.md` / `drafts/website/windows-server-core-headless-ja.md`）
3. **Multi-Team Staging Handoff Conventions (Platform / DBA / App Teams)**（`drafts/website/multi-team-handoff-conventions-en.md` / `drafts/website/multi-team-handoff-conventions-ja.md`）

## 同梱ファイル（9ファイル）

- `README.md`（本ファイル：適用手順・制約・重複確認記録）
- `website-winrm-servercore-handoff-manifest.json`（文書メタデータ・テーマ切替記録・未確定プレースホルダー一覧）
- `drafts/website/winrm-openssh-remote-staging-en.md` / `winrm-openssh-remote-staging-ja.md`
- `drafts/website/windows-server-core-headless-en.md` / `windows-server-core-headless-ja.md`
- `drafts/website/multi-team-handoff-conventions-en.md` / `multi-team-handoff-conventions-ja.md`
- `test_clean_website_winrm_servercore_handoff_pack.py`（オフライン検証ユニットテスト 5件）

## 検証済み CLI 1.0 契約と非捏造方針

- 記載するコマンドは検証済み CLI 1.0 契約（`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, `pgextwin --version`）のみに限定しています。
- 未確定の公開 URL・サポート窓口・更新日等は一切捏造せず、マニフェスト内で `null` としてプレースホルダー管理しています。

## Muse 適用手順（clean リポジトリ反映時）

1. `website-winrm-servercore-handoff-manifest.json` の `placeholders` に定義された全プレースホルダーを確定済みの公開値へ置換する。
2. 6文書（`drafts/website/*.md`）を clean Website リポジトリの対応パスへ配置し、ナビゲーションおよびサイト内リンクへ組み込む。
3. プレースホルダー残存がないことを確認し、clean 切替 Phase B の適用フローへ引き継ぐ。

## ローカル検証

```bash
python3 -m unittest docs/clean-website-winrm-servercore-handoff-pack-v1/test_clean_website_winrm_servercore_handoff_pack.py -v
```
