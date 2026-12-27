# Clean Website Public Docs Pack Part 9: Concepts / Architecture Overview / Glossary (EN/JA)

Direct-input draft pack for public-facing Website reference documentation (**Concepts**, **Architecture Overview**, and **Glossary**) in English and Japanese (`3 topics × 2 languages = 6 documents`), bound to the live-verified clean repositories and CLI 1.0 contract.

## Scope & Clean Baselines (Live-Measured 2026-12-27)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `01b8be6266b5054ec5f5f695828309f8c1e22beb`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- Verified CLI 1.0 contract reference: `tools/registry-v1/README.md` (`74edabec2c13` in `catalog-clean-candidate@0d3ccb8b`)

## Duplicate Check (Verified Against Open & Closed PRs up to `#1327`)

Confirmed **no overlap** with any existing open or closed PR in `pgextwin/pgextwin-build-staging`:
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
- `#1327`: Part 8 — Website Getting Started / Quickstart / CLI Quick Reference (EN/JA)
- Keyword search (`concepts OR architecture OR glossary`, open & closed) returned only internal build/x64-architecture PRs (`#935`, `#719`, `#130`, `#939`, `#548`, `#829`) with zero public-docs overlap.

## Included Drafts (6 Website Documents Ready on Muse Apply)

| # | Topic | Language | Draft Path | Target Placement Placeholder |
|---|---|---|---|---|
| 1 | Concepts | EN | `drafts/website/concepts-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/concepts.md` |
| 2 | Concepts | JA | `drafts/website/concepts-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/concepts.md` |
| 3 | Architecture Overview | EN | `drafts/website/architecture-overview-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/architecture-overview.md` |
| 4 | Architecture Overview | JA | `drafts/website/architecture-overview-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/architecture-overview.md` |
| 5 | Glossary | EN | `drafts/website/glossary-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/glossary.md` |
| 6 | Glossary | JA | `drafts/website/glossary-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/glossary.md` |

## Direct-Input Application Procedure (For Muse Post-G1)

1. **Resolve placeholders**: Replace every `null` entry in `website-concepts-architecture-glossary-manifest.json` with verified post-G1 URLs and release metadata.
2. **Place files**: Copy the 6 drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}`.
3. **Wire navigation**: Add Concepts, Architecture Overview, and Glossary under the Website reference/docs section alongside Getting Started (`#1327`), Download/Verify/Upgrade・Uninstall (`#1326`), and Install/FAQ/Troubleshooting (`#1319`).
4. **Verify before publish**: Confirm zero unresolved `{{...}}` tokens, EN/JA parity, and strict CLI 1.0 contract alignment.

## Numerator & Phase B Impact

- **Public-facing Website docs ready on Muse apply**: `+6` (`Concepts`, `Architecture Overview`, `Glossary` × EN/JA)
- **Phase B**: `0/2` maintained (`delta: 0`; advances to `2/2` only after G1 final confirmation)

## Governance & Offline Verification

- Draft PR only; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repository mutation, external/upstream submission, billing, NOTICE domain edits, or new gates/denominators.
- Offline test suite: `python3 -m unittest docs/clean-website-concepts-architecture-glossary-pack-v1/test_clean_website_concepts_architecture_glossary_pack.py`
