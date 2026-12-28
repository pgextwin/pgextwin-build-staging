# SEO-5: `Scoop` Final Submission Pack (Path B Dedicated Bucket + Path A Main Bucket PR)

- **Execution gate**: Submit ONLY after Phase B public cutover, genuine CLI 1.0 release (anonymous HTTP 200 + verified SHA-256), and `SEO-1`–`SEO-4` completion (`#1627` / `#1645` / `#1419`).
- **Path decision rule (`#1627` / `#1419`)**:
  - **Path B (Immediate Launch Recommended)**: Publish a dedicated public bucket repository `pgextwin/scoop-pgextwin` created from `ScoopInstaller/BucketTemplate` with GitHub topic `scoop-bucket` (no popularity gate).
  - **Path A (After Main Criteria Met)**: Open a PR to `ScoopInstaller/Main` ONLY after the repository satisfies Scoop Main popularity thresholds (`>= 500 stars` and `>= 150 forks`).

---

## 1. Final Scoop Manifest (`bucket/pgextwin.json`)

```json
{
    "version": "{{CLI_VERSION}}",
    "description": "Unofficial Windows x64 CLI to list, download, verify, and install PostgreSQL 15-19 extensions.",
    "homepage": "https://pgextwin.github.io/catalog/",
    "license": "{{CLI_LICENSE}}",
    "architecture": {
        "64bit": {
            "url": "{{CLI_EXE_URL}}",
            "hash": "{{CLI_SHA256}}"
        }
    },
    "bin": "pgextwin.exe",
    "checkver": {
        "url": "https://github.com/pgextwin/catalog/releases",
        "regex": "releases/tag/cli-v([0-9]+(?:\\.[0-9]+)+)\""
    },
    "autoupdate": {
        "architecture": {
            "64bit": {
                "url": "https://github.com/pgextwin/catalog/releases/download/cli-v$version/pgextwin.exe"
            }
        },
        "hash": {
            "url": "$baseurl/SHA256SUMS.txt"
        }
    }
}
```

---

## 2. Path B (Immediate Launch): Dedicated Bucket Copy (`pgextwin/scoop-pgextwin`, English)

- **Repository description**: `Official Scoop bucket for pgextwin (unofficial Windows x64 PostgreSQL 15-19 extension CLI)`
- **Required GitHub topic**: `scoop-bucket`

### Bucket `README.md`

```markdown
# scoop-pgextwin

Official [Scoop](https://scoop.sh/) bucket for **pgextwin**, an unofficial Windows x64 CLI to list, download, verify, and install PostgreSQL 15-19 extensions.

## Installation

```powershell
scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin
scoop install pgextwin/pgextwin
```

## Verify Installation

```powershell
pgextwin --version
```

## Links

- Catalog site: https://pgextwin.github.io/catalog/
- Catalog & CLI releases: https://github.com/pgextwin/catalog
```

---

## 3. Path A (After Main Popularity Criteria Met): PR Copy (`ScoopInstaller/Main`, English)

### PR Title

```text
pgextwin: Add version {{CLI_VERSION}}
```

### PR Body

```markdown
## Summary
- Adds `bucket/pgextwin.json` for **pgextwin** (`{{CLI_VERSION}}`), an unofficial Windows x64 CLI to list, download, verify, and install PostgreSQL 15-19 extensions from the pgextwin signed catalog feed.
- Homepage: https://pgextwin.github.io/catalog/
- Releases: https://github.com/pgextwin/catalog/releases

## Checklist
- [ ] Repository meets `ScoopInstaller/Main` popularity criteria (`>= 500 stars` and `>= 150 forks`).
- [ ] Local install test (`scoop install ./bucket/pgextwin.json`), `pgextwin --version`, and `scoop uninstall pgextwin` passed on Windows x64.
- [ ] `checkver` and `autoupdate` verified against the published `SHA256SUMS.txt`.
```

---

## 4. 日本語オーナー確認ガイド（提出前チェック）

1. 公開直後は `ScoopInstaller/Main` の人気基準（500 stars / 150 forks）を満たさない前提のため、オーナー承認のうえで **Path B（独自公開バケット `pgextwin/scoop-pgextwin`＋`scoop-bucket` トピック）** から先行公開してください。
2. 提出前に Windows 実機で `scoop install ./bucket/pgextwin.json` → `pgextwin --version` → `scoop uninstall pgextwin` を検証し、`{{CLI_VERSION}}`・`{{CLI_EXE_URL}}`・`{{CLI_SHA256}}`・`{{CLI_LICENSE}}` に実測値を差し替えてください。
