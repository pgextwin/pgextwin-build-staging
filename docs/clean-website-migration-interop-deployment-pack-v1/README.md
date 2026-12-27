# Clean Website Public Docs Pack Part 12: Migration / Interoperability / Deployment Guides (EN/JA)

Direct-input draft pack for public-facing Website operational guides (**Migration**, **Interoperability**, and **Deployment**) in English and Japanese (`3 topics × 2 languages = 6 documents`), bound to the live-verified clean repositories and CLI 1.0 contract.

## Scope & Clean Baselines (Live-Measured 2026-12-27)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `01b8be6266b5054ec5f5f695828309f8c1e22beb`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- Verified CLI 1.0 contract reference: `tools/registry-v1/README.md` (`74edabec2c13` in `catalog-clean-candidate@0d3ccb8b`)

## Duplicate Check (Verified Against Open & Closed PRs up to `#1331`)

Confirmed **no overlap** with any existing PR in `pgextwin/pgextwin-build-staging`:
- `#930`: NOTICE domain (excluded, untouched)
- `#1120` / `#1224`: Extensions list / Compatibility / Website parity (excluded)
- `#1291`: `packageInfo` copy (excluded)
- `#1308` / `#1309`: Phase B 2-repo cutover & post-cutover verification/rollback (excluded)
- `#1312`–`#1331`: Public Docs Parts 1–11 (`#1312`, `#1317`, `#1319`, `#1321`, `#1322`, `#1324`, `#1326`, `#1327`, `#1328`, `#1329`, `#1331`)
- Keyword search (`migration OR interoperability OR deployment`, open & closed) returned only internal/legacy PRs (`#1102` org-admin check, `#1130` legacy frozen `095ebfc6` 296-slot JSONL, and build diagnostics) with zero Website public-docs overlap.

## Included Drafts (6 Website Documents Ready on Apply)

| # | Topic | Language | Draft Path | Target Placement Placeholder |
|---|---|---|---|---|
| 1 | Migration Guide | EN | `drafts/website/migration-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/migration.md` |
| 2 | Migration Guide | JA | `drafts/website/migration-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/migration.md` |
| 3 | Interoperability Guide | EN | `drafts/website/interoperability-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/interoperability.md` |
| 4 | Interoperability Guide | JA | `drafts/website/interoperability-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/interoperability.md` |
| 5 | Deployment Guide | EN | `drafts/website/deployment-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/deployment.md` |
| 6 | Deployment Guide | JA | `drafts/website/deployment-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/deployment.md` |

## Direct-Input Application Procedure (Post-G1)

1. Resolve all `null` placeholders in `website-migration-interop-deployment-manifest.json`.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}`.
3. Register Migration, Interoperability, and Deployment in Website navigation alongside Parts 3, 7–11 (`#1319`, `#1326`–`#1329`, `#1331`).
4. Verify zero unresolved `{{...}}` tokens, EN/JA parity, and strict CLI 1.0 contract alignment.

## Numerator & Phase B Impact

- **Public-facing Website docs ready on apply**: `+6` (`Migration`, `Interoperability`, `Deployment` × EN/JA)
- **Phase B**: `0/2` maintained (`delta: 0`; advances to `2/2` only after G1 final confirmation)

## Governance & Offline Verification

- Draft PR only; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repository mutation, external/upstream submission, billing, NOTICE domain edits, or new gates/denominators.
- Offline test suite: `python3 -m unittest docs/clean-website-migration-interop-deployment-pack-v1/test_clean_website_migration_interop_deployment_pack.py`
