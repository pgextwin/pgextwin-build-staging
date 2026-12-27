# 社内 IT 連絡・変更ウィンドウ告知テンプレート集

最終更新日: {{LAST_UPDATED_DATE}}

運用チームや DBA がメンテナンスウィンドウ向けに検証済みの `pgextwin` 拡張機能バンドルを準備した際、アプリ開発チームやセキュリティ審査担当へ正確な情報を共有することで承認・展開が円滑になります。以下は `pgextwin` の非侵襲ステージング契約に沿った再利用可能な連絡テンプレートです。

## 変更前ステージング完了連絡テンプレート

取得ホスト上で `pgextwin download` および `pgextwin verify DIR` が合格した後に利用してください。

```text
件名: [変更連絡] PostgreSQL 拡張機能 検証済みステージングバンドル準備完了（<環境> / PG <MAJOR> <ARCH>）

- 変更チケット番号: <TICKET_ID>
- 予定メンテナンスウィンドウ: <DATE_TIME_TZ>
- 対象 PostgreSQL メジャー / アーキテクチャ: PG <15-19> / <x64|x86>
- 使用 pgextwin CLI バージョン: <`pgextwin --version` の出力>
- 取得条件: --origin <central|external|standalone|all> --pg <MAJOR|all> --arch <x64|x86|all>
- 検証済みステージングディレクトリ: <STAGING_FOLDER_NAME>
- オフライン検証結果: PASS（`pgextwin verify <DIR> --json` の証跡をチケット添付済み）
- 責務範囲注記: `pgextwin` は取得と整合性検証のみを実施します。PostgreSQL への配置・有効化は承認済みメンテナンスウィンドウ内で DBA 手順書に従って実施します。
```

## 実行担当 DBA 向け引き継ぎメモ

`pgextwin list --json` および `pgextwin verify DIR --json` の保存結果をチケットに添付し、実行担当 DBA が配置直前に対象ホスト上で再検証できるようにします。

```powershell
pgextwin verify <STAGING_DIR> --json
```

## 連絡文の正確性を保つための注意点

社内連絡には未確認のハッシュ値・推測したリリース日・存在しない CLI フラグを記載しないでください。常に実際の実行環境から得た `pgextwin --version` および `pgextwin verify DIR --json` の出力をそのまま転記してください。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
