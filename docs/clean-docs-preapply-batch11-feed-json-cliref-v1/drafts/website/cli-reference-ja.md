# CLI 1.0 完全リファレンス — pgextwin

- 言語: [English](cli-reference-en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。CLI リリース版・最終公開 URL/スラッグは未確定、仮表記 `{{SITE_BASE_URL}}`）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1331`（`docs/clean-website-reference-api-cli-pack-v1/drafts/website/cli-reference-ja.md`）

`pgextwin` CLI 1.0（`pgextwin.catalog.feed/v1`、`{{CLI_RELEASE_VERSION}}`）のコマンドライン完全仕様です。初回利用者向けの簡易チェックリストは `getting-started-ja.md` および `cli-quick-reference-ja.md` を参照してください。

> **非侵襲保証:** いずれの `pgextwin` コマンドもインストール・アップグレード・アンインストールを行わず、PostgreSQL サーバー・Windows レジストリ・データベースを変更せず、外部設定ファイルや独自の `PGEXTWIN_*` 環境変数も読み込みません。

## 1. `pgextwin list`

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
```

- 指定条件に一致するパッケージを `pgextwin.catalog.feed/v1` から一覧表示します。
- `ORIGIN`: `central` / `external` / `standalone` / `all`
- `CATEGORY`: `extensions` / `spatial` / `tools` / `drivers`
- `--pg MAJOR|all`: 数値のメジャーバージョン（`15`〜`19`）または `all`。`standalone` ツールは数値メジャーを指定しない場合のみ対象に含まれます。

## 2. `pgextwin download`（単体取得）

```powershell
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]
```

- 指定した単体パッケージを取得し、元バイト列を再検証します。
- 単体の PostgreSQL 紐づきパッケージでは数値の `--pg MAJOR`（`15`〜`19`）指定が必須です。
- `--output DIR` は既存の親ディレクトリ配下に作成する新規 ASCII フォルダ名（英数字・`-`・`_`、Windows 予約デバイス名 `CON`/`PRN`/`AUX`/`NUL`/`COM1`〜`COM9`/`LPT1`〜`LPT9` 不可）である必要があります。
- 受領記録（receipt）および署名付き `pgextwin.catalog.feed/v1` 証明は、全対象の取得が成功した場合にのみ `DIR` 内へ保存されます。

## 3. `pgextwin download --all`（一括取得）

```powershell
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]
```

- 条件に一致する全パッケージを一括取得します。
- `--origin` および `--arch`（`x64` / `x86` / `all`）の明示指定が必須です。

## 4. `pgextwin verify`

```powershell
pgextwin verify DIR [--json]
```

- **アーキテクチャフィルタなし** で出力フォルダ `DIR` 全体を、保存済み受領記録・署名付き `pgextwin.catalog.feed/v1` 証明・元ファイルバイト列に対して検証します。

## 5. ヘルプ・バージョン確認

```powershell
pgextwin COMMAND --help
pgextwin --version
```

## 6. 関連文書

- 対訳: [CLI 1.0 Full Reference (EN)](cli-reference-en.md)
- 関連リファレンス: [リファレンス: カタログ・署名付きフィード](reference-catalog-feed-ja.md) | [API リファレンス: JSON 出力・自動化連携](api-json-automation-ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `getting-started-ja.md` | `cli-quick-reference-ja.md` | `download-ja.md` | `verify-ja.md` | `VERSIONING_ja.md`
