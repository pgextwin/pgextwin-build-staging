# Windows Sandbox・クリーンルーム VM 検証ガイド

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}`

## 1. 目的とユースケース

セキュリティ担当者やデータベース管理者は、ステージング済みの PostgreSQL 拡張機能ディレクトリを社内サーバーへ展開する前に、使い捨てかつネットワーク隔離された環境で事前検証したい場合があります。Windows Sandbox や Hyper-V のクリーンルーム VM スナップショットは、毎回初期状態から起動できるため `pgextwin` の検証と高い親和性を持ちます。

## 2. オフラインでクリーンルーム検証できる理由

完了した `pgextwin download` は、取得したバイナリ・完了レシート・署名済み `pgextwin.catalog.feed/v1` 証跡を単一の新規 `--output DIR` にまとめて書き出します。`pgextwin` はインストール作業、Windows レジストリ登録、外部設定ファイル、独自の `PGEXTWIN_*` 環境変数を一切必要としないため、ネットワークを遮断した使い捨て VM へ `pgextwin.exe` とステージングディレクトリを持ち込むだけで即座にオフライン検証を実行できます。

## 3. Windows Sandbox への読み取り専用マウント

ホスト側のステージングディレクトリを変更させずに Windows Sandbox 内で検証するには、`.wsb` 設定ファイルでネットワークを無効化し、CLI フォルダとステージングフォルダを `ReadOnly` でマッピングします。

```xml
<Configuration>
  <Networking>Disable</Networking>
  <MappedFolders>
    <MappedFolder>
      <HostFolder>C:\Tools\pgextwin</HostFolder>
      <SandboxFolder>C:\Users\WDAGUtilityAccount\Desktop\cli</SandboxFolder>
      <ReadOnly>true</ReadOnly>
    </MappedFolder>
    <MappedFolder>
      <HostFolder>C:\pgextwin-staging\pg17_x64_batch01</HostFolder>
      <SandboxFolder>C:\Users\WDAGUtilityAccount\Desktop\stage_ro</SandboxFolder>
      <ReadOnly>true</ReadOnly>
    </MappedFolder>
  </MappedFolders>
</Configuration>
```

オフラインの Sandbox セッション内で次を実行します。

```powershell
C:\Users\WDAGUtilityAccount\Desktop\cli\pgextwin.exe --version
C:\Users\WDAGUtilityAccount\Desktop\cli\pgextwin.exe verify C:\Users\WDAGUtilityAccount\Desktop\stage_ro --json
```

`pgextwin verify DIR` はアーキテクチャフィルタなしでディレクトリ全体を検証し、外部通信を一切行いません。

## 4. 使い捨て VM でのダウンロード事前試験

制御された外部通信のみ許可したクリーンルーム VM 上で `pgextwin list` および `pgextwin download` を試験し、その後スナップショットへ巻き戻す手順は次のとおりです。

1. 素の Windows イメージと承認済み `pgextwin.exe` のみを含む既知のチェックポイントから VM を起動する。
2. 既存親ディレクトリ配下の新規 `--output DIR`（ASCII 英数字、`-`、`_` のみ。`CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9` の予約デバイス名は不可）へステージングする。

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\clean_stage\pg17_x64_test01 --json
pgextwin verify C:\clean_stage\pg17_x64_test01 --json
```

3. 検証済みディレクトリと `--json` 検証ログを社内のレビュー保管先（`{{CLEANROOM_EVIDENCE_STORE}}`）へ退避したうえで、VM スナップショットを破棄または復元する。

## 5. standalone ツールと一括取得の注意点

クリーンルーム VM 内で `pgextwin download --all` を試験する場合は、必ず `--origin`（`central` / `external` / `standalone` / `all`）と `--arch`（`x64` / `x86` / `all`）を明示してください。`standalone` ツールは数値の `--pg MAJOR`（`15`–`19`）を指定しない場合にのみ含まれます。

## 6. クリーンルーム検証チェックリスト

- オフラインの `pgextwin verify DIR --json` 実行時はネットワークが無効化されていることを確認する。
- Windows Sandbox へホストのステージングディレクトリを接続する際は必ず `ReadOnly` を指定する。
- 使い捨てセッションを閉じる前に `pgextwin --version` と検証 JSON を保管する。
- クリーンルーム内でオプション仕様を確認したい場合は、オフラインで `pgextwin COMMAND --help` を参照する。
