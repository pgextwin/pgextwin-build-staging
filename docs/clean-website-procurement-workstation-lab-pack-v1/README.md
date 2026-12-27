# Clean Website Enterprise Procurement / Developer Workstation / Classroom & Lab Guides (EN/JA) Direct-Input Pack v1

公開ドキュメント第34弾（テーマ切替）として、pgextwin 公開 Website 向けの以下3テーマ（英語版・日本語版 計6文書）を clean リポジトリへそのまま適用できる直接入力パックとして整備しました。

## 重複確認とテーマ切替の根拠

着工前に `pgextwin/pgextwin-build-staging` の既存公開ドキュメントパック（第1〜33弾、PR `#1312`〜`#1357`）を確認した結果、当初依頼された3題材は既存 open ドラフトPRとすべて重複していました。

- `Incident Response & Status Communication` → **#1344**（第20弾 `rehearsal/clean-website-operations-incident-maintenance-pack-v1`: `incident-response-en.md` / `incident-response-ja.md`）と重複
- `Accessibility, Localization & Language Support` → **#1322**（第5弾 `accessibility-en.md` / `accessibility-ja.md`）および **#1341**（第18弾 `internationalization-en/ja.md`, `localization-en/ja.md`, `translation-en/ja.md`）と重複
- `Community Support, Office Hours & Escalation Paths` → **#1317**（第2弾 `SUPPORT.md` / `SUPPORT_ja.md`）および **#1338**（第16弾 `community-en/ja.md`, `governance-en/ja.md`）と重複

そのため、第1〜33弾（`#1357` まで）および関連PR（`#930`, `#1120`, `#1224`, `#1291`, `#1307`, `#1308`, `#1309`）と重複しない、未着手の公開面文書3テーマ（EN/JA 計6文書）へ切り替えました。

1. **Enterprise Procurement & Security Review Guide**（`drafts/website/enterprise-procurement-review-en.md` / `drafts/website/enterprise-procurement-review-ja.md`）
2. **Developer Workstation & Local Sandbox Setup Guide**（`drafts/website/developer-workstation-setup-en.md` / `drafts/website/developer-workstation-setup-ja.md`）
3. **Classroom, Lab & Training Workshop Playbook**（`drafts/website/classroom-lab-training-en.md` / `drafts/website/classroom-lab-training-ja.md`）

## 同梱ファイル（9ファイル）

- `README.md`（本ファイル：適用手順・制約・重複確認記録）
- `website-procurement-workstation-lab-manifest.json`（文書メタデータ・テーマ切替記録・未確定プレースホルダー一覧）
- `drafts/website/enterprise-procurement-review-en.md` / `enterprise-procurement-review-ja.md`
- `drafts/website/developer-workstation-setup-en.md` / `developer-workstation-setup-ja.md`
- `drafts/website/classroom-lab-training-en.md` / `classroom-lab-training-ja.md`
- `test_clean_website_procurement_workstation_lab_pack.py`（オフライン検証ユニットテスト 5件）

## 検証済み CLI 1.0 契約と非捏造方針

- 記載するコマンドは検証済み CLI 1.0 契約（`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, `pgextwin --version`）のみに限定しています。
- 外部認証（SOC 2 / ISO 27001 等）・SLA・公開 URL・連絡先・ライセンス表示 URL・更新日など未確定項目は一切捏造せず、マニフェスト内で `null` としてプレースホルダー管理しています。

## Muse 適用手順（clean リポジトリ反映時）

1. `website-procurement-workstation-lab-manifest.json` の `placeholders` に定義された全プレースホルダーを確定済みの公開値へ置換する。
2. 6文書（`drafts/website/*.md`）を clean Website リポジトリの対応パスへ配置し、ナビゲーションおよびサイト内リンクへ組み込む。
3. プレースホルダー残存がないことを確認し、clean 切替 Phase B の適用フローへ引き継ぐ。

## ローカル検証

```bash
python3 -m unittest docs/clean-website-procurement-workstation-lab-pack-v1/test_clean_website_procurement_workstation_lab_pack.py -v
```
