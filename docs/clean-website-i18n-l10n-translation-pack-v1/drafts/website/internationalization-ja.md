# 国際化ガイド（Internationalization / i18n）

多言語・多地域の Windows 環境において、`pgextwin` が文字コード、ロケール非依存の CLI 入力、およびタイムゾーン表記をどのように扱うかを説明します。

## 1. 文字コードと UTF-8

- ドキュメント、カタログメタデータ、および CLI の `--json` 構造化出力は UTF-8 を前提としています。
- Windows コンソールや PowerShell で `pgextwin list --json` や `pgextwin verify DIR --json` の出力を保存する際は、OS のコードページ差異による文字化けを防ぐため UTF-8（`Out-File -Encoding utf8` 等）を明示してください。

## 2. ロケール非依存の CLI 出力フォルダ規則（`--output DIR`）

Windows のシステムロケール差による不具合を防ぐため、`pgextwin download` の `--output DIR` には ASCII 命名規則が適用されます。
- `DIR` は既存の親ディレクトリ配下に作成する **新規フォルダ名** であること。
- 使用可能文字は半角英字（`A–Z`, `a–z`）、半角数字（`0–9`）、ハイフン（`-`）、アンダースコア（`_`）のみとし、Windows 予約デバイス名は使用不可。

## 3. タイムゾーンおよび PostgreSQL ロケール設定

- `pgextwin` は非侵襲であり、Windows のシステムロケールや PostgreSQL のエンコーディング・照合順序・タイムゾーン設定を変更しません。
- 運用ログやリリース情報では、`UTC` や `JST` などタイムゾーンを明示した曖昧さのない日時表記を推奨します。
- Website の自動ロケール切替仕様は要確認です（`{{SITE_LOCALE_POLICY_URL}}`）。関連: ローカライゼーションガイド（`{{WEBSITE_LOCALIZATION_JA_URL}}`）。
