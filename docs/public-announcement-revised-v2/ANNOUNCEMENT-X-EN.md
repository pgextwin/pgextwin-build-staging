# (b) X Post Announcement Revised Copy (English)

- **Purpose**: X (formerly Twitter) launch announcement (for manual posting only after owner approval; not posted)
- **Fact Baseline**: `pgextwin/catalog@main` (`fba249ce`), `pgextwin/build@main` (`93f49fe5`), `pgextwin/scoop-pgextwin@main` (`61864a47`), `microsoft/winget-pkgs#519647` (open), `dhamaniasad/awesome-postgres#741` (open)
- **Checks**: Every post fits within X's 280 weighted-character limit (URLs counted as 23 chars), explicitly states unofficial/independent status, and clearly states WinGet & awesome-postgres PRs are submitted and pending merge (never available/listed).

---

## Option 1: Single Post

```text
pgextwin is public: unofficial Windows x64 catalog & CLI 1.0.0 for PostgreSQL 15–19.
63 included extensions (296 slots), EN/JA site (70/70 + 29 non-included localized), & Scoop bucket live. WinGet #519647 & awesome-postgres #741 PRs pending merge.
https://pgextwin.github.io/catalog/en/
```

---

## Option 2: 3-Post Thread

### Post 1/3 (Overview & Scope)

```text
Introducing pgextwin: unofficial Windows x64 catalog & CLI 1.0.0 (pgextwin.exe) for PostgreSQL 15–19 extensions.
63 included extensions (296 slots), offline verification, journaled NTFS install, & full EN/JA site (70 packages + 29 non-included).
https://pgextwin.github.io/catalog/en/
```

### Post 2/3 (Install & Safety Boundaries)

```text
Install via our public Scoop bucket:
scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin
scoop install pgextwin/pgextwin

`install` is dry-run by default; `--apply` uses an NTFS journal & OWNERS.json while PG is stopped. Services & postgresql.conf stay untouched.
```

### Post 3/3 (Docs, Split READMEs & External PR Status)

```text
Both catalog & build READMEs split PostgreSQL user and developer guides (WinGet #519647 & awesome-postgres #741 PRs are pending merge):
CLI 1.0.0: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
Builds: https://github.com/pgextwin/build
Docs: https://github.com/pgextwin/catalog/blob/main/site/en/docs/index.md
```
