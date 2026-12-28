# pgextwin 公開のお知らせ：Windows 向け PostgreSQL 15〜19 拡張カタログと非侵襲検証 CLI

- **正式切替日**: `2026-12-28`
- **CLI リリース（`cli-v1.0.0`）**: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
- **拡張機能リリース（63拡張・296枠）**: https://github.com/pgextwin/build/releases
- **カタログ Web サイト**: https://pgextwin.github.io/catalog
- **署名付きフィード固定 URL**: https://pgextwin.github.io/catalog/feed/v1/current.json
- **リポジトリ**: https://github.com/pgextwin/build | https://github.com/pgextwin/catalog

Windows 向け PostgreSQL 15〜19 拡張機能のビルド・署名付きカタログフィード・非侵襲検証 CLI を提供する非公式オープンソースプロジェクト **pgextwin** を公開しました。

## 主な提供内容

- **63 拡張・296 枠（PostgreSQL 15〜19 対応）**: Windows 向け拡張レシピ・ビルド定義および上流ライセンス・第三者通知を `pgextwin/build` に整備しています。
- **署名付きカタログフィード（`pgextwin.catalog.feed/v1`）**: `pgextwin/catalog` から暗号署名付きフィードを配信し、ファイル単位の SHA-256 検証に対応しています。
- **非侵襲 Windows CLI（`pgextwin`、`cli-v1.0.0`）**:
  - `pgextwin list` — 利用可能な拡張機能・origin・カテゴリ・対応 PostgreSQL バージョンを一覧表示
  - `pgextwin download` — 指定した新規 `--output DIR` へ検証済みアーカイブを取得
  - `pgextwin verify` — 署名付きフィードと SHA-256 チェックサムによりオフライン検証
  - PostgreSQL 本体、Windows サービス、Windows レジストリを変更せず、外部設定ファイルや独自の `PGEXTWIN_*` 環境変数にも依存しない設計です。
- **非収録 29 件の理由公開**: 審査済みで非収録とした 29 件について、確認状況の事実メモと公式上流リンクをカタログ Web サイト上で公開しています。

## クイックスタート

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_run01
pgextwin verify C:\pgextwin-staging\pg17_x64_run01
```

## ドキュメント・サポート・セキュリティ窓口

- **ドキュメントハブ（日英）**: https://pgextwin.github.io/catalog
- **CLI リリース・バイナリ（`cli-v1.0.0`）**: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
- **拡張機能リリース（`pgextwin/build`）**: https://github.com/pgextwin/build/releases
- **コミュニティサポート**: 質問やフィードバックは GitHub Discussions へお寄せください。
- **セキュリティ報告**: 脆弱性報告は GitHub Private Vulnerability Reporting へ集約しています（初回応答は 7 日以内のベストエフォート、個人メールアドレス非公開）。
- **プライバシー方針・利用規約**: アクセス解析の取り扱いを含むプライバシー方針および利用規約はドキュメントハブに掲載しています。

*pgextwin は非公式のコミュニティプロジェクトであり、PostgreSQL Global Development Group や各上流拡張開発元による公式提供・支援・推奨ではありません。*
