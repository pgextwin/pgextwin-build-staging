# マルチチーム間ステージング引き継ぎ規約ガイド（Platform / DBA / App）

最終更新日: {{LAST_UPDATED_DATE}}

規模の大きい組織では、外部バイナリの取得担当、PostgreSQL サーバー運用担当、アプリケーション開発担当が分かれていることが一般的です。本ガイドでは、`pgextwin` の非侵襲ステージングモデルを活かしたチーム間の引き継ぎ規約を定義します。

## 役割分担の明確化

- **プラットフォーム／取得担当チーム**: 署名付きカタログフィード（`pgextwin.catalog.feed/v1`）に対して `pgextwin list` および `pgextwin download` を実行し、新規 `--output DIR` を `pgextwin verify DIR` で検証したうえで読み取り専用バンドルとして引き渡す。
- **DBA／データベース運用チーム**: 引き渡された検証済みディレクトリを受領し、展開前に対象ホストまたは踏み台ホストで `pgextwin verify DIR` を再実行し、承認済みメンテナンスウィンドウ内で配置する。
- **アプリケーション開発チーム**: 本番ホスト上で個別ダウンロードを行うのではなく、必要な拡張機能名・対象 PostgreSQL メジャー（`15`〜`19`）・アーキテクチャ（`x64` / `x86`）を変更依頼として明示する。

## 引き継ぎ時の標準チェックリスト

プラットフォームチームから DBA チームへステージングディレクトリを引き継ぐ際は、以下の4点を揃えて渡してください。

1. 取得時に記録した `pgextwin --version` の出力。
2. 実行した正確なフィルタ条件（`--origin`、`--pg`、`--arch`、および任意指定の `--category` またはパッケージ `NAME`）。
3. ダウンロードファイル・完了レシート・署名付きフィード証跡（`pgextwin.catalog.feed/v1`）を改変せず保持したステージングディレクトリ本体。
4. `pgextwin verify DIR --json` の検証結果出力。

```powershell
pgextwin --version
pgextwin verify .\handoff-teamA-pg17-x64 --json > handoff-verify-teamA-pg17-x64.json
```

## チーム別バンドルの分離管理

`--output DIR` は新規フォルダ名（ASCII 英数字・`-`・`_` のみ、Windows 予約デバイス名不可）を要求するため、`handoff-teamA-pg17-x64` や `handoff-shared-standalone-x64` のようにチーム識別子を含む命名規則を統一してください。`standalone` ツールは数値の `--pg MAJOR` 指定とは別フォルダに分離し、各チームへ必要な構成のみを引き渡します。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
