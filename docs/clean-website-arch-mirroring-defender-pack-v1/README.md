# Clean Website Architecture Selection / Bulk Mirroring / Windows Defender & SmartScreen Guides (EN/JA) Direct-Input Pack v1

公開ドキュメント第32弾（テーマ切替）として、pgextwin 公開 Website 向けの以下3テーマ（英語版・日本語版 計6文書）を clean リポジトリへそのまま適用できる直接入力パックとして整備しました。

## 重複確認とテーマ切替の根拠

着工前に既存の公開ドキュメントパック（第1〜31弾、PR `#1312`〜`#1355`）を確認した結果、当初依頼された3テーマは既存 open ドラフトPRと重複していました。

- `Configuration Management & Environment Variables` → **#1345**（第21弾 `rehearsal/clean-website-config-env-settings-pack-v1`: `configuration-en/ja.md`, `environment-variables-en/ja.md`, `settings-reference-en/ja.md`）と重複
- `Logging, Diagnostics & Support Bundles` → **#1347**（第23弾 `error-messages-diagnostics-en/ja.md`）および **#1352**（第28弾 `audit-logging-evidence-en/ja.md`）と重複
- `Telemetry & Privacy Controls` → **#1322**（第5弾 `privacy-en/ja.md`）および **#1352**（第28弾 `data-retention-privacy-ops-en/ja.md`）と重複

そのため、第1〜31弾（`#1355` まで）および関連PR（`#930`, `#1120`, `#1224`, `#1291`, `#1307`, `#1308`, `#1309`）と一切重複しない、未着手の公開面文書3テーマ（EN/JA 計6文書）へ切り替えました。

1. **Architecture Selection (`x64` vs `x86`) & Standalone Tools**（`drafts/website/arch-selection-standalone-en.md` / `drafts/website/arch-selection-standalone-ja.md`）
2. **Bulk Mirroring & Fleet Distribution Preparation**（`drafts/website/bulk-mirroring-fleet-prep-en.md` / `drafts/website/bulk-mirroring-fleet-prep-ja.md`）
3. **Windows Defender, SmartScreen & Antivirus Handling**（`drafts/website/windows-defender-smartscreen-en.md` / `drafts/website/windows-defender-smartscreen-ja.md`）

## 同梱ファイル（9ファイル）

- `README.md`（本ファイル：適用手順・制約・重複確認記録）
- `website-arch-mirroring-defender-manifest.json`（文書メタデータ・テーマ切替記録・未確定プレースホルダー一覧）
- `drafts/website/arch-selection-standalone-en.md` / `arch-selection-standalone-ja.md`
- `drafts/website/bulk-mirroring-fleet-prep-en.md` / `bulk-mirroring-fleet-prep-ja.md`
- `drafts/website/windows-defender-smartscreen-en.md` / `windows-defender-smartscreen-ja.md`
- `test_clean_website_arch_mirroring_defender_pack.py`（オフライン検証ユニットテスト 5件）

## 検証済み CLI 1.0 契約と非捏造方針

- 記載するコマンドは検証済み CLI 1.0 契約（`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, `pgextwin --version`）のみに限定しています。
- `pgextwin` はソフトウェアのインストール・アップグレード・アンインストール、PostgreSQL/DB の変更、外部設定ファイルや独自環境変数（`PGEXTWIN_*`）の読み込みを行わない非侵襲設計である点を明記しています。
- 未確定の公開 URL・署名者名・証明書サムプリント・連絡先・更新日などは推測せず、`website-arch-mirroring-defender-manifest.json` 内で `null` として管理し、本文中はプレースホルダーで保持しています。

## Muse 適用手順（clean リポジトリ反映時）

1. `website-arch-mirroring-defender-manifest.json` の `placeholders` に定義された全プレースホルダーを、確定済みの公開値へ置換する。
2. 6文書（`drafts/website/*.md`）を clean Website リポジトリの対応パスへ配置し、ナビゲーションおよびサイト内リンクへ組み込む。
3. プレースホルダー残存がないことを確認し、clean 切替 Phase B の適用フローへ引き継ぐ。

## ローカル検証

```bash
python3 -m unittest docs/clean-website-arch-mirroring-defender-pack-v1/test_clean_website_arch_mirroring_defender_pack.py -v
```
