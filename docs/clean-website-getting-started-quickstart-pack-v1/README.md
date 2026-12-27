# Clean Website Public Docs Pack Part 8: Getting Started / Quickstart Guides (EN/JA)

Direct-input draft pack for public-facing Website onboarding guides (**Getting Started Overview**, **Quickstart Guide**, and **CLI Quick Reference & First-Run Checklist**) in English and Japanese (`3 topics × 2 languages = 6 documents`), bound to the live-verified clean repositories and CLI 1.0 contract.

## Scope & Clean Baselines (Live-Measured 2026-12-27)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `01b8be6266b5054ec5f5f695828309f8c1e22beb`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- Verified CLI 1.0 contract reference: `tools/registry-v1/README.md` (`74edabec2c13` in `catalog-clean-candidate@0d3ccb8b`)

## Duplicate Check (Verified Against Open & Closed PRs up to `#1326`)

Confirmed **no overlap** with any existing open or closed PR in `pgextwin/pgextwin-build-staging`:
- `#1120` / `#1224`: Extensions list / Compatibility / Website parity (excluded)
- `#1291`: `packageInfo` copy (excluded)
- `#1308` / `#1309`: Phase B 2-repo cutover & post-cutover verification/rollback (excluded)
- `#1312`: Part 1 — clean 2-repo README / Website top copy / Release Notes (EN/JA)
- `#1317`: Part 2 — clean 2-repo CONTRIBUTING / SECURITY / SUPPORT (EN/JA)
- `#1319`: Part 3 — Website Install / FAQ / Troubleshooting (EN/JA) — cross-referenced, not duplicated
- `#1321`: Part 4 — clean 2-repo CODE_OF_CONDUCT & Issue/PR templates (EN/JA)
- `#1322`: Part 5 — Website Privacy / Terms / Accessibility (EN/JA)
- `#1324`: Part 6 — clean 2-repo Changelog / Versioning / Deprecation Policy (EN/JA)
- `#1326`: Part 7 — Website Download / Verify / Upgrade & Uninstall Guides (EN/JA) — cross-referenced, not duplicated

## Included Drafts (6 Website Documents Ready on Muse Apply)

| # | Topic | Language | Draft Path | Target Placement Placeholder |
|---|---|---|---|---|
| 1 | Getting Started Overview | EN | `drafts/website/getting-started-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/getting-started.md` |
| 2 | Getting Started Overview | JA | `drafts/website/getting-started-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/getting-started.md` |
| 3 | Quickstart Guide | EN | `drafts/website/quickstart-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/quickstart.md` |
| 4 | Quickstart Guide | JA | `drafts/website/quickstart-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/quickstart.md` |
| 5 | CLI Quick Reference & First-Run Checklist | EN | `drafts/website/cli-quick-reference-en.md` | `{{WEBSITE_EN_DOCS_DIR}}/cli-quick-reference.md` |
| 6 | CLI Quick Reference & First-Run Checklist | JA | `drafts/website/cli-quick-reference-ja.md` | `{{WEBSITE_JA_DOCS_DIR}}/cli-quick-reference.md` |

## Direct-Input Application Procedure (For Muse Post-G1)

1. **Resolve placeholders**: Replace every `null` entry in `website-getting-started-quickstart-manifest.json` (`website_base_url`, `cli_release_version`, `cli_release_download_url`, `download_guide_url`, `verify_guide_url`, `install_guide_url`, `upgrade_uninstall_guide_url`, `faq_url`, `troubleshooting_url`) with live post-G1 values.
2. **Place files**: Copy each of the 6 Markdown drafts under `drafts/website/` to the corresponding EN/JA Website docs directory (`{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}`).
3. **Wire navigation**: Add links to Getting Started, Quickstart, and CLI Quick Reference in the Website docs sidebar/index alongside Install (`#1319`) and Download/Verify/Upgrade・Uninstall (`#1326`).
4. **Verify before publish**:
   - Confirm zero unresolved `{{...}}` placeholders remain in rendered pages.
   - Confirm all CLI commands match `tools/registry-v1/README.md` (`74edabec2c13`) and the non-invasive guarantee (CLI never installs, upgrades, or uninstalls software or alters PostgreSQL/DB) is intact.
   - Confirm EN/JA cross-links and language switcher parity across all 6 pages.

## Numerator & Phase B Impact

- **Public-facing Website docs ready on Muse apply**: `+6` (`Getting Started Overview`, `Quickstart Guide`, `CLI Quick Reference & First-Run Checklist` × EN/JA)
- **Phase B**: `0/2` maintained (`delta: 0`; advances to `2/2` only after G1 final confirmation)

## Governance & Offline Verification

- Draft PR only; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repository mutation, external/upstream submission, billing, NOTICE domain edits, or new gates/denominators.
- Offline test suite: `python3 -m unittest docs/clean-website-getting-started-quickstart-pack-v1/test_clean_website_getting_started_quickstart_pack.py`
