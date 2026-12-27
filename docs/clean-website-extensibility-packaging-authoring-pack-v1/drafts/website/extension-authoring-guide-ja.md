# Windows 向け拡張作者ガイド（Extension Authoring Guide for Windows）

このガイドでは、上流の PostgreSQL 拡張機能作者に向けて、Windows 上で安定してビルド・検証でき、**pgextwin** を通じて安全に配布しやすくするための実践的な推奨事項をまとめます。

## Windows 移植性チェックリスト

- **明示的なシンボルエクスポート**: Windows の DLL リンカーがシンボルを確実に公開できるよう、公開 C エントリポイントには `PGDLLEXPORT`（および `PG_MODULE_MAGIC` / `PG_FUNCTION_INFO_V1`）を付与してください。
- **POSIX 固有依存の回避**: Unix 専用ヘッダー、`fork()`、POSIX パス区切り、GNU 独自コンパイラ拡張に依存する箇所は、PostgreSQL 標準の移植性ヘルパーや条件分岐で吸収してください。
- **Unix 固定パスの排除**: `/tmp` や Unix 固有のディレクトリ区切りをハードコードせず、PostgreSQL の構成・パスヘルパーを使用してください。

## リリース管理とメタデータの明確化

- **不変のバージョンタグ**: `.control` ファイルおよび SQL スクリプト名と一致するバージョン番号で、再現可能なタグ付きソースリリースを公開してください。
- **明示的なライセンスと通知**: リポジトリルートに明確な `LICENSE`（または `COPYING`）ファイルと必要な第三者 `NOTICE` ファイルを配置してください。ライセンス表記が不明確・矛盾する場合はカタログ収録が保留（`HOLD`）されます。
- **依存関係の明記**: 対応する PostgreSQL メジャーバージョン（`15`〜`19`）、`.control` の `requires`、およびビルド時・実行時に必要な外部共有ライブラリを明記してください。

## スモークテストと上流連携

- 外部ネットワークに依存せず Windows ビルドパイプライン上で読み込み確認ができる、最小限で決定論的な SQL スモークテスト（例: `CREATE EXTENSION` と軽量クエリ）を用意することを推奨します。
- 公開チャネル開設後のカタログ収録相談や Windows パッケージングに関する連絡は、`{{CONTRIBUTING_GUIDE_URL}}` および `{{ISSUE_TRACKER_URL}}` に従ってください。

## 関連ガイド

- カスタム拡張パッケージングの概要: `{{CUSTOM_PACKAGING_GUIDE_URL}}`
- 拡張性・外部ラッパー連携パターン: `{{EXTENSIBILITY_PLUGIN_GUIDE_URL}}`
- ライセンス・第三者通知の要件: `{{LICENSING_GUIDE_URL}}`
- pgextwin へのコントリビュート: `{{CONTRIBUTING_GUIDE_URL}}`
