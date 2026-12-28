# (c) GitHub Discussion / README 告知用 最新事実反映改訂版（日本語＋英語）

- **用途**: GitHub Discussions 公開アナウンス、または README 告知セクションへの転記用（オーナー承認後に手動実施。実投稿未実施）
- **事実基準**: `pgextwin/catalog@main`（`fba249ce098895d0bbf1f55bd9103e9ebd9e0cfa`）・`pgextwin/build@main`（`93f49fe5102a19fe524049d520467feab73571eb`）・`pgextwin/scoop-pgextwin@main`（`61864a47812408a57f9ec0aea6b90032f4b851f8`）・Release `cli-v1.0.0`（`pgextwin.exe` `10,091,520 bytes`、SHA-256 `a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`）・`microsoft/winget-pkgs#519647`（open）・`dhamaniasad/awesome-postgres#741`（open）

---

## 日本語版（GitHub Discussion / README 告知）

### タイトル案

```text
pgextwin 公開のお知らせ: Windows x64 向け PostgreSQL 15–19 非公式拡張カタログ & CLI 1.0.0
```

### 本文

```markdown
Windows x64 環境で PostgreSQL 15–19 の拡張機能を安全に探索・取得・検証・導入するための非公式プロジェクト **pgextwin** を公開しました。

### 主な内容

- **対応範囲**: Windows x64 向け PostgreSQL `15` / `16` / `17` / `18` / `19` に対し、収録 **63 拡張・296 枠** を公開しています（各拡張は上流プロジェクトのライセンスおよび第三者通知を保持しています）。
- **日本語カタログサイト完備**: [日本語カタログサイト](https://pgextwin.github.io/catalog/ja/) では、掲載 **70/70 件**（収録 63 拡張＋外部・スタンドアロン 7 パッケージ）の説明文と、[非収録 29 件](https://pgextwin.github.io/catalog/ja/not-included.html) の理由・最終確認日・公式リンクをすべて日本語で閲覧できます。
- **利用者向け・開発者向けの二分構成 README**: `pgextwin/catalog` および `pgextwin/build` の両 README は、「PostgreSQL 利用者向け」と「拡張機能開発者・上流メンテナ向け」の 2 部構成で公開しています。
- **単体 CLI 1.0.0（`pgextwin.exe`）**: 署名付きカタログデータ（`pgextwin.catalog.feed/v1`）を参照し、`list`・`download`・`verify`・`install` を 1 つの Windows x64 実行ファイルで提供します。
- **検証と安全境界**:
  - `pgextwin list`・`download`・`verify` および既定の `install`（事前確認のみのドライラン）は非侵襲で、PostgreSQL 本体・Windows サービス・Windows レジストリ・`postgresql.conf`・独自の環境変数を変更しません。
  - 明示指定の `pgextwin install --apply` は、PostgreSQL 停止状態で署名済みの導入許可データおよび来歴証明を検証したうえで、NTFS ジャーナルと `.pgextwin-install\OWNERS.json` 所有台帳を用いてファイルを配置します。`CREATE EXTENSION` の実行は引き続き管理者による明示的な SQL 手順です。

### 導入方法

#### 1. Scoop（公開済みバケット）

```powershell
scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin
scoop install pgextwin/pgextwin
pgextwin --version
```

#### 2. GitHub Releases から直接ダウンロード

- リリースページ: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
- `pgextwin.exe`（`10,091,520 bytes`、SHA-256 `a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`）と `SHA256SUMS.txt` を確認のうえ `PATH` の通ったフォルダへ配置してください。

> **外部パッケージ・一覧への提出状況**: WinGet（[microsoft/winget-pkgs PR #519647](https://github.com/microsoft/winget-pkgs/pull/519647)）および awesome-postgres（[dhamaniasad/awesome-postgres PR #741](https://github.com/dhamaniasad/awesome-postgres/pull/741)）は**提出済み・マージ待ち**です（現時点では未マージのため、マージ完了後に別途ご案内します）。

### クイック例

```powershell
pgextwin list --origin central --pg 17 --arch x64
pgextwin download vector --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_run01
pgextwin verify C:\pgextwin-staging\pg17_x64_run01
```

`pgextwin install` の詳細な手順・前提条件は [インストールガイド](https://github.com/pgextwin/catalog/blob/main/site/ja/docs/install.md) を参照してください。

### リンク

- **カタログサイト（日本語）**: https://pgextwin.github.io/catalog/ja/
- **非収録項目一覧（日本語・29 件）**: https://pgextwin.github.io/catalog/ja/not-included.html
- **ドキュメントハブ**: https://github.com/pgextwin/catalog/blob/main/site/ja/docs/index.md
- **クイックスタート**: https://github.com/pgextwin/catalog/blob/main/site/ja/docs/quickstart.md
- **CLI 1.0 リファレンス**: https://github.com/pgextwin/catalog/blob/main/site/ja/docs/cli-reference.md
- **カタログ & CLI リポジトリ**: https://github.com/pgextwin/catalog
- **ビルドレシピ & バイナリリポジトリ**: https://github.com/pgextwin/build
- **Scoop バケット（公開済み）**: https://github.com/pgextwin/scoop-pgextwin

本プロジェクトは独立した非公式の Windows パッケージング・カタログ提供プロジェクトです。不具合報告やご要望は `pgextwin` 側のリポジトリへお寄せください。
```

---

## English Version (GitHub Discussion / README Announcement)

### Suggested Title

```text
Introducing pgextwin: Unofficial Windows x64 Catalog & CLI 1.0.0 for PostgreSQL 15–19 Extensions
```

### Body

```markdown
We are pleased to announce the public release of **pgextwin**, an independent, unofficial project providing Windows x64 PostgreSQL `15`–`19` extension builds, a signed catalog, and a standalone CLI (`pgextwin.exe`).

### Highlights

- **Coverage**: **63 included extensions (296 slots)** built and verified for Windows x64 across PostgreSQL `15`, `16`, `17`, `18`, and `19`, while preserving upstream licenses and third-party notices.
- **Full English & Japanese Catalog Site**: The [Japanese catalog site](https://pgextwin.github.io/catalog/ja/) now provides localized Japanese descriptions for all **70/70** listed packages (63 included extensions + 7 external/standalone packages) as well as all **29** non-included items, alongside the [English catalog site](https://pgextwin.github.io/catalog/en/).
- **Role-Split READMEs**: Both `pgextwin/catalog` and `pgextwin/build` READMEs are organized into two clear sections: **For PostgreSQL users** and **For extension developers and upstream maintainers**.
- **Standalone CLI 1.0.0 (`pgextwin.exe`)**: Reads the signed `pgextwin.catalog.feed/v1` catalog and supports `list`, `download`, `verify`, and `install` in a single Windows x64 executable.
- **Verification & Safety Boundaries**:
  - `pgextwin list`, `download`, `verify`, and default `install` (dry-run) are non-invasive and do not modify PostgreSQL installations, Windows services, the Windows Registry, `postgresql.conf`, or custom environment variables.
  - Opt-in `pgextwin install --apply` verifies the signed install grant and provenance proofs before placing files into the PostgreSQL prefix via an NTFS journal and `.pgextwin-install\OWNERS.json` ownership ledger while PostgreSQL is stopped. Running `CREATE EXTENSION` remains an explicit administrator SQL step.

### Getting Started

#### 1. Scoop (Public Bucket Published)

```powershell
scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin
scoop install pgextwin/pgextwin
pgextwin --version
```

#### 2. Direct Download from GitHub Releases

- Release page: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
- Verify `pgextwin.exe` (`10,091,520 bytes`, SHA-256 `a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`) against `SHA256SUMS.txt` and place it on your `PATH`.

> **External distribution status**: Pull requests to WinGet ([microsoft/winget-pkgs PR #519647](https://github.com/microsoft/winget-pkgs/pull/519647)) and awesome-postgres ([dhamaniasad/awesome-postgres PR #741](https://github.com/dhamaniasad/awesome-postgres/pull/741)) have been **submitted and are pending merge** (not yet merged).

### Quick Example

```powershell
pgextwin list --origin central --pg 17 --arch x64
pgextwin download vector --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_run01
pgextwin verify C:\pgextwin-staging\pg17_x64_run01
```

For full `pgextwin install` syntax and prerequisites, see the [Install Guide](https://github.com/pgextwin/catalog/blob/main/site/en/docs/install.md).

### Links

- **Catalog Website (English)**: https://pgextwin.github.io/catalog/en/
- **Catalog Website (Japanese)**: https://pgextwin.github.io/catalog/ja/
- **Documentation Hub**: https://github.com/pgextwin/catalog/blob/main/site/en/docs/index.md
- **Quickstart Guide**: https://github.com/pgextwin/catalog/blob/main/site/en/docs/quickstart.md
- **CLI 1.0 Reference**: https://github.com/pgextwin/catalog/blob/main/site/en/docs/cli-reference.md
- **Catalog & CLI Repository**: https://github.com/pgextwin/catalog
- **Build Recipes & Binaries Repository**: https://github.com/pgextwin/build
- **Scoop Bucket (Published)**: https://github.com/pgextwin/scoop-pgextwin

`pgextwin` is an independent, unofficial Windows packaging and catalog effort. Please report Windows build or CLI issues on the `pgextwin` repositories rather than upstream extension trackers.
```
