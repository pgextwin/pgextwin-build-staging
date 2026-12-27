# Clean Website Public Docs Pack Part 17: Licensing / Attribution / Third-party Notices Guides (EN/JA)

Direct-input draft pack for public-facing Website user guides (**Licensing**, **Attribution**, and **Third-party Notices**) in English and Japanese (`3 topics × 2 languages = 6 documents`), bound to the live-verified clean repositories and CLI 1.0 contract.

> **Boundary Note:** This pack drafts public-facing Website documentation explaining licensing, attribution, and how users read third-party notices. It does **not** touch or resume internal NOTICE `#930` producer/bundle work.

## Scope & Clean Baselines (Live-Measured 2026-12-27)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `6d7e5e6d2511bb648e6062300570fb4b79b2553a`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- Verified CLI 1.0 contract reference: `tools/registry-v1/README.md` (`74edabec2c13` in `catalog-clean-candidate@0d3ccb8b`)

## Duplicate Check (Verified Against Open Draft PRs up to `#1339`)

Confirmed **no overlap** with any existing open draft PR in `pgextwin/pgextwin-build-staging`:
- Public Docs Parts 1–16: `#1312`, `#1317`, `#1319`, `#1321`, `#1322`, `#1324`, `#1326`, `#1327`, `#1328`, `#1329`, `#1331`, `#1332`, `#1335`, `#1336`, `#1337`, `#1338`
- Excluded domains: `#1291` (`packageInfo`), `#1120`/`#1224` (`Extensions`/`Compatibility`), `#1308`/`#1309` (`Phase B`), `#930` (internal NOTICE), `#1339` (release appendix & feed audit)
- Keyword search (`licensing OR attribution OR "third-party notices"`, open PRs) returned only internal permission/NOTICE/diagnostic PRs with zero Website public-docs overlap.

## Included Drafts (6 Website Documents Ready on Muse Apply)

| # | Topic | Language | Draft Path | Target Placement Placeholder |
|---|---|---|---|---|
| 1 | Licensing Guide | EN | `drafts/website/licensing-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/licensing.md` |
| 2 | Licensing Guide | JA | `drafts/website/licensing-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/licensing.md` |
| 3 | Attribution Guide | EN | `drafts/website/attribution-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/attribution.md` |
| 4 | Attribution Guide | JA | `drafts/website/attribution-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/attribution.md` |
| 5 | Third-party Notices Guide | EN | `drafts/website/third-party-notices-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/third-party-notices.md` |
| 6 | Third-party Notices Guide | JA | `drafts/website/third-party-notices-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/third-party-notices.md` |

## Direct-Input Application Procedure (For Muse Post-G1)

1. Resolve all `null` placeholders in `website-licensing-attribution-notices-manifest.json`.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}`.
3. Register Licensing, Attribution, and Third-party Notices in Website navigation alongside Privacy/Terms/Accessibility (`#1322`) and Governance (`#1338`).
4. Verify zero unresolved `{{...}}` tokens, heading structure, EN/JA parity, and strict CLI 1.0 contract alignment.

## Numerator & Phase B Impact

- **Public-facing Website docs ready on Muse apply**: `+6` (`Licensing`, `Attribution`, `Third-party Notices` × EN/JA)
- **Phase B**: `0/2` maintained (`delta: 0`; advances to `2/2` only after G1 final confirmation)

## Governance & Offline Verification

- Draft PR only; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repository mutation, external/upstream submission, billing, NOTICE `#930` resumption, safety-pack generation, or new gates/denominators.
- Offline test suite: `python3 -m unittest docs/clean-website-licensing-attribution-notices-pack-v1/test_clean_website_licensing_attribution_notices_pack.py`
