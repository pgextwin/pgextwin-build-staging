# pgextwin build

> `pgextwin/build`（ID `1512723678`, ベースライン `01b8be6266b5054ec5f5f695828309f8c1e22beb`）の Phase B 公開切替向け下書きです。Phase B 完了までは公開切替を行わないでください。

PostgreSQL 15〜19 向けの拡張機能を Windows x64 でビルド・検証するリポジトリです。お使いの PostgreSQL メジャーバージョンに適合する配布物を選び、導入前に SHA-256 チェックサムおよび利用可能な来歴証明を確認してください。

## 関連リンク

- **カタログ・導入手順**: [pgextwin カタログ]({{SITE}}ja/)
- **中央配布パッケージ一覧**: [GitHub Releases](https://github.com/pgextwin/build/releases)
- **CLI・署名付きカタログ検証**: `pgextwin/catalog`（`list` / `download` / `verify` / `install`）を参照してください。

## 対象範囲と検証方針

- **対象環境**: Windows x64（PostgreSQL 15 / 16 / 17 / 18 / 19）
- **配布物ごとの検証**: 各中央配布アーカイブには SHA-256、該当ライセンス、および第三者通知を同梱します。
- **上流との関係**: 拡張機能本体の開発・保守は各上流プロジェクトが行い、pgextwin は上流ライセンス条件を保持したまま Windows x64 向けビルドと検証を提供します。

## ライセンス

pgextwin が作成したビルド用ツールと文書には [PostgreSQL License](LICENSE) を適用します。第三者の拡張・同梱ライブラリ・上流コードを含むパッチには、それぞれの出典の条件と表示が適用されます。[第三者通知](THIRD-PARTY-NOTICES.md)を参照してください。

[English](README.md)
