# Core Concepts

This page explains the core concepts behind `pgextwin` so you can browse the catalog, download packages, and verify artifacts accurately.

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

## 3. Catalog and Signed Feed

The **catalog** is the structured index queried by `pgextwin list` and `pgextwin download`. Integrity is anchored by a **signed feed** (`{{SIGNED_FEED_SPEC_URL}}`; final public endpoint URL undetermined until post-G1 release).

## 4. Output Folder, Receipt, and Signed Feed Proof

When you run `pgextwin download` with `--output DIR`:
- `DIR` must be a **new folder name** inside an existing parent directory using only ASCII letters/digits, hyphens (`-`), and underscores (`_`) (no Windows reserved device names).
- Every download transfers and rechecks original file bytes.
- The **receipt** and **signed feed proof** are written into `DIR` **only when the entire requested selection succeeds**.
- Running `pgextwin verify DIR` later validates the entire directory with **no architecture filter**.

## 5. Non-Invasive Design Boundary

`pgextwin` intentionally separates artifact acquisition from server administration. No `pgextwin` command installs, upgrades, or uninstalls software or modifies PostgreSQL files or databases. See the Architecture Overview (`{{WEBSITE_ARCHITECTURE_EN_URL}}`) and Install Guide (`{{INSTALL_GUIDE_URL}}`) for how downloaded files fit into your deployment workflow.
