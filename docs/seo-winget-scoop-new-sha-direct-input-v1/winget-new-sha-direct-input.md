# WinGet 提出入力 新 EXE（`cli-v1.0.0`）SHA-256 整合 直接入力（1/2）

- **提出先**: `microsoft/winget-pkgs`（`manifests/p/pgextwin/pgextwin/1.0.0/`）
- **状態**: 提出入力のみ（**実提出・実登録未実施 / SEO 外部施策 0/6 件維持**）
- **整合元**: `pgextwin/catalog` Release `cli-v1.0.0` ライブ実測値（`10,091,520 bytes`、`SHA-256: a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`、`SHA256SUMS.txt` 一致）および既存 `#1663`（文面テンプレート）・`#1685`（`1.28.0` スキーマ実体）

## `#1663` / `#1685` からの更新ポイント（重複なし差分）

- **`#1685` `pgextwin.pgextwin.installer.yaml`**: `InstallerSha256` を旧値から新 EXE の大文字 64-hex **`A86F8FC14F0CA887B039AFE87C82D57EA523BE8A0730D2D2A002EB36C878FBBE`** へ更新。
- **`#1685` `pgextwin.pgextwin.locale.en-US.yaml`**: 現行 `cli-v1.0.0` リリースノートに合わせ、`ShortDescription` を旧「`non-invasive ... discovering, downloading, and verifying`」から `install` 対応の事実表現へ整合。
- **`#1663` `SEO-4-WINGET-SUBMISSION-FINAL.md`**: 未解決トークン（`{{CLI_VERSION}}`・`{{WINGET_MANIFEST_VERSION}}`・`{{CLI_EXE_URL}}`・`{{CLI_SHA256}}`・`{{CLI_LICENSE}}`）をすべて実測確定値へ解決した提出即用 PR 文面へ確定。

---

## 1. 確定版 WinGet マニフェスト（`ManifestVersion: "1.28.0"`）

### 1.1 `manifests/p/pgextwin/pgextwin/1.0.0/pgextwin.pgextwin.yaml`

```yaml
# yaml-language-server: $schema=https://aka.ms/winget-manifest.version.1.28.0.schema.json

PackageIdentifier: pgextwin.pgextwin
PackageVersion: "1.0.0"
DefaultLocale: en-US
ManifestType: version
ManifestVersion: "1.28.0"
```

### 1.2 `manifests/p/pgextwin/pgextwin/1.0.0/pgextwin.pgextwin.installer.yaml`

```yaml
# yaml-language-server: $schema=https://aka.ms/winget-manifest.installer.1.28.0.schema.json

PackageIdentifier: pgextwin.pgextwin
PackageVersion: "1.0.0"
InstallerType: portable
Commands:
  - pgextwin
ReleaseDate: "2026-12-28"
Installers:
  - Architecture: x64
    InstallerUrl: https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin.exe
    InstallerSha256: A86F8FC14F0CA887B039AFE87C82D57EA523BE8A0730D2D2A002EB36C878FBBE
ManifestType: installer
ManifestVersion: "1.28.0"
```

### 1.3 `manifests/p/pgextwin/pgextwin/1.0.0/pgextwin.pgextwin.locale.en-US.yaml`

```yaml
# yaml-language-server: $schema=https://aka.ms/winget-manifest.defaultLocale.1.28.0.schema.json

PackageIdentifier: pgextwin.pgextwin
PackageVersion: "1.0.0"
PackageLocale: en-US
Publisher: pgextwin
PublisherUrl: https://github.com/pgextwin/catalog
PublisherSupportUrl: https://github.com/pgextwin/catalog/issues
PackageName: pgextwin
PackageUrl: https://pgextwin.github.io/catalog/
License: PostgreSQL
LicenseUrl: https://github.com/pgextwin/catalog/blob/cli-v1.0.0/LICENSE
ShortDescription: Standalone Windows x64 command-line tool (pgextwin.exe) for discovering, downloading, verifying, and installing PostgreSQL extension archives and tools from the signed pgextwin.catalog.feed/v1 catalog.
Tags:
  - cli
  - database
  - extensions
  - postgres
  - postgresql
  - windows
ReleaseNotesUrl: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
ManifestType: defaultLocale
ManifestVersion: "1.28.0"
```

---

## 2. 確定版 Pull Request 文面（`microsoft/winget-pkgs`）

### PR タイトル

```text
New package: pgextwin.pgextwin version 1.0.0
```

### PR 本文

```markdown
## Summary
- Adds the portable Windows x64 CLI package `pgextwin.pgextwin` (`1.0.0`), a standalone command-line tool (`pgextwin.exe`) for discovering, downloading, verifying, and installing PostgreSQL extension archives and tools from the signed `pgextwin.catalog.feed/v1` catalog.
- Catalog website: https://pgextwin.github.io/catalog/
- Release & checksums: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
- Verified release asset: `pgextwin.exe` (`10,091,520` bytes, SHA-256 `A86F8FC14F0CA887B039AFE87C82D57EA523BE8A0730D2D2A002EB36C878FBBE`, matching `SHA256SUMS.txt`).

## Pre-Submission Checklist
- [ ] `winget validate --manifest manifests/p/pgextwin/pgextwin/1.0.0/` passed with zero errors on Windows.
- [ ] Local install test (`winget install --manifest manifests/p/pgextwin/pgextwin/1.0.0/`) succeeded and `pgextwin --version` printed `1.0.0`.
- [ ] `InstallerUrl` returned anonymous HTTP 200 and `InstallerSha256` matched the published `cli-v1.0.0` release asset.
```
