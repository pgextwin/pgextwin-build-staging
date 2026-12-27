# Clean Website Public Docs Pack Part 11: Reference / API / CLI Reference (EN/JA)

Direct-input draft pack for public-facing Website technical reference documentation (**Catalog & Signed Feed Reference**, **JSON Output & Automation API Reference**, and **CLI 1.0 Full Reference**) in English and Japanese (`3 topics × 2 languages = 6 documents`), bound to the live-verified clean repositories and CLI 1.0 contract.

## Scope & Clean Baselines (Live-Measured 2026-12-27)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `01b8be6266b5054ec5f5f695828309f8c1e22beb`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- Verified CLI 1.0 contract reference: `tools/registry-v1/README.md` (`74edabec2c13` in `catalog-clean-candidate@0d3ccb8b`)

## Duplicate Check (Verified Against Open Draft PRs up to `#1330`)

Confirmed **no overlap** with any existing open draft PR in `pgextwin/pgextwin-build-staging`:
- `#930`: NOTICE domain (excluded, untouched)
- `#1120` / `#1224`: Extensions list / Compatibility / Website parity (excluded)
- `#1291`: `packageInfo` copy (excluded)
- `#1308` / `#1309`: Phase B 2-repo cutover & post-cutover verification/rollback (excluded)
- `#1312`: Part 1 — clean 2-repo README / Website top copy / Release Notes (EN/JA)
- `#1317`: Part 2 — clean 2-repo CONTRIBUTING / SECURITY / SUPPORT (EN/JA)
- `#1319`: Part 3 — Website Install / FAQ / Troubleshooting (EN/JA)
- `#1321`: Part 4 — clean 2-repo CODE_OF_CONDUCT & Issue/PR templates (EN/JA)
- `#1322`: Part 5 — Website Privacy / Terms / Accessibility (EN/JA)
- `#1324`: Part 6 — clean 2-repo Changelog / Versioning / Deprecation Policy (EN/JA)
- `#1326`: Part 7 — Website Download / Verify / Upgrade & Uninstall Guides (EN/JA)
- `#1327`: Part 8 — Website Getting Started / Quickstart / Onboarding Quick-Reference Checklist (EN/JA) — cross-referenced for onboarding, not duplicated
- `#1328`: Part 9 — Website Concepts / Architecture Overview / Glossary (EN/JA)
- `#1329`: Part 10 — Website Use Cases / Examples / Recipes (EN/JA)
- `#1330`: Live EN/JA exclusion table field audit (excluded)

## Included Drafts (6 Website Documents Ready on Muse Apply)

| # | Topic | Language | Draft Path | Target Placement Placeholder |
|---|---|---|---|---|
| 1 | Reference (Catalog & Signed Feed) | EN | `drafts/website/reference-catalog-feed-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/reference.md` |
| 2 | Reference (Catalog & Signed Feed) | JA | `drafts/website/reference-catalog-feed-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/reference.md` |
| 3 | API (JSON Output & Automation) | EN | `drafts/website/api-json-automation-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/api.md` |
| 4 | API (JSON Output & Automation) | JA | `drafts/website/api-json-automation-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/api.md` |
| 5 | CLI Reference (CLI 1.0 Full Spec) | EN | `drafts/website/cli-reference-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/cli-reference.md` |
| 6 | CLI Reference (CLI 1.0 Full Spec) | JA | `drafts/website/cli-reference-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/cli-reference.md` |

## Direct-Input Application Procedure (For Muse Post-G1)

1. **Resolve placeholders**: Replace every `null` entry in `website-reference-api-cli-manifest.json` with verified post-G1 URLs, feed schema versions, and CLI release metadata.
2. **Place files**: Copy the 6 drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}`.
3. **Wire navigation**: Register Reference, API, and CLI Reference under the Website reference section alongside Getting Started (`#1327`), Concepts/Architecture/Glossary (`#1328`), and Use Cases/Examples/Recipes (`#1329`).
4. **Verify before publish**: Confirm zero unresolved `{{...}}` tokens, EN/JA parity, and strict CLI 1.0 contract alignment.

## Numerator & Phase B Impact

- **Public-facing Website docs ready on Muse apply**: `+6` (`Reference`, `API`, `CLI Reference` × EN/JA)
- **Phase B**: `0/2` maintained (`delta: 0`; advances to `2/2` only after G1 final confirmation)

## Governance & Offline Verification

- Draft PR only; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repository mutation, external/upstream submission, billing, NOTICE domain edits, or new gates/denominators.
- Offline test suite: `python3 -m unittest docs/clean-website-reference-api-cli-pack-v1/test_clean_website_reference_api_cli_pack.py`
