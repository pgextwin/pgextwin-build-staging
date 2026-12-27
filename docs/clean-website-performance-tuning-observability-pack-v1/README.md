# Clean Website Public Docs Pack Part 13: Performance / Tuning / Observability Guides (EN/JA)

Direct-input draft pack for public-facing Website operational guides (**Performance**, **Tuning**, and **Observability**) in English and Japanese (`3 topics × 2 languages = 6 documents`), bound to the live-verified clean repositories and CLI 1.0 contract.

## Scope & Clean Baselines (Live-Measured 2026-12-27)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `01b8be6266b5054ec5f5f695828309f8c1e22beb`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- Verified CLI 1.0 contract reference: `tools/registry-v1/README.md` (`74edabec2c13` in `catalog-clean-candidate@0d3ccb8b`)

## Duplicate Check (Verified Against Open Draft PRs up to `#1332`)

Confirmed **no overlap** with any existing open draft PR in `pgextwin/pgextwin-build-staging`:
- `#1291`: `packageInfo` copy (excluded)
- `#1312`–`#1332`: Public Docs Parts 1–12 (`#1312`, `#1317`, `#1319`, `#1321`, `#1322`, `#1324`, `#1326`, `#1327`, `#1328`, `#1329`, `#1331`, `#1332`)
- Keyword search (`performance OR tuning OR observability`, open PRs) returned only legacy frozen `095ebfc6` 296-slot internal JSONL packs (`#1138`, `#1208`) and internal build diagnostics with zero Website public-docs overlap.

## Included Drafts (6 Website Documents Ready on Muse Apply)

| # | Topic | Language | Draft Path | Target Placement Placeholder |
|---|---|---|---|---|
| 1 | Performance Guide | EN | `drafts/website/performance-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/performance.md` |
| 2 | Performance Guide | JA | `drafts/website/performance-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/performance.md` |
| 3 | Tuning Guide | EN | `drafts/website/tuning-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/tuning.md` |
| 4 | Tuning Guide | JA | `drafts/website/tuning-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/tuning.md` |
| 5 | Observability Guide | EN | `drafts/website/observability-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/observability.md` |
| 6 | Observability Guide | JA | `drafts/website/observability-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/observability.md` |

## Direct-Input Application Procedure (For Muse Post-G1)

1. Resolve all `null` placeholders in `website-performance-tuning-observability-manifest.json`.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}`.
3. Register Performance, Tuning, and Observability in Website navigation alongside Parts 3, 7–12 (`#1319`, `#1326`–`#1329`, `#1331`, `#1332`).
4. Verify zero unresolved `{{...}}` tokens, EN/JA parity, and strict CLI 1.0 contract alignment.

## Numerator & Phase B Impact

- **Public-facing Website docs ready on Muse apply**: `+6` (`Performance`, `Tuning`, `Observability` × EN/JA)
- **Phase B**: `0/2` maintained (`delta: 0`; advances to `2/2` only after G1 final confirmation)

## Governance & Offline Verification

- Draft PR only; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repository mutation, external/upstream submission, billing, NOTICE domain edits, or new gates/denominators.
- Offline test suite: `python3 -m unittest docs/clean-website-performance-tuning-observability-pack-v1/test_clean_website_performance_tuning_observability_pack.py`
