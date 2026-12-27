# Windows システム時刻・NTP ずれおよび TLS 検証ガイド

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}`

## 1. 目的と適用範囲

Windows ステージングホストの正確なシステム時刻は、HTTPS の TLS 証明書検証および監査可能な変更記録の双方に不可欠です。古いスナップショットから復元した VM、検証用端末、断続的に接続される踏み台サーバーでは時刻ずれが起きやすく、`pgextwin list` や `pgextwin download` の TLS 検証が失敗する原因になります。本ガイドでは、時刻ずれに起因する障害の確認と予防手順を説明します。

## 2. 時刻ずれが pgextwin に与える影響

- **HTTPS TLS 検証（`list` / `download`）**: Windows のシステム時刻がサーバー証明書の有効期間から外れていると、カタログやパッケージを受信する前に Windows の TLS 検証が接続を拒否します。
- **監査タイムスタンプの整合性**: ステージングハブと隔離先サーバーの時刻がずれていると、変更履歴や `pgextwin verify DIR --json` 記録の突合が困難になります。
- **隠れた時刻バイパスなし**: `pgextwin` は外部設定ファイルや独自の `PGEXTWIN_*` 環境変数を参照せず、OS の TLS 証明書有効期限チェックを迂回することもありません。

## 3. ステージング前の Windows 時刻同期確認

ステージングバッチを実行する前—特に一時停止した VM やスナップショットを復元した直後—に、Windows Time（`w32tm`）の状態と UTC 時刻を確認します。

```powershell
w32tm /query /status
(Get-Date).ToUniversalTime().ToString("o")
```

時刻がずれている場合は、Windows ドメインコントローラーまたは承認済み NTP ソース（`{{INTERNAL_NTP_POLICY}}`）と再同期してから `pgextwin` を実行してください。

## 4. 時刻同期後のステージングと検証

システム時刻が正しいことを確認したら、既存親ディレクトリ配下の新規 `--output DIR`（ASCII 英数字、`-`、`_` のみ。`CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9` の予約デバイス名は不可）へ標準手順を実行します。

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\stage\pg17_x64_20261227 --json
pgextwin verify C:\stage\pg17_x64_20261227 --json
```

選択対象すべてが成功した場合にのみ、完了レシートと署名済み `pgextwin.catalog.feed/v1` 証跡が `DIR` に書き出されます。一括取得（`pgextwin download --all`）では常に `--origin` と `--arch` を明示してください（`standalone` ツールは数値の `--pg MAJOR` `15`–`19` を指定しない場合にのみ含まれます）。

## 5. 隔離ホストでのオフライン検証

エアギャップ環境や隔離された Windows サーバーでも、`pgextwin verify DIR --json` を実行して監査ログを残す前に社内時刻ソースとの整合性を確認します。`pgextwin verify DIR` はアーキテクチャフィルタなしでディレクトリ全体を検証し、外部通信は一切不要です。

## 6. 運用チェックリスト

- VM スナップショット復元直後は `pgextwin list` / `download` の前に `w32tm /query /status` を確認する。
- 時刻ずれの回避策として TLS 検証を無効化せず、システム時刻そのものを修正する。
- `pgextwin --version` および `pgextwin verify DIR --json` の出力とあわせて UTC 時刻を記録する。
- オフライン環境でオプションを確認する場合は `pgextwin COMMAND --help` を使用する。
