# 導入ガイド — pgextwin（Windows x64）

[English](install-en.md)

> Phase B 公開切替向け下書き（`{{SITE}}ja/install/`）。`tools/registry-v1/README.md`（`74edabec2c13`）の CLI 1.0 契約に基づいています。

## 前提条件

- **OS**: Windows x64
- **PostgreSQL**: Windows x64 版 PostgreSQL 15 / 16 / 17 / 18 / 19 のいずれか
- **CLI**: `{{CLI_EXE_URL}}` から取得し、SHA-256（`{{CLI_SHA256}}`）を検証した `pgextwin.exe`（`{{CLI_VERSION}}`）

## 手順 1: 対応パッケージを検索する

ご利用の PostgreSQL メジャーバージョン（例: PostgreSQL 17）向けの拡張機能を一覧表示します：

```powershell
pgextwin list --pg 17 --arch x64
```

`--query TEXT`、`--origin central|external|standalone|all`、`--category extensions|spatial|tools|drivers` で絞り込め、`--json` で機械可読な JSON 出力も可能です。

## 手順 2: 検証済みアーカイブを取得する

既存の親ディレクトリ配下に**新しいフォルダ名**を指定して取得します（ASCII英数字・ハイフン・アンダースコアのみ、Windows予約デバイス名不可）：

```powershell
pgextwin download <extension_name> --pg 17 --arch x64 --output .\pgextwin-pg17
```

一括取得する場合は `--origin` と `--arch x64|x86|all` を明示します：

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output .\pgextwin-central-pg17
```

> **注意**: CLI 1.0 契約上、`pgextwin` はソフトウェアの自動インストールやデータベース変更を行いません。すべての取得は原本バイトを再検証し、全件成功時のみレシートと署名付きフィード証明を出力フォルダへ保存します。

## 手順 3: 取得ディレクトリを検証する

PostgreSQL へ配置する前に、ディレクトリ全体の整合性と署名証明を検証します：

```powershell
pgextwin verify .\pgextwin-pg17
```

## 手順 4: PostgreSQL への配置と有効化

1. 検証済みアーカイブ内の README、ライセンスファイル、第三者通知を確認します。
2. 拡張ファイル群（`lib\`、`share\extension\` 等）を対応する PostgreSQL インストール先へ配置します（`shared_preload_libraries` が必要な拡張では PostgreSQL サービスを再起動してください）。
3. `psql` で接続し、`CREATE EXTENSION <extension_name>;` を実行します。
