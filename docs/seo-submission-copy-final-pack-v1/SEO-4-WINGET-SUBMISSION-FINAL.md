# SEO-4: `winget` Final Submission Pack (`microsoft/winget-pkgs`)

- **Target repository**: `microsoft/winget-pkgs`
- **Target directory**: `manifests/p/pgextwin/pgextwin/{{CLI_VERSION}}/`
- **Execution gate**: Submit ONLY after Phase B public cutover, genuine CLI 1.0 release (anonymous HTTP 200 + verified SHA-256), and `SEO-1`–`SEO-3` completion (`#1627` / `#1645` / `#1419`).
- **Schema drift note (`#1419`)**: Do NOT hardcode stale `ManifestVersion: 1.6.0` from `#1307`/`#1093`. Populate `{{WINGET_MANIFEST_VERSION}}` using the current version accepted by `wingetcreate` / `winget validate` on submission day.

---

## 1. Final Multi-File YAML Manifests (English)

### 1.1 `pgextwin.pgextwin.yaml`

```yaml
# yaml-language-server: $schema=https://aka.ms/winget-manifest.version.{{WINGET_MANIFEST_VERSION}}.schema.json

PackageIdentifier: pgextwin.pgextwin
PackageVersion: "{{CLI_VERSION}}"
DefaultLocale: en-US
ManifestType: version
ManifestVersion: "{{WINGET_MANIFEST_VERSION}}"
```

### 1.2 `pgextwin.pgextwin.installer.yaml`

```yaml
# yaml-language-server: $schema=https://aka.ms/winget-manifest.installer.{{WINGET_MANIFEST_VERSION}}.schema.json

PackageIdentifier: pgextwin.pgextwin
PackageVersion: "{{CLI_VERSION}}"
InstallerType: portable
Commands:
  - pgextwin
Installers:
  - Architecture: x64
    InstallerUrl: "{{CLI_EXE_URL}}"
    InstallerSha256: "{{CLI_SHA256}}"
ManifestType: installer
ManifestVersion: "{{WINGET_MANIFEST_VERSION}}"
```

### 1.3 `pgextwin.pgextwin.locale.en-US.yaml`

```yaml
# yaml-language-server: $schema=https://aka.ms/winget-manifest.defaultLocale.{{WINGET_MANIFEST_VERSION}}.schema.json

PackageIdentifier: pgextwin.pgextwin
PackageVersion: "{{CLI_VERSION}}"
PackageLocale: en-US
Publisher: pgextwin
PublisherUrl: https://github.com/pgextwin/catalog
PublisherSupportUrl: https://github.com/pgextwin/catalog/issues
PackageName: pgextwin
PackageUrl: https://pgextwin.github.io/catalog/
License: "{{CLI_LICENSE}}"
LicenseUrl: https://github.com/pgextwin/catalog/blob/main/LICENSE
ShortDescription: Unofficial Windows x64 CLI to list, download, verify, and install PostgreSQL 15-19 extensions.
Description: >-
  pgextwin is an unofficial command-line tool for Windows x64 that discovers,
  downloads, cryptographically verifies, and installs prebuilt PostgreSQL
  extensions (PostgreSQL 15 through 19) from the pgextwin signed catalog feed.
Tags:
  - cli
  - database
  - extensions
  - postgres
  - postgresql
  - windows
ReleaseNotesUrl: https://github.com/pgextwin/catalog/releases/tag/cli-v{{CLI_VERSION}}
ManifestType: defaultLocale
ManifestVersion: "{{WINGET_MANIFEST_VERSION}}"
```

---

## 2. Final Pull Request Copy (`microsoft/winget-pkgs`, English)

### PR Title

```text
New package: pgextwin.pgextwin version {{CLI_VERSION}}
```

### PR Body

```markdown
## Summary
- Adds the portable Windows x64 CLI package `pgextwin.pgextwin` (`{{CLI_VERSION}}`), an unofficial command-line tool to list, download, verify, and install PostgreSQL 15-19 extensions on Windows x64.
- Official catalog site: https://pgextwin.github.io/catalog/
- Release & source repository: https://github.com/pgextwin/catalog/releases/tag/cli-v{{CLI_VERSION}}

## Validation Performed
- [ ] `winget validate --manifest manifests/p/pgextwin/pgextwin/{{CLI_VERSION}}/` passed with zero errors.
- [ ] Local install test (`winget install --manifest manifests/p/pgextwin/pgextwin/{{CLI_VERSION}}/`) succeeded and `pgextwin --version` matched `{{CLI_VERSION}}`.
- [ ] `InstallerUrl` verified anonymous HTTP 200 and `InstallerSha256` matched the published release asset.
```

---

## 3. 日本語オーナー確認ガイド（提出前チェック）

1. 提出当日に Windows 実機で `wingetcreate` / `winget validate` を実行し、`{{WINGET_MANIFEST_VERSION}}`・`{{CLI_VERSION}}`・`{{CLI_EXE_URL}}`・`{{CLI_SHA256}}`・`{{CLI_LICENSE}}` を実測値へ差し替えてください。
2. 公開済みリリースアセットを後から上書きすると `InstallerSha256` 検証が破損するため、差し替えが必要な場合は必ず新バージョンまたは削除／置換 PR で対応してください（`#1419` 切り戻し手順準拠）。
