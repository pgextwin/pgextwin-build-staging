# アーキテクチャ選択（`x64` / `x86`）と `standalone` ツールガイド

最終更新日: {{LAST_UPDATED_DATE}}

本ガイドでは、`pgextwin` における Windows アーキテクチャ（`x64`・`x86`）の選び方と、PostgreSQL メジャーバージョンに紐づかない `standalone` ツールの挙動を解説します。

## 対応するアーキテクチャ指定フラグ

`pgextwin` では `--arch` フラグで対象アーキテクチャを指定します。

- `pgextwin list` は `--arch x64|x86|all` を受け付けます。
- `pgextwin download NAME` は `--arch x64|x86` を受け付けます。
- `pgextwin download --all` では、`--origin` とあわせて `--arch x64|x86|all` の明示指定が必須です。

`--arch` は必ず対象 Windows 環境で稼働する PostgreSQL サーバー本体のビット数と一致させてください。ダウンロード自体は成功しても、`x64` 版 PostgreSQL に `x86` 版バイナリを読み込む（または逆の組み合わせ）と実行時に失敗します。

## ダウンロード前に対応アーキテクチャを確認する

署名付きカタログフィード（`pgextwin.catalog.feed/v1`）に収録されている対応アーキテクチャは、事前に `pgextwin list` で確認できます。

```powershell
pgextwin list --query postgis --pg 17 --arch x64
pgextwin list --query postgis --pg 17 --arch all --json
```

`--json` を併用すると、各エントリの正確なアーキテクチャおよびオリジン情報を機械可読な形で確認してから `pgextwin download` を実行できます。

## `standalone` ツールと `--pg` 指定の関係

カタログエントリは `central`・`external`・`standalone` のいずれかのオリジンに属します（横断検索時は `all`）。数値の PostgreSQL メジャーバージョン（`15`〜`19`）に紐づく拡張機能と異なり、`standalone` ツールは特定のメジャーバージョンに固定されません。

- **単体ダウンロード（`pgextwin download NAME`）**: PostgreSQL 依存パッケージでは数値の `--pg MAJOR`（`15`〜`19`）指定が必須です。
- **`standalone` の収録ルール**: `standalone` ツールは、数値の `--pg MAJOR` が選択されていない場合にのみ対象に含まれます。`--pg 17` のように数値メジャーを指定した場合、`standalone` エントリはその検索や一括取得から除外されます。

`standalone` ツールを一覧表示・取得する場合は、数値の `--pg` を指定せず `--origin standalone` を指定してください。

```powershell
pgextwin list --origin standalone --arch x64
pgextwin download --all --origin standalone --pg all --arch x64 --output .\stage-standalone-x64
```

## `x64`・`x86`・`standalone` のステージングフォルダ分離

`--output DIR` には既存親ディレクトリ内の新規フォルダ名（ASCII 英数字・`-`・`_` のみ、Windows 予約デバイス名不可）を指定する必要があるため、アーキテクチャや `standalone` ごとにフォルダを分離して管理することを推奨します。

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output .\stage-pg17-x64
pgextwin download --all --origin standalone --pg all --arch x64 --output .\stage-standalone-x64
```

## 検証（`verify`）時のアーキテクチャ扱い

`pgextwin verify DIR` は、アーキテクチャによるフィルタを行わず、指定ディレクトリ全体を完了レシートおよび署名付きフィード証跡と照合して検証します。

```powershell
pgextwin verify .\stage-pg17-x64
pgextwin verify .\stage-standalone-x64 --json
```

`pgextwin` はソフトウェアのインストール・アップグレード・アンインストールや PostgreSQL 側の設定変更を行いません。`pgextwin verify` の合格後、各ホストのビット数に一致するフォルダを展開する運用は利用側の配布手順で管理してください。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
