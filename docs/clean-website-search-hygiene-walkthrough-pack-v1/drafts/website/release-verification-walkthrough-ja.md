# リリース検証・チェックサム監査ウォークスルー（Release Verification and Checksum Audit Walkthrough）

このウォークスルーでは、Windows 管理者やセキュリティレビュアーが、最初のカタログ照会から独立したディレクトリ全体検証までの一連の **pgextwin** 検証手順を順を追って確認できます。

## ステップ 1: CLI バイナリと契約の確認

すべての検証作業の冒頭で、使用する CLI バージョンを記録します。

```powershell
pgextwin --version
```

サポート対象は CLI 1.0 コマンド（`list`・`download`・`verify`・`COMMAND --help`・`--version`）のみであり、ステージング中に PostgreSQL や Windows サービスへの変更は一切発生しません。

## ステップ 2: 署名付きカタログエントリの照会

対象の PostgreSQL メジャーバージョン（`15`〜`19`）とアーキテクチャ（`x64` または `x86`）を指定して、署名付きカタログフィード（`pgextwin.catalog.feed/v1`）を確認します。

```powershell
pgextwin list --pg 17 --arch x64 --origin central --json
```

## ステップ 3: 新規ディレクトリへのステージング取得

既存の親ディレクトリ配下に、新しい ASCII フォルダ名を指定してダウンロードします。

```powershell
pgextwin download <NAME> --pg 17 --arch x64 --output .\audit_pg17_x64 --json
```

ダウンロード中、`pgextwin` は元バイト列の転送と再検証を行います。完了レシートおよび署名付きフィード証跡は、選択した全対象が成功した場合にのみ `.\audit_pg17_x64` へ保存されます。

## ステップ 4: 独立したディレクトリ全体検証の実行

配置担当チームへ引き渡す前に、ステージングディレクトリ全体を検証します。

```powershell
pgextwin verify .\audit_pg17_x64 --json
```

- `pgextwin verify` は**アーキテクチャによる絞り込みなし**でディレクトリ全体を検証します。
- 終了コード `0` を確認した場合にのみ次工程へ進みます。検証に失敗した場合は直ちにディレクトリを隔離し、`{{INCIDENT_RESPONSE_GUIDE_URL}}` に従ってください。

## 関連ガイド

- 署名付きフィード・レシート・証跡ガイド: `{{SIGNED_FEED_PROOFS_GUIDE_URL}}`
- サプライチェーン検証・監査ガイド: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
- ステージングディレクトリ命名・整理ルール: `{{STAGING_HYGIENE_GUIDE_URL}}`
- インシデント対応ガイド: `{{INCIDENT_RESPONSE_GUIDE_URL}}`
