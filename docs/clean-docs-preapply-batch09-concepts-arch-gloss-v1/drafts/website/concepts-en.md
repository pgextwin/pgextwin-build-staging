# Core Concepts — pgextwin

- Language: English | [日本語](concepts-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; final website URL/slug undetermined, placeholder `{{SITE_BASE_URL}}`)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1328` (`docs/clean-website-concepts-architecture-glossary-pack-v1/drafts/website/concepts-en.md`)

This page explains the core concepts behind `pgextwin` so you can browse `pgextwin.catalog.feed/v1`, download packages, and verify artifacts accurately.

## 1. Packages and Slots

PostgreSQL extensions on Windows are compiled against a specific PostgreSQL major version and CPU architecture. In `pgextwin`, a **slot** represents a concrete combination of:

- **Package name** (for example, an extension or driver)
- **PostgreSQL major version** (`--pg MAJOR`: supported majors `15` through `19` for PostgreSQL-bound packages)
- **Architecture** (`--arch`: `x64` or `x86`)

By contrast, **standalone** tools are not bound to a single PostgreSQL major version and are included in `pgextwin list` / `pgextwin download` only when no numeric `--pg MAJOR` filter is specified.

## 2. Origins and Categories

Every catalog entry is classified along two axes:

- **Origin (`--origin`)**:
  - `central`: Packages distributed through the central `pgextwin` distribution pipeline
  - `external`: Packages referencing external upstream distribution entries tracked in the catalog
  - `standalone`: Standalone utilities not tied to a numeric PostgreSQL major version
  - `all`: Wildcard selector across origins
- **Category (`--category`)**: `extensions`, `spatial`, `tools`, or `drivers`

## 3. Catalog and Signed Feed (`pgextwin.catalog.feed/v1`)

The **catalog** is the structured index queried by `pgextwin list` and `pgextwin download`. Integrity is anchored by the signed feed contract `pgextwin.catalog.feed/v1` (final public endpoint URL undetermined prior to Phase B cutover).

## 4. Output Folder, Receipt, and Signed Feed Proof

When you run `pgextwin download` with `--output DIR`:
- `DIR` must be a **brand-new folder name** inside an existing parent directory using only ASCII letters/digits, hyphens (`-`), and underscores (`_`) (no Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`).
- Every download transfers and rechecks original file bytes.
- The **receipt** and **signed feed proof** are written into `DIR` **only when the entire requested selection succeeds**.
- Running `pgextwin verify DIR` later validates the entire directory with **no architecture filter**.

## 5. Non-Invasive Design Boundary & Related Documents

`pgextwin` intentionally separates artifact acquisition from server administration. Under the verified CLI 1.0 contract (`list`, `download`, `verify`, `--version`, `COMMAND --help`), no `pgextwin` command installs, upgrades, or uninstalls software or modifies PostgreSQL files, Windows Registry, or databases.

- Bilingual pair: [基本概念 (JA)](concepts-ja.md)
- Companion conceptual guides: [Architecture Overview](architecture-overview-en.md) | [Glossary](glossary-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `getting-started-en.md` | `download-en.md` | `verify-en.md` | `install-en.md` | `VERSIONING_en.md`
