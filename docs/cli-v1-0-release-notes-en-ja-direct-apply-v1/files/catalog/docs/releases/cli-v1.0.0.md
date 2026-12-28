# pgextwin CLI `cli-v1.0.0` (Windows x64)

## English

`pgextwin` CLI `1.0.0` (`cli-v1.0.0`) is a standalone, non-invasive Windows x64 command-line tool (`pgextwin.exe`) for discovering, downloading, and offline-verifying PostgreSQL extension archives and tools published through the signed `pgextwin.catalog.feed/v1` catalog.

### Release Highlights & Coverage

- **Published Catalog Coverage**: Supports the published central Windows x64 release covering **63 extensions across 296 slots** for **PostgreSQL 15–19** (`pgextwin/build`), alongside external and standalone catalog entries.
- **Fixed Signed Catalog Feed**: Reads the published `pgextwin.catalog.feed/v1` feed directly at `https://pgextwin.github.io/catalog/feed/v1/current.json` without querying GitHub latest releases, external configuration files, or custom `PGEXTWIN_*` environment variables.
- **Verification Metadata** (Release Date: `{{RELEASE_DATE}}`):
  - **CLI Binary URL**: `https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin.exe`
  - **CLI Binary SHA-256**: `{{CLI_SHA256}}`
  - **Signed Catalog Feed (`pgextwin.catalog.feed/v1`) SHA-256**: `{{SIGNED_CATALOG_SHA256}}`

### Commands (CLI 1.0 Contract)

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]
pgextwin verify DIR [--json]
pgextwin COMMAND --help
pgextwin --version
```

- **Catalog filtering**: Filter by `--origin` (`central`, `external`, `standalone`, `all`), `--category` (`extensions`, `spatial`, `tools`, `drivers`), `--pg` (`15`, `16`, `17`, `18`, `19`, `all`), `--arch` (`x64`, `x86`, `all`), and `--query`. Single PostgreSQL-bound packages require a numeric `--pg MAJOR`; `standalone` tools are included only when no numeric major is selected.
- **Machine-readable output**: Pass `--json` for single-object UTF-8 JSON output on stdout (errors are emitted as a single JSON object on stderr).

### Non-Invasive Scope (`install` Deferred to CLI 1.1)

`pgextwin` CLI `1.0.0` intentionally provides **`list`, `download`, and `verify` only**; automated `install` workflows are separated into the **CLI 1.1** roadmap. No CLI `1.0.0` command installs, upgrades, or uninstalls software, or modifies PostgreSQL installations, `postgresql.conf`, Windows services, the Windows Registry, or databases.

- **Atomic staging**: `pgextwin download` writes and rechecks original bytes into a brand-new `--output DIR` (ASCII letters, digits, `-`, `_` only; no Windows reserved device names) inside an existing parent directory, emitting a completion receipt and signed feed proof only when the full selection succeeds.
- **Offline verification**: `pgextwin verify DIR [--json]` validates the entire directory offline against the saved feed proof, build-embedded trusted root, completion receipt, and original file SHA-256 bytes. Manual placement and SQL activation (`CREATE EXTENSION`) remain under administrator control.

### Getting Started

Download `pgextwin.exe`, verify `Get-FileHash .\pgextwin.exe -Algorithm SHA256` against `{{CLI_SHA256}}`, and confirm the binary responds:

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64
pgextwin download vector --origin central --pg 17 --arch x64 --output .\pgextwin_pg17
pgextwin verify .\pgextwin_pg17 --json
```

### Documentation, Support & Licensing

- **Catalog Website & Docs Hub**: <https://pgextwin.github.io/catalog>
- **CLI Reference**: [CLI 1.0 Full Reference](https://github.com/pgextwin/catalog/blob/main/site/en/docs/cli-reference.md) | [Verify Guide](https://github.com/pgextwin/catalog/blob/main/site/en/docs/verify.md) | [Install Guide (Manual Deployment)](https://github.com/pgextwin/catalog/blob/main/site/en/docs/install.md)
- **Policies**: [Versioning](https://github.com/pgextwin/catalog/blob/main/docs/VERSIONING.md) | [Deprecation](https://github.com/pgextwin/catalog/blob/main/docs/DEPRECATION.md) | [Security Policy](https://github.com/pgextwin/build/blob/main/SECURITY.md)
- **Central Extension Builds**: [`pgextwin/build`](https://github.com/pgextwin/build)
- **Support**: Use GitHub Discussions for general questions and GitHub Private Vulnerability Reporting for security issues (no personal email address is published).
- **License**: Original `pgextwin` CLI software and documentation are licensed under the [PostgreSQL License](https://github.com/pgextwin/catalog/blob/main/LICENSE). See [THIRD-PARTY-NOTICES.md](https://github.com/pgextwin/catalog/blob/main/THIRD-PARTY-NOTICES.md) for bundled dependency notices. Each distributed extension retains its own upstream license and notices.

---

## 日本語

`pgextwin` CLI `1.0.0`（`cli-v1.0.0`）は、署名済みカタログ（`pgextwin.catalog.feed/v1`）を通じて公開される Windows 向け PostgreSQL 拡張機能アーカイブおよびツールの一覧取得・ダウンロード・オフライン検証を行う、自己完結型の非侵襲 Windows x64 単体 CLI（`pgextwin.exe`）です。

### リリース概要・対象範囲

- **公開カタログ収録範囲**: **PostgreSQL 15〜19** 向けの Windows x64 中央ビルド（**63 拡張・296 枠**、`pgextwin/build`）および外部・スタンドアロン項目に対応しています。
- **固定署名付きフィード**: 公開済みの署名カタログフィード `pgextwin.catalog.feed/v1`（`https://pgextwin.github.io/catalog/feed/v1/current.json`）を固定参照します。GitHub の最新リリース検索・外部設定ファイル・独自の `PGEXTWIN_*` 環境変数には依存しません。
- **検証用メタデータ**（リリース日: `{{RELEASE_DATE}}`）:
  - **CLI バイナリ URL**: `https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin.exe`
  - **CLI バイナリ SHA-256**: `{{CLI_SHA256}}`
  - **署名カタログフィード（`pgextwin.catalog.feed/v1`）SHA-256**: `{{SIGNED_CATALOG_SHA256}}`

### 提供コマンド（CLI 1.0 契約）

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]
pgextwin verify DIR [--json]
pgextwin COMMAND --help
pgextwin --version
```

- **カタログ絞り込み**: `--origin`（`central` / `external` / `standalone` / `all`）、`--category`（`extensions` / `spatial` / `tools` / `drivers`）、`--pg`（`15` / `16` / `17` / `18` / `19` / `all`）、`--arch`（`x64` / `x86` / `all`）、`--query` で絞り込めます。PostgreSQL に紐づく単体パッケージの取得には数値の `--pg MAJOR` 指定が必要で、`standalone` ツールは数値メジャー未指定時のみ対象になります。
- **JSON 出力**: `--json` を指定すると、標準出力に単一の UTF-8 JSON オブジェクトを出力します（エラー時は標準エラー出力に単一の JSON オブジェクトを出力します）。

### 非侵襲の責務範囲（`install` コマンドは CLI 1.1 へ分離）

`pgextwin` CLI `1.0.0` が提供するのは **`list`・`download`・`verify` のみ** であり、`install` 機能は **CLI 1.1** へ分離する方針としています。CLI `1.0.0` のいずれのコマンドも、インストール・アップグレード・アンインストールを行わず、PostgreSQL 本体、`postgresql.conf`、Windows サービス、Windows レジストリ、データベースを変更しません。

- **安全なステージング出力**: `pgextwin download` は取得した元ファイルのバイト列を再検証し、既存の親ディレクトリ配下に作成した新規の `--output DIR`（ASCII 英数字・`-`・`_` のみ。Windows 予約デバイス名不可）へ保存します。完了レシートおよび署名付き `pgextwin.catalog.feed/v1` 証明は、指定した全対象の取得が成功した場合のみ書き出されます。
- **オフライン検証**: `pgextwin verify DIR [--json]` はネットワーク接続なしで、保存済みフィード証明・ビルド組込の信頼ルート・完了レシート・元ファイルの SHA-256 バイト列をフォルダ全体に対して検証します。PostgreSQL への手動配置および SQL による有効化（`CREATE EXTENSION`）は管理者が明示的に実施します。

### 使い始め方

`pgextwin.exe` を取得し、`Get-FileHash .\pgextwin.exe -Algorithm SHA256` が `{{CLI_SHA256}}` と一致することを確認したうえで動作を確かめます。

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64
pgextwin download vector --origin central --pg 17 --arch x64 --output .\pgextwin_pg17
pgextwin verify .\pgextwin_pg17 --json
```

### ドキュメント・サポート・ライセンス

- **カタログ Web サイト・ドキュメントハブ**: <https://pgextwin.github.io/catalog>
- **CLI リファレンス**: [CLI 1.0 完全リファレンス](https://github.com/pgextwin/catalog/blob/main/site/ja/docs/cli-reference.md) | [検証（Verify）ガイド](https://github.com/pgextwin/catalog/blob/main/site/ja/docs/verify.md) | [インストールガイド（手動配置）](https://github.com/pgextwin/catalog/blob/main/site/ja/docs/install.md)
- **運用方針**: [バージョニング方針](https://github.com/pgextwin/catalog/blob/main/docs/VERSIONING_ja.md) | [非推奨化方針](https://github.com/pgextwin/catalog/blob/main/docs/DEPRECATION_ja.md) | [セキュリティポリシー](https://github.com/pgextwin/build/blob/main/SECURITY_ja.md)
- **中央ビルド配布リポジトリ**: [`pgextwin/build`](https://github.com/pgextwin/build)
- **サポート**: 一般的なご質問は GitHub Discussions、セキュリティ脆弱性の報告は GitHub Private Vulnerability Reporting をご利用ください（個人メールアドレス非公開）。
- **ライセンス**: `pgextwin` 独自の CLI および文書には [PostgreSQL License](https://github.com/pgextwin/catalog/blob/main/LICENSE) を適用します。同梱依存物の通知は [THIRD-PARTY-NOTICES.md](https://github.com/pgextwin/catalog/blob/main/THIRD-PARTY-NOTICES.md) を参照してください。配布される各拡張機能にはそれぞれの上流ライセンスと通知が適用されます。
