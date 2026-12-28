# (c) GitHub Discussion / README 告知用 最終稿（日本語＋英語）

- **用途**: GitHub Discussions 公開アナウンス、または README 告知セクションへの転記用（実投稿はオーナー承認後に手動実施）
- **事実基準**: `pgextwin/build@main`（`f0a72d3e`）・`pgextwin/catalog@main`（`b7a10cb3`）・`pgextwin/scoop-pgextwin@main`（`61864a47`）・ライブ署名済みフィード `pgextwin.catalog.feed/v1`（中央ビルド 63 拡張・296 枠・PostgreSQL 15–19）・Release `cli-v1.0.0`（`10,091,520 bytes`、SHA-256 `a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`）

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

- **対応範囲**: Windows x64 向け PostgreSQL `15` / `16` / `17` / `18` / `19` に対し、中央ビルド **63 拡張・296 枠** を公開しています（各拡張は上流プロジェクトのライセンスおよび第三者通知を保持しています）。
- **単体 CLI 1.0.0（`pgextwin.exe`）**: 署名済みカタログフィード（`pgextwin.catalog.feed/v1`）を参照し、`list`・`download`・`verify`・`install` を 1 つの Windows x64 実行ファイルで提供します。
- **検証と安全境界**:
  - `pgextwin list`・`download`・`verify` および既定の `install`（ドライラン）は非侵襲で、PostgreSQL 本体・Windows サービス・Windows レジストリ・`postgresql.conf`・独自の環境変数を変更しません。
  - 明示指定の `pgextwin install --apply` は、PostgreSQL 停止状態で署名付きインストールグラントおよび来歴証跡を検証したうえで、NTFS ジャーナルと `.pgextwin-install\OWNERS.json` 所有台帳を用いてファイルを配置します。`CREATE EXTENSION` の実行は引き続き管理者による明示的な SQL 手順です。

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

> **外部パッケージ・一覧への提出状況**: `microsoft/winget-pkgs`（WinGet）および `awesome-postgres` への PR は提出済みですが、現在はレビュー・マージ待ちです（マージ完了後に別途ご案内します）。

### クイック例

```powershell
pgextwin list --origin central --pg 17 --arch x64
pgextwin download vector --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_run01
pgextwin verify C:\pgextwin-staging\pg17_x64_run01
```

`pgextwin install` の詳細な手順・前提条件は [インストールガイド](https://github.com/pgextwin/catalog/blob/main/site/ja/docs/install.md) を参照してください。

### リンク

- **カタログサイト（日本語）**: https://pgextwin.github.io/catalog/ja/
- **ドキュメントハブ**: https://github.com/pgextwin/catalog/blob/main/site/ja/docs/index.md
- **クイックスタート**: https://github.com/pgextwin/catalog/blob/main/site/ja/docs/quickstart.md
- **CLI 1.0 リファレンス**: https://github.com/pgextwin/catalog/blob/main/site/ja/docs/cli-reference.md
- **カタログ & CLI リポジトリ**: https://github.com/pgextwin/catalog
- **中央ビルドレシピ & バイナリ**: https://github.com/pgextwin/build
- **Scoop バケット**: https://github.com/pgextwin/scoop-pgextwin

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

- **Coverage**: **63 central extensions (296 slots)** built and verified for Windows x64 across PostgreSQL `15`, `16`, `17`, `18`, and `19`, while preserving upstream licenses and third-party notices.
- **Standalone CLI 1.0.0 (`pgextwin.exe`)**: Reads the signed `pgextwin.catalog.feed/v1` catalog and supports `list`, `download`, `verify`, and `install` in a single Windows x64 executable.
- **Verification & Safety Boundaries**:
  - `pgextwin list`, `download`, `verify`, and default `install` (dry-run) are non-invasive and do not modify PostgreSQL installations, Windows services, the Windows Registry, `postgresql.conf`, or custom environment variables.
  - Opt-in `pgextwin install --apply` verifies the signed install grant and provenance proofs before placing files into the PostgreSQL prefix via an NTFS journal and `.pgextwin-install\OWNERS.json` ownership ledger while PostgreSQL is stopped. Running `CREATE EXTENSION` remains an explicit administrator SQL step.

### Getting Started

#### 1. Scoop (Public Bucket Available)

```powershell
scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin
scoop install pgextwin/pgextwin
pgextwin --version
```

#### 2. Direct Download from GitHub Releases

- Release page: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
- Verify `pgextwin.exe` (`10,091,520 bytes`, SHA-256 `a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`) against `SHA256SUMS.txt` and place it on your `PATH`.

> **External distribution status**: Pull requests to `microsoft/winget-pkgs` (WinGet) and `awesome-postgres` have been submitted and are currently pending upstream review (not yet merged).

### Quick Example

```powershell
pgextwin list --origin central --pg 17 --arch x64
pgextwin download vector --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_run01
pgextwin verify C:\pgextwin-staging\pg17_x64_run01
```

For full `pgextwin install` syntax and prerequisites, see the [Install Guide](https://github.com/pgextwin/catalog/blob/main/site/en/docs/install.md).

### Links

- **Catalog Website (English)**: https://pgextwin.github.io/catalog/en/
- **Documentation Hub**: https://github.com/pgextwin/catalog/blob/main/site/en/docs/index.md
- **Quickstart Guide**: https://github.com/pgextwin/catalog/blob/main/site/en/docs/quickstart.md
- **CLI 1.0 Reference**: https://github.com/pgextwin/catalog/blob/main/site/en/docs/cli-reference.md
- **Catalog & CLI Repository**: https://github.com/pgextwin/catalog
- **Central Build Recipes & Binaries**: https://github.com/pgextwin/build
- **Scoop Bucket**: https://github.com/pgextwin/scoop-pgextwin

`pgextwin` is an independent, unofficial Windows packaging and catalog effort. Please report Windows build or CLI issues on the `pgextwin` repositories rather than upstream extension trackers.
```
