# バージョン固定と再現可能なステージングガイド

最終更新日: {{LAST_UPDATED_DATE}}

再現性の高い運用には、どの拡張機能アーティファクトを取得したかを正確に記録し、後から同一バイト列であることを検証できる仕組みが必要です。本ガイドでは、`pgextwin` CLI 1.0 契約のもとで再現性を担保する方法を説明します。

## CLI 1.0 における選択指定の仕様

`pgextwin` CLI 1.0 では、個別パッケージの版数を指定するピン留めフラグではなく、以下の明示フィルタでカタログ対象を絞り込みます。

- `pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]`
- `pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]`
- `pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]`

`download` は署名付きカタログフィード（`pgextwin.catalog.feed/v1`）から対象を解決するため、別の日時に同じ `download` コマンドを再実行すると、カタログ更新に伴って異なるエントリが取得される可能性があります。

## 検証済みスナップショットによる再現性の担保

ビルドや本番展開で厳密に同一のバイナリ集合を固定したい場合は、展開時に `pgextwin download` を再実行するのではなく、**検証済みステージングディレクトリのスナップショット**を固定・保管します。

1. 使用した CLI バージョンを記録する。

```powershell
pgextwin --version
```

2. ダウンロード前にカタログ選択メタデータを JSON 形式で保存する。

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json > catalog-snapshot-pg17-x64.json
```

3. 一意な名前の新規 `--output DIR`（ASCII 英数字・`-`・`_` のみ、Windows 予約デバイス名不可）へステージングする。

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output .\pinned-pg17-x64-snapshot
```

4. 完了レシートおよび署名付きフィード証跡を含めたディレクトリ全体を検証し、バージョン管理されたアーティファクト保管庫へアーカイブする。

```powershell
pgextwin verify .\pinned-pg17-x64-snapshot --json
```

## 任意のホスト上でのスナップショット再検証

ビルドエージェント・検証用 VM・対象サーバーで固定スナップショットを展開したら、ネットワーク通信なしで `pgextwin verify DIR` を実行し、元の完了レシートおよび署名付きフィード証跡（`pgextwin.catalog.feed/v1`）と一致することを確認します。

```powershell
pgextwin verify .\pinned-pg17-x64-snapshot
```

## 意図しない構成ドリフトを防ぐポイント

- リリース記録には、`pgextwin` CLI 実行ファイルのバージョンとアーカイブ済みステージングディレクトリをセットで紐づけて管理してください。
- 既存の `--output DIR` を再利用・上書きせず、カタログ再取得のたびに新規ディレクトリを作成してください。
- `standalone` ツールは数値の `--pg MAJOR`（`15`〜`19`）を指定しない場合にのみ含まれるため、PostgreSQL メジャー別のスナップショットとは分けて保管してください。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- リリースノート: {{RELEASE_NOTES_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
