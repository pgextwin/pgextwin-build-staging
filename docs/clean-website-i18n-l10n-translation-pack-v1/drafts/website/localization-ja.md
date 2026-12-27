# ローカライゼーションガイド（Localization / l10n）

`pgextwin` の Website および公開ドキュメントにおける言語・地域別の表示および書式ルールを説明します。

## 1. 対応ドキュメント言語

- 主要対応言語は **英語（`en`）** および **日本語（`ja`）** の 2 言語とし、1:1 のページ対応を維持します。
- 英語・日本語以外の追加言語対応は現時点で要確認です（`{{ADDITIONAL_LOCALES_STATUS}}`）。

## 2. 技術記法の非翻訳ルール

見出し・本文・運用上の補足は各言語で自然な表現にローカライズしつつ、以下の技術識別子は全言語で原文のまま統一します。
- CLI コマンド（`pgextwin list`, `pgextwin download`, `pgextwin verify DIR`, `pgextwin COMMAND --help`, `pgextwin --version`）
- オプション名および列挙値（`--origin central|external|standalone|all`, `--category extensions|spatial|tools|drivers`, `--pg MAJOR|all`, `--arch x64|x86|all`, `--output DIR`, `--json`）
- SQL 構文および PostgreSQL システムビュー名（`pg_extension`, `shared_preload_libraries`）

## 3. 日時・数値の書式方針

ドキュメント、変更履歴、不具合報告では、日英双方の読者にとって解釈の揺れが生じない ISO 形式の日付（`YYYY-MM-DD`）と明示的なタイムゾーン表記（`UTC` / `JST`）を使用します。関連: 翻訳ガイド（`{{WEBSITE_TRANSLATION_JA_URL}}`）。
