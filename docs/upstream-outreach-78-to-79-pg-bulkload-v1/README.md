# Upstream Contact Preparation (+1): `ossc-db/pg_bulkload` (`VERSION3_1_23` / `3.1.23`)

**DRAFT ONLY / NOT SENT / NO MERGE / NO FORMAL INCLUSION / NO PUBLICATION / NO SIGNING / NO DISPATCH.**

## Numerator Impact
- **Overall upstream-contact preparation**: **`78/79 -> 79/79` (`+1`)**
- **Frozen-`095ebfc6` 63-extension upstream-contact preparation coverage**: **`55/63 -> 56/63` (`+1`)**
- **Target**: `pg_bulkload` (`ossc-db/pg_bulkload` `VERSION3_1_23`, 1 slot: `pg_bulkload|18` / PG `18.7`)
- **Remaining uncovered frozen-`095ebfc6` extensions (`7/63`)**: `pg_jobmon`, `pgsentinel`, `pgtt`, `plan_filter`, `pllua`, `q3c`, `safeupdate`
- **Unchanged formal/actual counts**: `actualSentCount = 0/79` (`0/63`), `ownerApprovedCount = 0/79`, `formalIntegrationCount = 0/296`, `formalPublishedCount = 0/296`, `formalSignedCount = 0/296`, `dispatchExecutedCount = 0/296`

## Non-Duplication & Scope Check
- Checked open PRs in `pgextwin/pgextwin-build-staging` through `#1109` (including `#1108` for `pg_background`, `#1109` dot's critical-28 rollback/signature handoff, `#1092`, `#1097`, `#1104`, and `#832`–`#1063`).
- `pg_bulkload` has **0** mentions in `#1092`, `#832`, and all open upstream-contact PRs, and **0** existing `pgextwin` issues/PRs on `ossc-db/pg_bulkload`.
- Masked private-master ordinals (`PERMISSION-03`, `PERMISSION-36`, `PERMISSION-41`, `PERMISSION-54` in `#1097`) are **not** mapped or guessed from public data.
- Does not overlap dot's work (`#1106`/`#1109` critical-28 assets, `HOLD-OWN-01`).

## Verified Recipient, Channel & Primary Evidence
- **Maintainer Organization / Copyright Holder**: `ossc-db` / NTT, Inc.
- **Primary Contact Channel**: GitHub Issues — `https://github.com/ossc-db/pg_bulkload/issues` (verified `has_issues: true`, `has_discussions: false`, `archived: false`, `disabled: false`)
- **Existing `pgextwin` threads on upstream repo**: `0` (verified read-only via GitHub search API on 2026-12-26)
- **Frozen-`095ebfc6` Pinned Source**:
  - Frozen HEAD: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (`effective-recipes.json` SHA-256: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`)
  - Upstream tag / commit: `VERSION3_1_23` -> `7e12cbee7afabf3a0fbdf12d62d6989e294d160e` (`2026-01-13T01:43:43Z`)
  - Control template (`lib/pg_bulkload.control.in`): `module_pathname = '$libdir/pg_bulkload'`, `relocatable = false`
  - Primary License (`COPYRIGHT`): **BSD-3-Clause** (`Copyright (c) 2008-2026, NTT, Inc. All rights reserved.`), including clause 3 non-endorsement restriction
  - Secondary Embedded Notice (`lib/nbtree/COPYRIGHT.nbtsort`): **PostgreSQL License** (`Portions Copyright (c) 1996-2026, PostgreSQL Global Development Group`; `Portions Copyright (c) 1994, The Regents of the University of California`)
  - Frozen Slot: `pg_bulkload|18` (`PG 18.7`, `effective_recipe_sha256 = 8f5f4e6a56f082f5c97d128d38e781701556c93561619c97d43939f14a2dc2fd`, `manifest_sha256 = 06977c41b91c6520e5b17d6158f7fa13681c811a1e192ed2c42140293add4614`)

## Ready-to-Send Draft Message (NOT SENT)

**Channel**: `https://github.com/ossc-db/pg_bulkload/issues`  
**Subject**: `Notice & attribution check: unofficial Windows x64 package for pg_bulkload 3.1.23 (PG 18) via pgextwin`

```text
Hi ossc-db / pg_bulkload maintainers,

Thank you for maintaining `ossc-db/pg_bulkload`.

I am preparing an unofficial Windows x64 (`MSVC x64`) binary package of `pg_bulkload` (`3.1.23`, tag `VERSION3_1_23`, commit `7e12cbee7afabf3a0fbdf12d62d6989e294d160e`) for PostgreSQL 18 as part of the `pgextwin` project, and wanted to share a brief heads-up and check if you have any attribution, naming, or non-endorsement disclaimer preferences before public distribution.

### Packaging & license compliance summary
- **Upstream source**: `https://github.com/ossc-db/pg_bulkload` tag `VERSION3_1_23` (`7e12cbee7afabf3a0fbdf12d62d6989e294d160e`)
- **Target PostgreSQL version**: PostgreSQL 18 (`18.7`, Windows x64)
- **License & notice preservation**:
  - Preserving `COPYRIGHT` (BSD-3-Clause, `Copyright (c) 2008-2026, NTT, Inc. All rights reserved.`) verbatim in the binary distribution.
  - Preserving `lib/nbtree/COPYRIGHT.nbtsort` (PostgreSQL License, `Portions Copyright (c) 1996-2026, PostgreSQL Global Development Group` and `Portions Copyright (c) 1994, The Regents of the University of California`) verbatim alongside `README.md`.
  - Explicitly labeling the package as an unofficial third-party `pgextwin` Windows build and ensuring NTT, Inc. and contributor names are not used to endorse or promote the package (per BSD-3-Clause clause 3).
- **Public catalog (post-publication)**: `{{CATALOG_URL}}` (release page: `{{RELEASE_URL}}`)

### Question (no action required)
Do you have any preferred wording, attribution, or Windows-specific caveats you would like us to include when listing an unofficial `pgextwin` Windows x64 build for `pg_bulkload 3.1.23`? If you would prefer not to have unofficial Windows builds listed, we will respect that immediately.

Best regards,
pgextwin maintainer
```

## Pre-Send Prerequisites & Owner Approval Gates
1. Formal public publication of the `pgextwin` catalog and anonymous HTTP 200 readback of `{CATALOG_URL}` and `{RELEASE_URL}` (replace placeholders before send).
2. Completion of SEO 6/6 (`#1093`/`#1103`) and PGPORT resolution or explicit owner deferral (`#610`/`#1097`).
3. Fresh read-only duplicate check on `https://github.com/ossc-db/pg_bulkload/issues` immediately prior to posting.
4. Owner private-master cross-check and `ossc-db` organization pacing/consolidation check across sibling repos (`ossc-db/pg_hint_plan` `#979`, `ossc-db/pg_store_plans` `#1031`, `ossc-db/pg_bulkload`).
5. Verify both `COPYRIGHT` (BSD-3-Clause) and `lib/nbtree/COPYRIGHT.nbtsort` (PostgreSQL License) are bundled in the published binary archive.
6. Explicit per-item owner approval (`ownerDecision == APPROVED`; currently `PENDING`).
7. Adherence to `#1097` pacing limits (`<= 3` contacts per 24h across all channels, `>= 60` minutes between posts).

## Offline Verification
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-78-to-79-pg-bulkload-v1/test_pg_bulkload_outreach_pack.py
```
