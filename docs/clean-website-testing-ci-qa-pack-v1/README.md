# Clean Website Public Docs Pack Part 15: Testing / CI / Quality Assurance Guides (EN/JA)

Direct-input draft pack for public-facing Website verification & engineering guides (**Testing**, **CI**, and **Quality Assurance**) in English and Japanese (`3 topics × 2 languages = 6 documents`), bound to the live-verified clean repositories and CLI 1.0 contract.

## Scope & Clean Baselines (Live-Measured 2026-12-27)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `6d7e5e6d2511bb648e6062300570fb4b79b2553a`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- Verified CLI 1.0 contract reference: `tools/registry-v1/README.md` (`74edabec2c13` in `catalog-clean-candidate@0d3ccb8b`)

## Duplicate Check (Verified Against Open Draft PRs up to `#1336`)

Confirmed **no overlap** with any existing open draft PR in `pgextwin/pgextwin-build-staging`:
- Public Docs Parts 1–14: `#1312`, `#1317`, `#1319`, `#1321`, `#1322`, `#1324`, `#1326`, `#1327`, `#1328`, `#1329`, `#1331`, `#1332`, `#1335`, `#1336`
- Keyword search (`"quality assurance" OR "testing guide" OR "ci guide"`, open PRs) returned zero matches.

## Included Drafts (6 Website Documents Ready on Muse Apply)

| # | Topic | Language | Draft Path | Target Placement Placeholder |
|---|---|---|---|---|
| 1 | Testing Guide | EN | `drafts/website/testing-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/testing.md` |
| 2 | Testing Guide | JA | `drafts/website/testing-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/testing.md` |
| 3 | CI Guide | EN | `drafts/website/ci-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/ci.md` |
| 4 | CI Guide | JA | `drafts/website/ci-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/ci.md` |
| 5 | Quality Assurance Guide | EN | `drafts/website/quality-assurance-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/quality-assurance.md` |
| 6 | Quality Assurance Guide | JA | `drafts/website/quality-assurance-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/quality-assurance.md` |

## Direct-Input Application Procedure (For Muse Post-G1)

1. Resolve all `null` placeholders in `website-testing-ci-qa-manifest.json`.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}`.
3. Register Testing, CI, and Quality Assurance in Website navigation alongside Parts 3, 7–14.
4. Verify zero unresolved `{{...}}` tokens, EN/JA parity, and strict CLI 1.0 contract alignment.

## Numerator & Phase B Impact

- **Public-facing Website docs ready on Muse apply**: `+6` (`Testing`, `CI`, `Quality Assurance` × EN/JA)
- **Phase B**: `0/2` maintained (`delta: 0`; advances to `2/2` only after G1 final confirmation)

## Governance & Offline Verification

- Draft PR only; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repository mutation, external/upstream submission, billing, NOTICE domain edits, or new gates/denominators.
- Offline test suite: `python3 -m unittest docs/clean-website-testing-ci-qa-pack-v1/test_clean_website_testing_ci_qa_pack.py`
