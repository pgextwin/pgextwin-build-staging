# Scoop 提出入力 新 EXE（`cli-v1.0.0`）SHA-256 整合 直接入力（2/2）

- **提出先**: Path B 独自公開バケット `pgextwin/scoop-pgextwin`（`bucket/pgextwin.json`・トピック `scoop-bucket`）先行、人気基準達成後に Path A `ScoopInstaller/Main` PR
- **状態**: 提出入力のみ（**実提出・実登録未実施 / SEO 外部施策 0/6 件維持**）
- **整合元**: `pgextwin/catalog` Release `cli-v1.0.0` ライブ実測値（`10,091,520 bytes`、`SHA-256: a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`、`SHA256SUMS.txt` 一致）および既存 `#1663`（文面テンプレート）・`#1685`（厳密 `checkver` / `autoupdate` 実体）

## `#1663` / `#1685` からの更新ポイント（重複なし差分）

- **`#1685` `bucket/pgextwin.json`**: `architecture.64bit.hash` を旧値から新 EXE の小文字 64-hex **`a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`** へ更新。
- **`#1685` `description`**: 現行 `cli-v1.0.0` リリースノートに合わせ、`install` 対応の事実表現へ整合。`checkver`（GitHub Releases API JSONPath）および `autoupdate`（`$baseurl/SHA256SUMS.txt`＋`(?m)^$sha256[ \t]+\*?pgextwin\.exe\r?$`）は `#1685` の検証済み定義をそのまま維持し、新 `SHA256SUMS.txt` からの抽出一致を実測確認済み。
- **`#1663` `SEO-5-SCOOP-SUBMISSION-FINAL.md`**: 未解決トークン（`{{CLI_VERSION}}`・`{{CLI_EXE_URL}}`・`{{CLI_SHA256}}`・`{{CLI_LICENSE}}`）をすべて実測確定値へ解決した提出即用文面へ確定。

---

## 1. 確定版 Scoop マニフェスト（`bucket/pgextwin.json`）

```json
{
    "version": "1.0.0",
    "description": "Standalone Windows x64 command-line tool (pgextwin.exe) for discovering, downloading, verifying, and installing PostgreSQL extension archives and tools from the signed pgextwin.catalog.feed/v1 catalog.",
    "homepage": "https://pgextwin.github.io/catalog/",
    "license": {
        "identifier": "PostgreSQL",
        "url": "https://github.com/pgextwin/catalog/blob/cli-v1.0.0/LICENSE"
    },
    "architecture": {
        "64bit": {
            "url": "https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin.exe",
            "hash": "a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe"
        }
    },
    "bin": "pgextwin.exe",
    "checkver": {
        "github": "https://api.github.com/repos/pgextwin/catalog/releases?per_page=100",
        "jsonpath": "$[?(@.draft == false && @.prerelease == false)].tag_name",
        "regex": "(?:^|\")cli-v([0-9]+\\.[0-9]+\\.[0-9]+)(?:\"|$)"
    },
    "autoupdate": {
        "architecture": {
            "64bit": {
                "url": "https://github.com/pgextwin/catalog/releases/download/cli-v$version/pgextwin.exe"
            }
        },
        "hash": {
            "url": "$baseurl/SHA256SUMS.txt",
            "regex": "(?m)^$sha256[ \\t]+\\*?pgextwin\\.exe\\r?$"
        }
    }
}
```

---

## 2. 確定版 Path B 独自バケット文面（`pgextwin/scoop-pgextwin`）

- **リポジトリ説明**: `Official Scoop bucket for pgextwin (Windows x64 PostgreSQL extension CLI)`
- **GitHub トピック**: `scoop-bucket`

### `README.md`

```markdown
# scoop-pgextwin

Official [Scoop](https://scoop.sh/) bucket for **pgextwin** (`1.0.0`), a standalone Windows x64 CLI (`pgextwin.exe`) for discovering, downloading, verifying, and installing PostgreSQL extension archives and tools from the signed `pgextwin.catalog.feed/v1` catalog.

## Installation

```powershell
scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin
scoop install pgextwin/pgextwin
```

## Verify Installation

```powershell
pgextwin --version
```

## Release Verification

- Release tag: `cli-v1.0.0` (`https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0`)
- Binary: `pgextwin.exe` (`10,091,520` bytes, SHA-256 `a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`)
- Catalog site: https://pgextwin.github.io/catalog/
```

---

## 3. 確定版 Path A Pull Request 文面（`ScoopInstaller/Main`・人気基準達成後）

### PR タイトル

```text
pgextwin: Add version 1.0.0
```

### PR 本文

```markdown
## Summary
- Adds `bucket/pgextwin.json` for **pgextwin** (`1.0.0`), a standalone Windows x64 CLI (`pgextwin.exe`) for discovering, downloading, verifying, and installing PostgreSQL extension archives and tools from the signed `pgextwin.catalog.feed/v1` catalog.
- Homepage: https://pgextwin.github.io/catalog/
- Release & checksums: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
- Verified release asset: `pgextwin.exe` (`10,091,520` bytes, SHA-256 `a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`, matching `SHA256SUMS.txt`).

## Pre-Submission Checklist
- [ ] Repository meets `ScoopInstaller/Main` popularity criteria (`>= 500 stars` and `>= 150 forks`).
- [ ] Local install test (`scoop install ./bucket/pgextwin.json`), `pgextwin --version` (`1.0.0`), and `scoop uninstall pgextwin` passed on Windows x64.
- [ ] `checkver` and `autoupdate` verified against the published `cli-v1.0.0` release and `SHA256SUMS.txt`.
```
