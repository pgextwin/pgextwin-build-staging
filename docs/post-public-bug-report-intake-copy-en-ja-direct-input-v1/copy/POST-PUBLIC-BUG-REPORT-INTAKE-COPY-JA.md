# 正式公開後 不具合報告受付文案（JA）

- **位置づけ**: 正式公開（`{{RELEASE_DATE}}`）後に利用者から寄せられる不具合報告の受付案内・必須情報ガイド・一次返信文案（JA版、`BR-01`〜`BR-06`）。
- **決定済みポリシー反映**: 個人メールアドレスは非公開（`mailto:` 0件）。一般質問は GitHub Discussions（`{{DISCUSSIONS_URL}}`）、不具合報告は GitHub Issues（`{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}`）、セキュリティ脆弱性報告は GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`）へ集約し、セキュリティ初回応答は **7日以内ベストエフォート** とします。計画的廃止は **90日前告知**（セキュリティ緊急時例外あり）。サイト計測ID `{{GA_ID}}` は W5 SEO 工程まで `null` 維持。
- **進捗分子**: 不具合報告受付文案直接入力 **`0/1 → 1/1`件 ready**（実受付・実送信 **`0/1`**・SEO **`0/6`**・上流承認 **`0/79`**・実送信 **`0/79`** 維持）。

---

### BR-01: 不具合報告受付案内・窓口振り分け（セキュリティ報告誘導含む）
pgextwin の品質向上にご協力いただきありがとうございます。内容に応じて以下の窓口をご利用ください。
- **ビルド・拡張バイナリの不具合**（Windows x64・PostgreSQL 15–19）: `{{PUBLIC_BUILD_ISSUES_URL}}` へ Issue を起票してください。
- **CLI 1.0・署名フィード・Webサイト／ドキュメントの不具合**: `{{PUBLIC_CATALOG_ISSUES_URL}}` へ Issue を起票してください。
- **使い方のご質問・拡張収録のご要望**: `{{DISCUSSIONS_URL}}` をご利用ください。
- **セキュリティ脆弱性のご報告**: 公開 Issue には投稿せず、GitHub の Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`）より非公開でご連絡ください（個人メールアドレスは非公開です。初回応答は 7日以内ベストエフォートで対応します）。

---

### BR-02: CLI 1.0 不具合報告 受付文案・必須診断情報ガイド
`pgextwin` CLI 1.0（`list`・`download`・`verify`・`install`）の不具合をご報告いただく際は、私的パスや認証情報を除いたうえで以下をお知らせください。
1. CLI リリースタグ（`{{CLI_RELEASE_TAG}}`）および SHA-256 検証結果
2. Windows x64 のバージョン／ビルド番号と PostgreSQL バージョン（15–19）
3. 実行したコマンドと終了コード（`0`〜`6` または `130`）
4. 機密情報を除外した `stderr` JSON 出力（`pgextwin.cli.result/v1`）と再現手順

---

### BR-03: 拡張バイナリ・PostgreSQL ロード不具合 受付文案
収録済み63拡張（PostgreSQL 15–19・Windows x64 計296枠）のバイナリ読み込みや動作不具合をご報告いただく際は、以下をお知らせください。
1. 拡張名・バージョン・対象 PostgreSQL メジャーバージョン（15–19）
2. 導入方法（`pgextwin install` または手動配置）と `verify` の結果
3. `CREATE EXTENSION` 実行時または PostgreSQL ログの正確なエラーメッセージ
4. 非収録29件の対象外であることの確認（`{{PUBLIC_CATALOG_SITE_URL}}` 参照）

---

### BR-04: カタログWebサイト・ドキュメント・リンク切れ 受付文案
`{{PUBLIC_CATALOG_SITE_URL}}` または `{{PUBLIC_DOCS_URL}}` のリンク切れ・表示崩れ・EN/JA 表記不備をご報告いただく際は、以下をお知らせください。
1. 該当ページの URL と言語（`EN` / `JA`）
2. ご利用ブラウザ・端末（匿名アクセス有無）
3. 確認された不具合内容と期待される表示・リンク先

---

### BR-05: 一次トリアージ受付・再現情報追加依頼文案
不具合のご報告ありがとうございます。内容を受領し、一次確認を開始しました。

Windows x64 環境で確実に再現確認するため、上記の未記載項目について差し支えない範囲で追記いただけますでしょうか。対応完了時期の確約はいたしかねますが、調査の進捗は本 Issue 上で随時ご案内いたします。

---

### BR-06: 修正完了・上流仕様境界クローズ案内文案
ご報告いただきありがとうございました。
- **pgextwin 側で修正した場合**: 修正および検証を完了して反映しました。最新リリース（`{{CLI_RELEASE_TAG}}`）で再確認いただき、再発する場合は再度お知らせください。
- **上流拡張本体の仕様・不具合の場合**: pgextwin は上流拡張の仕様を改変せず Windows x64 ビルドを提供しているため、`{{PUBLIC_CATALOG_SITE_URL}}` に記載の公式上流リポジトリでの報告・追跡をおすすめいたします。

---

## 本コピー束内の未確定 `null` トークン一覧（9件）

| トークン名 | 現在値 | 解消条件 |
| --- | --- | --- |
| `{{RELEASE_DATE}}` | `null` | 確定した正式公開日（YYYY-MM-DD）。 |
| `{{GA_ID}}` | `null` | W5 SEO 工程で発行する GA4 測定ID（受付文案非掲載・サイト側台帳維持）。 |
| `{{PUBLIC_BUILD_ISSUES_URL}}` | `null` | 公開 pgextwin/build の GitHub Issues 実URL。 |
| `{{PUBLIC_CATALOG_ISSUES_URL}}` | `null` | 公開 pgextwin/catalog の GitHub Issues 実URL。 |
| `{{PUBLIC_CATALOG_SITE_URL}}` | `null` | 公開カタログWebサイト実URL。 |
| `{{PUBLIC_DOCS_URL}}` | `null` | 公開済み EN / JA ドキュメント一覧実URL。 |
| `{{DISCUSSIONS_URL}}` | `null` | Phase B 有効化後の GitHub Discussions 実URL。 |
| `{{SECURITY_ADVISORY_URL}}` | `null` | Phase B 有効化後の Private Vulnerability Reporting 実URL。 |
| `{{CLI_RELEASE_TAG}}` | `null` | 確定した CLI 1.0 正式 GitHub Release タグ。 |
