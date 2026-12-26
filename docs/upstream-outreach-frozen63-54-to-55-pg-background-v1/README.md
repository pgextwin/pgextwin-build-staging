# Upstream Contact Preparation (+1): `vibhorkum/pg_background` (`v2.0.5`)

**DRAFT ONLY / NOT SENT / NO MERGE / NO FORMAL INCLUSION / NO PUBLICATION / NO SIGNING / NO DISPATCH.**

## Numerator Impact
- **Frozen-`095ebfc6` 63-extension upstream-contact preparation coverage**: **`54/63 -> 55/63` (`+1`)**
- **Target**: `pg_background` (`vibhorkum/pg_background` `v2.0.5`, 5 slots: PG `15, 16, 17, 18, 19`)
- **Remaining uncovered frozen-`095ebfc6` extensions (8)**: `pg_bulkload`, `pg_jobmon`, `pgsentinel`, `pgtt`, `plan_filter`, `pllua`, `q3c`, `safeupdate`
- **Unchanged formal/actual counts**: `actualSentCount = 0` (`0/79` and `0/63`), `ownerApprovedCount = 0`, `formalIntegrationCount = 0/296`, `formalPublishedCount = 0/296`, `formalSignedCount = 0/296`

## Non-Duplication & Scope Reconciliation
- Checked open PRs in `pgextwin/pgextwin-build-staging` through `#1107` (including `#832`, `#836`, `#845`, `#961`–`#1063`, `#1092`, `#1097`, `#1104`).
- `#1092` covers `54/63` extensions in `effective-recipes.json` (counting `anon`/`postgresql_anonymizer`). `pg_background` has **0** hits in `#1092`, `#832`, and all open upstream-contact PRs.
- Masked private-master ordinals (`PERMISSION-03`, `PERMISSION-36`, `PERMISSION-41`, `PERMISSION-54` in `#1097`) are **not** mapped or guessed here because the owner's private master is not stored in public staging.
- Does not overlap dot's `HOLD-OWN-01` remaining-item reconciliation (`timeseries|15..18`).

## Verified Recipient, Channel & Primary Evidence
- **Maintainer**: Vibhor Kumar (`@vibhorkum`; `META.json` maintainer contact: `vibhor.kumar@enterprisedb.com`)
- **Primary Contact Channel**: GitHub Issues — `https://github.com/vibhorkum/pg_background/issues` (verified `has_issues: true`, `has_discussions: false`, `archived: false`, `disabled: false`; listed as `resources.bugtracker.web` in `META.json`)
- **Existing `pgextwin` threads on upstream repo**: `0` (verified read-only via GitHub search API on 2026-12-26)
- **Frozen-`095ebfc6` Pinned Source**:
  - Frozen HEAD: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (`effective-recipes.json` SHA-256: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`)
  - Upstream tag / commit: `v2.0.5` -> `989b0b453a7c8d98ed07f6bc7baf95bc96bbee93` (`2026-11-10T17:09:15Z`)
  - Control file (`pg_background.control`): `default_version = '2.0'`, `relocatable = true`
  - License (`LICENSE` at `v2.0.5`): **PostgreSQL License** (`Copyright (c) 2014-2026, Vibhor Kumar and contributors`; `Portions Copyright (c) 1996-2026, PostgreSQL Global Development Group`), relicensed from GPL-3 in [PR #100](https://github.com/vibhorkum/pg_background/pull/100) (note: GitHub auto-detection returns `NOASSERTION` due to the dual copyright block, so verbatim `LICENSE` bundling is required)
  - 5 Frozen Slots: `pg_background|15` (`15.20`), `pg_background|16` (`16.16`), `pg_background|17` (`17.12`), `pg_background|18` (`18.7`), `pg_background|19` (`19.0`)

## Ready-to-Send Draft Message (NOT SENT)

**Channel**: `https://github.com/vibhorkum/pg_background/issues`  
**Subject**: `Notice & preference check: unofficial Windows x64 packages for pg_background v2.0.5 (PG 15-19) via pgextwin`

```text
Hi @vibhorkum and pg_background maintainers,

Thank you for maintaining `vibhorkum/pg_background` and for relicensing the project under the PostgreSQL License in v2.0.

I am preparing unofficial Windows x64 (`MSVC x64`) binary packages of `pg_background` (`v2.0.5`, commit `989b0b453a7c8d98ed07f6bc7baf95bc96bbee93`, SQL `default_version = 2.0`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any attribution, naming, or disclaimer preferences before public distribution.

### Packaging & attribution summary
- **Upstream source**: `https://github.com/vibhorkum/pg_background` tag `v2.0.5` (`989b0b453a7c8d98ed07f6bc7baf95bc96bbee93`)
- **Target PostgreSQL versions**: 15, 16, 17, 18, and 19 (Windows x64)
- **License & notice preservation**: Preserving the upstream `LICENSE` (PostgreSQL License, `Copyright (c) 2014-2026, Vibhor Kumar and contributors` and `Portions Copyright (c) 1996-2026, PostgreSQL Global Development Group`) verbatim alongside `README.md` and an explicit notice stating that these are unofficial `pgextwin` Windows builds compiled from the official `pg_background` source.
- **Public catalog (post-publication)**: `{{CATALOG_URL}}` (release page: `{{RELEASE_URL}}`)

### Question (no action required)
Do you have any preferred wording, attribution, or Windows-specific caveats you would like us to include when listing unofficial `pgextwin` Windows x64 packages for `pg_background`? If you would prefer not to have unofficial Windows builds listed, we will respect that immediately.

Best regards,
pgextwin maintainer
```

## Pre-Send Prerequisites & Owner Approval Gates
1. Formal public publication of the `pgextwin` catalog and anonymous HTTP 200 readback of `{CATALOG_URL}` and `{RELEASE_URL}` (replace placeholders before send).
2. Completion of SEO 6/6 (`#1093`/`#1103`) and PGPORT resolution or explicit owner deferral (`#610`/`#1097`).
3. Fresh read-only duplicate check on `https://github.com/vibhorkum/pg_background/issues` immediately prior to posting.
4. Owner private-master cross-check confirming no prior sent message or conflicting purpose for `vibhorkum/pg_background`.
5. Explicit per-item owner approval (`ownerDecision == APPROVED`; currently `PENDING`).
6. Adherence to `#1097` pacing limits (`<= 3` contacts per 24h across all channels, `>= 60` minutes between posts).

## Offline Verification
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-frozen63-54-to-55-pg-background-v1/test_pg_background_outreach_pack.py
```
