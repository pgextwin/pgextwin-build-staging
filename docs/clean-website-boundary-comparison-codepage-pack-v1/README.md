# Clean Website Extension Runtime Boundary / Verified Staging vs. Manual / Windows Code Page & UTF-8 Guides (EN/JA) Direct-Input Pack v1

公開ドキュメント第38弾（pack38・テーマ切替）として、pgextwin 公開 Website 向けの以下3テーマ（英語版・日本語版 計6文書）を clean リポジトリへそのまま適用できる直接入力パックとして整備しました。

## 重複確認とテーマ切替の根拠

着工前に `pgextwin/pgextwin-build-staging` の既存公開ドキュメントパック（第1〜37弾、PR `#1312`〜`#1361`）およびプロジェクト事実を確認した結果、当初依頼された3題材は既存 open ドラフトPRとの重複および未確定の商用前提（保険・免責・有償コンサルティング）を含むため、未着手の公開面文書テーマへ切り替えました。

- `Export Controls & Sanctions Compliance` → **#1352**（第28弾 `compliance-regulatory-mapping-en/ja.md`）と重複
- `Insurance, Indemnity & Liability Allocation` → **#1322**（第5弾 `terms-en/ja.md`）および **#1340**（第17弾 `licensing-en/ja.md`）と重複（また商用保険・個別補償契約は未提供のため捏造回避）
- `Professional Services & Consulting Engagement` → **#1358**（第34弾 `enterprise-procurement-review-en/ja.md`）および **#1361**（第37弾 `sponsorship-funding-sustainability-en/ja.md`）と重複（商用コンサルティング提供は未確認のため捏造回避）

切替先テーマ（第1〜37弾 `#1361` までおよび関連PRと重複なし・Website向け EN/JA 計6文書）:

1. **Extension Runtime Dependencies & Activation Boundary Checklist**（`drafts/website/extension-runtime-boundary-en.md` / `drafts/website/extension-runtime-boundary-ja.md`）
2. **Why `pgextwin`: Verified Staging vs. Manual Binary Downloads**（`drafts/website/verified-staging-vs-manual-en.md` / `drafts/website/verified-staging-vs-manual-ja.md`）
3. **Windows Console Code Pages, UTF-8 Output & ASCII Path Rules**（`drafts/website/windows-codepage-utf8-paths-en.md` / `drafts/website/windows-codepage-utf8-paths-ja.md`）

## 同梱ファイル（9ファイル）

- `README.md`（本ファイル：適用手順・制約・重複確認記録）
- `website-boundary-comparison-codepage-manifest.json`（文書メタデータ・テーマ切替記録・未確定プレースホルダー一覧）
- `drafts/website/extension-runtime-boundary-en.md` / `extension-runtime-boundary-ja.md`
- `drafts/website/verified-staging-vs-manual-en.md` / `verified-staging-vs-manual-ja.md`
- `drafts/website/windows-codepage-utf8-paths-en.md` / `windows-codepage-utf8-paths-ja.md`
- `test_clean_website_boundary_comparison_codepage_pack.py`（オフライン検証ユニットテスト 5件）

## 検証済み CLI 1.0 契約と非捏造方針

- 記載するコマンドは検証済み CLI 1.0 契約（`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, `pgextwin --version`）のみに限定しています。
- 未確定の公開 URL・サポート窓口・更新日・外部ツール比較数値等は一切捏造せず、マニフェスト内で `null` としてプレースホルダー管理しています。

## Muse 適用手順（clean リポジトリ反映時）

1. `website-boundary-comparison-codepage-manifest.json` の `placeholders` に定義された全プレースホルダーを確定済みの公開値へ置換する。
2. 6文書（`drafts/website/*.md`）を clean Website リポジトリの対応パスへ配置し、ナビゲーションおよびサイト内リンクへ組み込む。
3. プレースホルダー残存がないことを確認し、clean 切替 Phase B の適用フローへ引き継ぐ。

## ローカル検証

```bash
python3 -m unittest docs/clean-website-boundary-comparison-codepage-pack-v1/test_clean_website_boundary_comparison_codepage_pack.py -v
```
