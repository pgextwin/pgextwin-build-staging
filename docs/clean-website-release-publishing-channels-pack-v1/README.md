# Clean Website Public Docs Pack Part 19: Release Checklist / Publishing / Distribution Channels Guides (EN/JA)

Direct-input draft pack for public-facing Website release & distribution guides (**Release Checklist**, **Publishing**, and **Distribution Channels**) in English and Japanese (`3 topics × 2 languages = 6 documents`), bound to the live-verified clean repositories and CLI 1.0 contract.

## Scope & Clean Baselines (Live-Measured 2026-12-27)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `6d7e5e6d2511bb648e6062300570fb4b79b2553a`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- Verified CLI 1.0 contract reference: `tools/registry-v1/README.md` (`74edabec2c13` in `catalog-clean-candidate@0d3ccb8b`)

## Duplicate Check (Verified Against Open Draft PRs up to `#1341`)

Confirmed **no overlap** with any existing open draft PR in `pgextwin/pgextwin-build-staging`:
- Public Docs Parts 1–18: `#1312`, `#1317`, `#1319`, `#1321`, `#1322`, `#1324`, `#1326`, `#1327`, `#1328`, `#1329`, `#1331`, `#1332`, `#1335`, `#1336`, `#1337`, `#1338`, `#1340`, `#1341`
- Keyword search (`"release checklist" OR "distribution channels" OR "publishing guide"`, open PRs) returned zero matches.

## Included Drafts (6 Website Documents Ready on Muse Apply)

| # | Topic | Language | Draft Path | Target Placement Placeholder |
|---|---|---|---|---|
| 1 | Release Checklist Guide | EN | `drafts/website/release-checklist-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/release-checklist.md` |
| 2 | Release Checklist Guide | JA | `drafts/website/release-checklist-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/release-checklist.md` |
| 3 | Publishing Guide | EN | `drafts/website/publishing-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/publishing.md` |
| 4 | Publishing Guide | JA | `drafts/website/publishing-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/publishing.md` |
| 5 | Distribution Channels Guide | EN | `drafts/website/distribution-channels-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/distribution-channels.md` |
| 6 | Distribution Channels Guide | JA | `drafts/website/distribution-channels-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/distribution-channels.md` |

## Direct-Input Application Procedure (For Muse Post-G1)

1. Resolve all `null` placeholders in `website-release-publishing-channels-manifest.json`.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}`.
3. Register Release Checklist, Publishing, and Distribution Channels in Website navigation alongside Changelog/Versioning (`#1324`), Testing/CI/QA (`#1337`), and Roadmap/Governance (`#1338`).
4. Verify zero unresolved `{{...}}` tokens, 1:1 heading parity, and strict CLI 1.0 contract alignment.

## Numerator & Phase B Impact

- **Public-facing Website docs ready on Muse apply**: `+6` (`Release Checklist`, `Publishing`, `Distribution Channels` × EN/JA)
- **Phase B**: `0/2` maintained (`delta: 0`; advances to `2/2` only after G1 final confirmation)

## Governance & Offline Verification

- Draft PR only; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repository mutation, external/upstream submission, billing, or new gates/denominators.
- Offline test suite: `python3 -m unittest docs/clean-website-release-publishing-channels-pack-v1/test_clean_website_release_publishing_channels_pack.py`
