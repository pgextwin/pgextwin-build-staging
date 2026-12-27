# Clean Website Public Docs Pack Part 7: Download / Verify / Upgrade & Uninstall Guides (EN/JA)

Direct-input draft pack for public-facing Website lifecycle guides (**Download**, **Verify**, **Upgrade & Uninstall**) in English and Japanese (`3 topics × 2 languages = 6 documents`), bound to the verified clean repositories and CLI 1.0 contract.

## Scope & Clean Baselines (Live-Measured 2026-12-27)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `01b8be6266b5054ec5f5f695828309f8c1e22beb`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- Verified CLI 1.0 contract reference: `tools/registry-v1/README.md` (`74edabec2c13` in `catalog-clean-candidate@0d3ccb8b`)

## Duplicate Check (Verified Against Open PRs up to `#1324`)

Confirmed **no overlap** with any existing clean public-docs PR in `pgextwin/pgextwin-build-staging`:
- `#1291`: `packageInfo` copy (excluded)
- `#1312`: Part 1 — clean 2-repo README / Website top copy / Release Notes (EN/JA)
- `#1317`: Part 2 — clean 2-repo CONTRIBUTING / SECURITY / SUPPORT (EN/JA)
- `#1319`: Part 3 — Website Install / FAQ / Troubleshooting (EN/JA) — cross-referenced, not duplicated
- `#1321`: Part 4 — clean 2-repo CODE_OF_CONDUCT & Issue/PR templates (EN/JA)
- `#1322`: Part 5 — Website Privacy / Terms / Accessibility (EN/JA)
- `#1324`: Part 6 — clean 2-repo Changelog / Versioning / Deprecation Policy (EN/JA)
- `#1120` / `#1224`: Extensions list / Compatibility (excluded)
- `#1129`: Legacy frozen `095ebfc6` 296-slot internal lifecycle JSONL pack — referenced for boundary clarity only, not duplicated

## Included Drafts (6 Website Documents)

| # | Topic | Language | Draft Path |
|---|---|---|---|
| 1 | Download Guide | EN | `drafts/website/download-en.md` |
| 2 | Download Guide | JA | `drafts/website/download-ja.md` |
| 3 | Verify Guide | EN | `drafts/website/verify-en.md` |
| 4 | Verify Guide | JA | `drafts/website/verify-ja.md` |
| 5 | Upgrade & Uninstall Guide | EN | `drafts/website/upgrade-uninstall-en.md` |
| 6 | Upgrade & Uninstall Guide | JA | `drafts/website/upgrade-uninstall-ja.md` |

## Numerator & Phase B Impact

- **Public-facing Website docs ready on Muse apply**: `+6` (`Download` / `Verify` / `Upgrade & Uninstall` × EN/JA)
- **Phase B**: `0/2` maintained (`delta: 0`; advances to `2/2` only after G1 final confirmation)

## Governance & Offline Verification

- Draft PR only; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repository mutation, external/upstream submission, billing, or new gates/denominators.
- All undetermined URLs, release versions, SHA-256 digests, and contact addresses remain `null` in `website-download-verify-upgrade-manifest.json` and explicit `{{...}}` placeholders in drafts.
- Offline test suite: `python3 -m unittest docs/clean-website-download-verify-upgrade-pack-v1/test_clean_website_download_verify_upgrade_pack.py`
