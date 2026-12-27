# 拡張機能のランタイム依存と有効化境界チェックリスト

最終更新日: {{LAST_UPDATED_DATE}}

`pgextwin` は意図的に「検証済みステージング」までを責務範囲としています。`pgextwin` の検証境界と、その先の Windows／PostgreSQL 側での有効化手順を明確に分けて把握しておくことで、起動時エラーや `CREATE EXTENSION` 失敗を未然に防げます。

## `pgextwin` が引き渡し前に検証する範囲

以下のようにステージングと検証を実行した時点で、`pgextwin` は取得物の整合性を保証します。

```powershell
pgextwin download NAME --pg 17 --arch x64 --output .\stage-pg17-x64-ext
pgextwin verify .\stage-pg17-x64-ext
```

- ダウンロードした全ファイルの元バイト列が再照合されていること。
- 選択全体の成功後にのみ、完了レシートと署名付きカタログフィード証跡（`pgextwin.catalog.feed/v1`）が保存されていること。
- 既存の PostgreSQL ディレクトリ、`postgresql.conf`、Windows サービス、データベーススキーマに一切変更を加えていないこと。

## 運用担当者が確認すべきランタイム前提条件

検証済みファイルを PostgreSQL サーバーへ配置して有効化する前に、各上流拡張機能の公式ドキュメントで以下を確認してください。

1. **アーキテクチャと PostgreSQL メジャーの一致**: 取得時の `--pg MAJOR`（`15`〜`19`）と `--arch`（`x64` / `x86`）が稼働中の PostgreSQL サーバー本体と一致していること。
2. **Windows ランタイム DLL**: 上流拡張機能が要求するシステムランタイム（Microsoft Visual C++ 再頒布可能パッケージ等）が対象ホストに導入済みであること。
3. **`shared_preload_libraries` の要否**: 一部の拡張機能は `postgresql.conf` への登録と PostgreSQL サービス再起動を行った後でないと `CREATE EXTENSION` が成功しません。
4. **拡張機能間の依存順序**: 別の拡張機能や標準 `contrib` モジュールに依存する場合、前提となる拡張機能が先に利用可能であること。

## 安全な有効化ステップ

1. ファイル配置の直前に、対象ホスト上で `pgextwin verify DIR` を実行する。
2. 同一メジャーバージョン・同一アーキテクチャの非本番 PostgreSQL 環境で配置と `CREATE EXTENSION` を検証する。
3. 正常起動と拡張機能の有効化を確認した後に、検証済みディレクトリを本番環境へ展開する。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
