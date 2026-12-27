# Windows 踏み台サーバー（Bastion / Jump-Host）ステージング運用ガイド

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}`

## 1. 目的と構成上の位置づけ

ネットワーク分離された企業環境では、PostgreSQL サーバーから外部インターネットへ直接接続できない構成が一般的です。運用担当者は、堅牢化された Windows 踏み台サーバー（Bastion / Jump-Host）上で拡張機能パッケージをステージング・検証し、検証済みディレクトリを隔離された内部データベースゾーンへ転送します。本ガイドでは、`pgextwin` を踏み台運用へ組み込む手順を解説します。

## 2. 踏み台サーバーに適した pgextwin の特性

- **インストール不要・常駐サービスなし**: `pgextwin` は単体実行ファイルとして動作し、Windows サービスの登録、レジストリ変更、PostgreSQL 本体への介入を行いません。
- **永続的な暗黙状態なし**: 外部設定ファイルや独自の `PGEXTWIN_*` 環境変数を参照しないため、複数の運用担当者が踏み台サーバーを共有しても、他者の設定が意図せず引き継がれることがありません。
- **自己完結型の引き渡しディレクトリ**: 成功した `pgextwin download` は、取得済みファイル・完了レシート・署名済み `pgextwin.catalog.feed/v1` 証跡を単一の新規 `--output DIR` にまとめて出力します。

## 3. 踏み台サーバー上でのステージング手順

既存のステージングルート配下に、変更チケット単位の新規出力フォルダを指定して実行します（ASCII 英数字、`-`、`_` のみ。`CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9` の予約デバイス名は不可）。

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output D:\bastion_stage\chg_20261227_pg17_x64 --json
pgextwin verify D:\bastion_stage\chg_20261227_pg17_x64 --json
```

踏み台上で一括ステージング（`pgextwin download --all`）を行う場合は、必ず `--origin` と `--arch` を明示してください。`standalone` ツールを含める場合は、数値の `--pg MAJOR`（`15`–`19`）を指定せず `--origin standalone --pg all` を使用します。

## 4. ネットワーク境界を安全に越える手順

1. **転送前検証**: `pgextwin verify DIR --json` が成功するまで、ステージングディレクトリを踏み台サーバー外へ持ち出さないでください。
2. **ディレクトリ一式の完全転送**: 完了レシートと署名済みフィード証跡を含め、`DIR` 全体を改変せずに社内承認済みの転送経路（`{{BASTION_TRANSFER_CHANNEL}}`）で内部ゾーンへ転送します。
3. **内部ゾーンでのオフライン再検証**: 転送完了後、内部ゾーン側で再度 `pgextwin verify DIR --json` をオフライン実行し、転送中の破損や欠落がないことを確認します。`pgextwin verify DIR` はアーキテクチャフィルタなしでディレクトリ全体を検証するため、1 ファイルの欠損や改変も即座に検知されます。

## 5. 踏み台セッションの衛生管理と後片付け

共有踏み台サーバーに古いステージングディレクトリを残さないよう、次を徹底します。

- `pgextwin --version` の出力と、転送前・転送後それぞれの `pgextwin verify DIR --json` の結果を変更管理チケット（`{{CHANGE_TICKET_SYSTEM}}`）へ保管する。
- 内部ゾーン側でオフライン検証の成功を確認したら、踏み台サーバー上の一時ステージングディレクトリを削除する。
- 踏み台セッション内でコマンド仕様を確認したい場合は、`pgextwin COMMAND --help` を直接実行する。

## 6. 運用チェックリスト

- 踏み台上の `pgextwin.exe` が承認済みリリースバイナリと一致していること。
- 変更チケットごとに一意な新規 `--output DIR` を使用すること。
- 転送前（踏み台側）と転送後（内部ゾーン側）の双方で `pgextwin verify DIR --json` が成功していること。
- 引き渡し完了後、踏み台上の作業ディレクトリを確実に撤去すること。
