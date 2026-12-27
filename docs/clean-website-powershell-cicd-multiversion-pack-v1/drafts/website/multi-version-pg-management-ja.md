# Windows での複数 PostgreSQL バージョン管理ガイド（Multi-Version PostgreSQL Management on Windows）

このガイドでは、Windows 環境で複数の PostgreSQL メジャーバージョン（`15`〜`19`）、アーキテクチャ（`x64` / `x86`）、およびスタンドアロンツールを併用する際に、ステージングディレクトリ・CLI クエリ・検証ゲートを混同せず管理する方法を説明します。

## メジャーバージョン・アーキテクチャごとの厳密な分離

PostgreSQL 拡張バイナリは特定の PostgreSQL メジャーバージョンおよび CPU アーキテクチャ向けにビルドされており、別のメジャーバージョンへ流用することはできません。

- **ステージングフォルダを必ず分ける**: 既存の親ディレクトリ配下に、メジャーバージョンとアーキテクチャを明示した別々の新規フォルダ名（例: `.\pg16_x64_20261227`、`.\pg17_x64_20261227`）を作成します。
- **単一拡張取得での `--pg MAJOR` 明示**: 単一の PostgreSQL 向け拡張を取得する `pgextwin download NAME` では数値の `--pg MAJOR`（`15`〜`19`）指定が必須です。
- **一括取得での `--origin`・`--arch` 明示**: `pgextwin download --all` では、`--origin`（`central`、`external`、`standalone`、`all`）および `--arch`（`x64`、`x86`、`all`）の明示指定が必須です。

## スタンドアロンツールと PostgreSQL 向け拡張の分離

CLI 1.0 契約では、`standalone` ツールは数値の PostgreSQL メジャーバージョンを指定しない場合に**のみ**含まれます。スタンドアロンツールはメジャーバージョン固有の拡張バンドルと混ぜず、専用のステージングディレクトリで管理してください。

```powershell
pgextwin list --origin standalone --arch x64 --json
pgextwin download --all --origin standalone --pg all --arch x64 --output .\standalone_x64_stage --json
pgextwin verify .\standalone_x64_stage --json
```

## 並行アップグレード向けステージング手順

PostgreSQL のメジャーアップグレード（例: PostgreSQL `16` から `17` への移行）を並行準備する場合は、次の手順で進めます。

1. `pgextwin list --pg 17 --arch x64 --json` を実行し、必要な拡張が移行先メジャーバージョンで提供されているか事前照合します。
2. メンテナンスウィンドウ前に、移行先メジャー向けバンドルを別ディレクトリへ取得・検証します（`pgextwin verify .\pg17_x64_upgrade --json`）。
3. 現行の PostgreSQL `16` 用ステージングアーカイブは、移行後の PostgreSQL 疎通確認が完了するまで改変せず保持します。

## 関連ガイド

- メンテナンスウィンドウ計画: `{{MAINTENANCE_GUIDE_URL}}`
- PowerShell・シェル自動化パターン: `{{POWERSHELL_SHELL_GUIDE_URL}}`
- 既知の制限とプラットフォーム制約: `{{KNOWN_LIMITATIONS_GUIDE_URL}}`
- 設定方針と選択ルール: `{{CONFIGURATION_GUIDE_URL}}`
