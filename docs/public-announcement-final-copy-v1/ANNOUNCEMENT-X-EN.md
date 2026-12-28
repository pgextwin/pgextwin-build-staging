# (b) X Post Announcement Final Copy (English)

- **Purpose**: X (formerly Twitter) launch announcement (for manual posting only after owner approval)
- **Checks**: Every post fits within X's 280 weighted-character limit (URLs counted as 23 chars), explicitly states unofficial/independent status, and accurately describes WinGet and awesome-postgres as submitted / pending review (not yet merged).

---

## Option 1: Single Post

```text
pgextwin is public: an unofficial Windows x64 catalog & CLI 1.0.0 for PostgreSQL 15–19 extensions.
63 central extensions (296 slots), offline verification & journaled NTFS install.
Scoop bucket is live; WinGet & awesome-postgres PRs are pending review.
https://pgextwin.github.io/catalog/en/
```

---

## Option 2: 3-Post Thread

### Post 1/3 (Overview & Scope)

```text
Introducing pgextwin: an unofficial Windows x64 catalog & standalone CLI 1.0.0 (pgextwin.exe) for PostgreSQL 15–19 extensions.
63 central extensions (296 slots), signed feed offline verification, and verified NTFS install.
https://pgextwin.github.io/catalog/en/
```

### Post 2/3 (Install & Safety Boundaries)

```text
Install via our public Scoop bucket:
scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin
scoop install pgextwin/pgextwin

`install` is dry-run by default; `--apply` uses an NTFS journal & OWNERS.json while PG is stopped. Services & postgresql.conf stay untouched.
```

### Post 3/3 (Links & External PR Status)

```text
Direct CLI 1.0.0 release, build recipes, and docs (WinGet & awesome-postgres PRs are submitted and pending review):
Release: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
Builds: https://github.com/pgextwin/build
Docs: https://github.com/pgextwin/catalog/blob/main/site/en/docs/index.md
```
