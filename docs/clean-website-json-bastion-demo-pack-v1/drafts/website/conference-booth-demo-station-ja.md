# カンファレンス展示ブース・デモ端末運用ガイド

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}`

## 1. 目的とイベント準備

技術カンファレンス、PostgreSQL コミュニティイベント、展示ブースでは、会場 Wi-Fi の混雑や共有デモ端末の制約が頻繁に発生します。本ガイドでは、登壇者やブース担当者がオンライン・オフライン双方で安定して `pgextwin` を実演できる Windows デモ端末の運用手順を説明します。

## 2. オフライン用フォールバックバンドルの事前ステージング

ライブデモを会場ネットワークのみに依存させないでください。イベント出発前に、デモ端末へ検証済みの参照ディレクトリを事前作成しておきます。

```powershell
pgextwin --version
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\demo_stage\pre_staged_pg17_x64 --json
pgextwin verify C:\demo_stage\pre_staged_pg17_x64 --json
```

`C:\demo_stage\pre_staged_pg17_x64` を読み取り専用で保持しておけば、会場 Wi-Fi が完全に途絶しても `pgextwin verify C:\demo_stage\pre_staged_pg17_x64` のオフライン検証デモをいつでも実行できます。このディレクトリには取得済みファイル、完了レシート、署名済み `pgextwin.catalog.feed/v1` 証跡が含まれます。

## 3. 来場者向けライブデモの進行

会場ネットワークが安定している場合は、来場者セッションごとに新規 `--output DIR` を指定して非侵襲の 3 ステップ（`list` → `download` → `verify`）を実演します。

```powershell
pgextwin list --origin central --pg 17 --arch x64
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\demo_stage\live_demo_01
pgextwin verify C:\demo_stage\live_demo_01
```

- **実行ごとの一意なフォルダ名**: `--output DIR` は既存親ディレクトリ配下の新規フォルダ名（ASCII 英数字、`-`、`_` のみ。`CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9` の予約デバイス名は不可）である必要があるため、連番（`live_demo_01`、`live_demo_02`...）を増やすか、合間に一時デモフォルダを削除します。
- **共有画面での安全性**: `pgextwin` は外部設定ファイルや独自の `PGEXTWIN_*` 環境変数を使用しないため、ブースモニター上に意図せず機密設定が映り込むリスクを抑えられます。
- **オプション一覧の提示**: 画面上で `pgextwin COMMAND --help` を実行し、`--origin`（`central` / `external` / `standalone` / `all`）、`--category`（`extensions` / `spatial` / `tools` / `drivers`）、`--pg`（`15`–`19` または `all`）、`--arch`（`x64` / `x86` / `all`）をその場で案内できます。

## 4. 改ざん検知デモの安全な実演手順

来場者からオフライン整合性検証の仕組みを質問された場合は、読み取り専用の原本フォルダを汚さずに次を手順化します。

1. `C:\demo_stage\pre_staged_pg17_x64` を使い捨てフォルダ（例: `C:\demo_stage\tamper_test_01`）へコピーする。
2. まず `pgextwin verify C:\demo_stage\tamper_test_01` を実行し、正常通過することを示す。
3. `tamper_test_01` 内のファイルを 1 件編集または削除し、再度 `pgextwin verify C:\demo_stage\tamper_test_01` を実行してディレクトリ全体検証による異常検知を示す。
4. 実演後ただちに `C:\demo_stage\tamper_test_01` を削除する。

## 5. ブースモニター向け表示・視認性の工夫

- 2 メートル離れた位置からでもコマンドと `--json` 出力が読めるよう、端末のフォントサイズを大きめに設定する。
- プロジェクターやモニター上でコマンドが折り返しすぎないよう、短いパス（`C:\demo_stage\...`）を採用する。
- 詳細資料への導線として、公式公開ドキュメント URL（`{{SITE_BASE_URL}}`）や配布資料（`{{BOOTH_HANDOUT_REF}}`）を案内する。

## 6. イベント終了後の撤収

`pgextwin` は PostgreSQL 本体、Windows サービス、Windows レジストリを変更しないため、レンタル端末や共有デモ端末の後片付けは `C:\demo_stage\` フォルダと `pgextwin.exe` の削除のみで完了します。
