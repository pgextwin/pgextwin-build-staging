# Clean Website Public Docs Pack Part 14: Backup / Recovery / High Availability Guides (EN/JA)

Direct-input draft pack for public-facing Website resilience guides (**Backup**, **Recovery**, and **High Availability**) in English and Japanese (`3 topics × 2 languages = 6 documents`), bound to the live-verified clean repositories and CLI 1.0 contract.

## Scope & Clean Baselines (Live-Measured 2026-12-27)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `01b8be6266b5054ec5f5f695828309f8c1e22beb`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- Verified CLI 1.0 contract reference: `tools/registry-v1/README.md` (`74edabec2c13` in `catalog-clean-candidate@0d3ccb8b`)

## Duplicate Check (Verified Against Open Draft PRs up to `#1335`)

Confirmed **no overlap** with any existing open draft PR in `pgextwin/pgextwin-build-staging`:
- `#930`: NOTICE domain (excluded, untouched)
- `#1120` / `#1224`: Extensions list / Compatibility / Website parity (excluded)
- `#1291`: `packageInfo` copy (excluded)
- `#1308` / `#1309`: Phase B 2-repo cutover & post-cutover verification/rollback (excluded)
- `#1312`–`#1335`: Public Docs Parts 1–13 (`#1312`, `#1317`, `#1319`, `#1321`, `#1322`, `#1324`, `#1326`, `#1327`, `#1328`, `#1329`, `#1331`, `#1332`, `#1335`)
- Keyword search (`backup OR recovery OR "high availability"`, open PRs) returned only legacy frozen `095ebfc6` 296-slot internal JSONL packs (`#1131`, `#1145`) and internal build diagnostics with zero Website public-docs overlap.

## Included Drafts (6 Website Documents Ready on Muse Apply)

| # | Topic | Language | Draft Path | Target Placement Placeholder |
|---|---|---|---|---|
| 1 | Backup Guide | EN | `drafts/website/backup-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/backup.md` |
| 2 | Backup Guide | JA | `drafts/website/backup-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/backup.md` |
| 3 | Recovery Guide | EN | `drafts/website/recovery-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/recovery.md` |
| 4 | Recovery Guide | JA | `drafts/website/recovery-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/recovery.md` |
| 5 | High Availability Guide | EN | `drafts/website/high-availability-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/high-availability.md` |
| 6 | High Availability Guide | JA | `drafts/website/high-availability-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/high-availability.md` |

## Direct-Input Application Procedure (For Muse Post-G1)

1. Resolve all `null` placeholders in `website-backup-recovery-ha-manifest.json`.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}`.
3. Register Backup, Recovery, and High Availability in Website navigation alongside Parts 3, 7–13 (`#1319`, `#1326`–`#1329`, `#1331`, `#1332`, `#1335`).
4. Verify zero unresolved `{{...}}` tokens, EN/JA parity, and strict CLI 1.0 contract alignment.

## Numerator & Phase B Impact

- **Public-facing Website docs ready on Muse apply**: `+6` (`Backup`, `Recovery`, `High Availability` × EN/JA)
- **Phase B**: `0/2` maintained (`delta: 0`; advances to `2/2` only after G1 final confirmation)

## Governance & Offline Verification

- Draft PR only; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repository mutation, external/upstream submission, billing, NOTICE domain edits, safety-pack generation, or new gates/denominators.
- Offline test suite: `python3 -m unittest docs/clean-website-backup-recovery-ha-pack-v1/test_clean_website_backup_recovery_ha_pack.py`
