# Third-party Notices Guide

How to locate, read, and verify third-party notices (`NOTICE` and bundled license files) in `pgextwin` downloads and repositories.

## 1. Where Third-Party Notices Live

- **Repository level**: Public build (`{{BUILD_REPO_URL}}`) and catalog (`{{CATALOG_REPO_URL}}`) repositories host top-level license and third-party notice documentation (`{{NOTICES_INDEX_URL}}`).
- **Downloaded package level**: Each verified package acquired via `pgextwin download` includes its applicable license and third-party notice files inside the downloaded output directory (`--output DIR`).

## 2. How to Read Third-Party Notices

A third-party notice file identifies:
1. The upstream component or dependency name and version scope.
2. The applicable license identifier or full license text.
3. Required copyright statements and attribution notices that must be retained on redistribution.

## 3. Verifying Integrity Before Inspection or Redistribution

Always run `pgextwin verify DIR [--json]` before inspecting or redistributing files from a downloaded folder:

```powershell
pgextwin verify DIR --json
```

`pgextwin verify DIR` checks the entire directory with no architecture filter and never modifies PostgreSQL installations or databases. If a license or notice discrepancy is found, do not redistribute the affected files and report it through Support (`{{SUPPORT_URL}}`) or GitHub Issues (`{{GITHUB_ISSUES_URL}}`).
