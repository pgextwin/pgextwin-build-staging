# pgextwin build

PostgreSQLの拡張機能をWindows x64でビルド・検証します。お使いのPostgreSQLのメジャーバージョンに合う配布物を選び、SHA-256と利用できる来歴証明を確認してください。

[カタログ](https://pgextwin.github.io/catalog/ja/)にインストール方法、対応範囲、ライセンスを掲載します。中央で配布するパッケージは[リリース一覧](https://github.com/pgextwin/build/releases)に掲載します。拡張機能自体の開発・保守は各上流プロジェクトが行い、配布物には該当するライセンスと第三者通知を添えます。

**ステージング運用方針：** 本リポジトリは `pgextwin/build` 向けのステージング環境であり、試行・候補検証・事前検収はすべてここに閉じ込めます。
承認済み全 PostgreSQL 枠のビルドと ZIP 検収に合格した定義のみを綺麗な PR で本番 `pgextwin/build` へ移行し、新規移行は `windows.1` タグ 1 回で正式ビルド・最終検収・カタログ反映・CLI 実測まで完了させます。
詳細な移行手順と例外規定は [AGENTS.md](AGENTS.md) を参照してください。

**ライセンス：** pgextwinが作成したビルド用ツールと文書には [PostgreSQL License](LICENSE) を適用します。第三者の拡張・同梱ライブラリ・上流コードを含むパッチには、それぞれの出典の条件と表示が適用されます。[第三者通知](THIRD-PARTY-NOTICES.md)を参照してください。

[English](README.md)
