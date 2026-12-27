# GPO 制限下の企業ワークステーション利用ガイド

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}`

## 1. 概要

企業の Windows ワークステーションでは、グループポリシー（GPO）によってローカル管理者権限の昇格禁止、スクリプト実行制限、システムディレクトリの書き込み禁止、外部通信制限などが適用されていることが一般的です。本ガイドでは、一般ユーザー（非管理者）がこれらのポリシー制約を守りながら `pgextwin` を安全に利用する手順を説明します。

## 2. 非管理者環境に適した pgextwin の設計

- **管理者権限不要**: `pgextwin` はユーザー書き込み可能な `--output DIR` にのみファイルを出力し、Windows サービスの登録、レジストリ変更、`Program Files` への書き込みを行いません。
- **PostgreSQL への非侵襲性**: `pgextwin` はローカルの PostgreSQL 本体やデータベースを変更せず、一覧取得・ダウンロード・検証のみを実行します。
- **外部設定ファイル・独自環境変数不要**: ユーザープロファイル内の外部設定ファイルや独自の `PGEXTWIN_*` 環境変数を必要としないため、移動ユーザープロファイルや GPO の環境変数制限と競合しません。

## 3. ポリシーに準拠したパス選定

システムドライブへの書き込みや `%TEMP%`・`Downloads` 配下での実行が GPO で禁止されている場合は、情報システム部門（`{{INTERNAL_IT_CONTACT}}`）と確認のうえ、許可されたパスを利用します。

1. **CLI バイナリの配置先**: `pgextwin.exe` は IT 部門が実行を許可したフォルダ（例: `C:\Tools\pgextwin\` や許可リスト対象パス）へ配置します。
2. **ステージング親ディレクトリ**: 制限対象のシステム領域を避け、短く ASCII 文字のみで構成されたユーザー書き込み可能な親フォルダ（例: `C:\Users\<user>\pgextwin_stage\`）を使用します。
3. **出力フォルダ名の制約**: `--output DIR` には常に既存親フォルダ配下の新規フォルダ名を指定し、ASCII 英数字、ハイフン（`-`）、アンダースコア（`_`）のみを使用します。`CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9` などの Windows 予約デバイス名は使用できません。

## 4. PowerShell スクリプト実行不可環境での運用

GPO で PowerShell の実行ポリシーが `Restricted` に固定され `.ps1` スクリプトが実行できない場合でも、コマンドプロンプト（`cmd.exe`）から `pgextwin.exe` を直接呼び出して運用できます。

```cmd
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\Users\%USERNAME%\pgextwin_stage\pg17_x64_run01
pgextwin verify C:\Users\%USERNAME%\pgextwin_stage\pg17_x64_run01
```

PowerShell 補助スクリプトを使わずに機械可読なログを残したい場合は、`--json` を付与して標準出力を書き込み可能なフォルダへリダイレクトします。オフラインでオプションを確認したい場合は `pgextwin COMMAND --help` を利用します。

## 5. よくある GPO 制限への対処

- **ソフトウェア制限ポリシー / AppLocker / WDAC**: ポリシーにより `pgextwin.exe` の起動がブロックされる場合は、回避を試みず、承認済みホストで確認したバイナリハッシュとバージョン（`pgextwin --version`）を IT 部門の許可リスト申請手順へ提出してください。
- **リムーバブルメディア・共有フォルダ制限**: まず許可されたローカルのユーザーフォルダへステージングし、`pgextwin verify DIR --json` で検証を完了させたうえで、社内承認済みのファイル転送経路を通じて引き渡します。
- **企業プロキシ / TLS インスペクション**: GPO 配下のプロキシ設定や TLS 検査により通信が失敗する場合は、社内ルート証明書が Windows 証明書ストアに信頼登録されていることと、IT 指定のプロキシ設定を確認してください。

## 6. 引き渡し前の最終確認

ステージング済み拡張機能を DBA や配備パイプラインへ引き渡す前に、次を確認します。

1. `pgextwin verify DIR --json` が対象ステージングディレクトリ全体で成功すること（`verify` はアーキテクチャによる絞り込みを行いません）。
2. `DIR` 内に完了レシートおよび署名済み `pgextwin.catalog.feed/v1` 証跡が含まれていること。
3. 引き渡し完了までステージングディレクトリの内容を変更しないこと。
