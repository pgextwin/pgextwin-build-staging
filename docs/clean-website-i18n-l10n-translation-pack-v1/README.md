# Clean Website Public Docs Pack Part 18: Internationalization / Localization / Translation Guides (EN/JA)

Direct-input draft pack for public-facing Website language & locale guides (**Internationalization**, **Localization**, and **Translation**) in English and Japanese (`3 topics × 2 languages = 6 documents`), bound to the live-verified clean repositories and CLI 1.0 contract.

## Scope & Clean Baselines (Live-Measured 2026-12-27)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `6d7e5e6d2511bb648e6062300570fb4b79b2553a`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- Verified CLI 1.0 contract reference: `tools/registry-v1/README.md` (`74edabec2c13` in `catalog-clean-candidate@0d3ccb8b`)

## Duplicate Check (Verified Against Open Draft PRs up to `#1340`)

Confirmed **no overlap** with any existing open draft PR in `pgextwin/pgextwin-build-staging`:
- Public Docs Parts 1–17: `#1312`, `#1317`, `#1319`, `#1321`, `#1322`, `#1324`, `#1326`, `#1327`, `#1328`, `#1329`, `#1331`, `#1332`, `#1335`, `#1336`, `#1337`, `#1338`, `#1340`
- Excluded domains: `#1291` (`packageInfo`), `#1120`/`#1224` (`Extensions`/`Compatibility`), `#1308`/`#1309` (`Phase B`), `#930` (NOTICE)
- Keyword search (`internationalization OR localization OR translation`, open PRs) returned only unrelated internal build diagnostics (`#882`, `#902`, `#923`) with zero Website public-docs overlap.

## Included Drafts (6 Website Documents Ready on Muse Apply)

| # | Topic | Language | Draft Path | Target Placement Placeholder |
|---|---|---|---|---|
| 1 | Internationalization Guide | EN | `drafts/website/internationalization-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/internationalization.md` |
| 2 | Internationalization Guide | JA | `drafts/website/internationalization-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/internationalization.md` |
| 3 | Localization Guide | EN | `drafts/website/localization-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/localization.md` |
| 4 | Localization Guide | JA | `drafts/website/localization-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/localization.md` |
| 5 | Translation Guide | EN | `drafts/website/translation-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/translation.md` |
| 6 | Translation Guide | JA | `drafts/website/translation-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/translation.md` |

## Direct-Input Application Procedure (For Muse Post-G1)

1. Resolve all `null` placeholders in `website-i18n-l10n-translation-manifest.json`.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}`.
3. Register Internationalization, Localization, and Translation in Website navigation alongside Contributing (`#1317`), Glossary (`#1328`), and Community (`#1338`).
4. Verify zero unresolved `{{...}}` tokens, 1:1 heading parity, and strict CLI 1.0 contract alignment.

## Numerator & Phase B Impact

- **Public-facing Website docs ready on Muse apply**: `+6` (`Internationalization`, `Localization`, `Translation` × EN/JA)
- **Phase B**: `0/2` maintained (`delta: 0`; advances to `2/2` only after G1 final confirmation)

## Governance & Offline Verification

- Draft PR only; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repository mutation, external/upstream submission, billing, NOTICE `#930`, safety-pack generation, validator hardening, or new gates/denominators.
- Offline test suite: `python3 -m unittest docs/clean-website-i18n-l10n-translation-pack-v1/test_clean_website_i18n_l10n_translation_pack.py`
