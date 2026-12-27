# Clean Website Public Docs Pack Part 16: Roadmap / Governance / Community Guides (EN/JA)

Direct-input draft pack for public-facing Website project & community guides (**Roadmap**, **Governance**, and **Community**) in English and Japanese (`3 topics × 2 languages = 6 documents`), bound to the live-verified clean repositories and CLI 1.0 contract.

## Scope & Clean Baselines (Live-Measured 2026-12-27)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `6d7e5e6d2511bb648e6062300570fb4b79b2553a`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- Verified CLI 1.0 contract reference: `tools/registry-v1/README.md` (`74edabec2c13` in `catalog-clean-candidate@0d3ccb8b`)

## Duplicate Check (Verified Against Open Draft PRs up to `#1337`)

Confirmed **no overlap** with any existing open draft PR in `pgextwin/pgextwin-build-staging`:
- Public Docs Parts 1–15: `#1312`, `#1317`, `#1319`, `#1321`, `#1322`, `#1324`, `#1326`, `#1327`, `#1328`, `#1329`, `#1331`, `#1332`, `#1335`, `#1336`, `#1337`
- Cross-references `#1317` (`CONTRIBUTING`/`SECURITY`/`SUPPORT`), `#1321` (`CODE_OF_CONDUCT`), and `#1324` (`Changelog`/`Versioning`/`Deprecation`) without duplicating their content.
- Keyword search (`roadmap OR governance OR community`, open PRs) returned only legacy frozen `095ebfc6` internal packs and build/SEO PRs with zero Website public-docs overlap.

## Included Drafts (6 Website Documents Ready on Muse Apply)

| # | Topic | Language | Draft Path | Target Placement Placeholder |
|---|---|---|---|---|
| 1 | Roadmap | EN | `drafts/website/roadmap-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/roadmap.md` |
| 2 | Roadmap | JA | `drafts/website/roadmap-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/roadmap.md` |
| 3 | Governance | EN | `drafts/website/governance-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/governance.md` |
| 4 | Governance | JA | `drafts/website/governance-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/governance.md` |
| 5 | Community | EN | `drafts/website/community-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/community.md` |
| 6 | Community | JA | `drafts/website/community-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/community.md` |

## Direct-Input Application Procedure (For Muse Post-G1)

1. Resolve all `null` placeholders in `website-roadmap-governance-community-manifest.json`.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}`.
3. Register Roadmap, Governance, and Community in Website navigation alongside Parts 2, 4, and 6 (`#1317`, `#1321`, `#1324`).
4. Verify zero unresolved `{{...}}` tokens, EN/JA parity, and strict CLI 1.0 contract alignment.

## Numerator & Phase B Impact

- **Public-facing Website docs ready on Muse apply**: `+6` (`Roadmap`, `Governance`, `Community` × EN/JA)
- **Phase B**: `0/2` maintained (`delta: 0`; advances to `2/2` only after G1 final confirmation)

## Governance & Offline Verification

- Draft PR only; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repository mutation, external/upstream submission, billing, NOTICE domain edits, safety-pack generation, or new gates/denominators.
- Offline test suite: `python3 -m unittest docs/clean-website-roadmap-governance-community-pack-v1/test_clean_website_roadmap_governance_community_pack.py`
