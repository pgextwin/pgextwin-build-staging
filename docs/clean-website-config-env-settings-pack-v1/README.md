# Clean Website Configuration / Environment Variables / Settings Reference Guides Direct-Input Pack v1 (Part 21)

This direct-input pack provides ready-to-apply EN/JA Website public documentation drafts for **Configuration**, **Environment Variables**, and **Settings Reference** (3 topics × 2 languages = 6 documents).

## Scope & Duplicate Check

- **Part**: 21
- **Duplicate Check**: Checked open draft PRs on `pgextwin/pgextwin-build-staging` up to `#1344` and all previously excluded themes (`#1120`, `#1224`, `#1291`, `#1312`, `#1317`, `#1319`, `#1321`, `#1322`, `#1324`, `#1326`, `#1327`, `#1328`, `#1329`, `#1331`, `#1332`, `#1335`, `#1336`, `#1337`, `#1338`, `#1340`, `#1341`, `#1342`, `#1344`). No overlap found.
- **Ready Count on Muse Apply**: 6 new public Website documents ready (`configuration`, `environment-variables`, `settings-reference` × EN/JA).
- **Phase B Clean Cutover Status**: Remains `0/2` (`delta: 0`). No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, or upstream submission is performed.

## Clean Repository Baselines (Measured 2026-12-27 JST)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `8ce2b5d943996cf4008f69a4dd7144426b5ef084`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`

## Pack Contents (9 Files)

- `README.md` (this index and apply/verification guide)
- `website-config-env-settings-manifest.json` (structured manifest with `apply_plan` and `undetermined_placeholders`)
- `drafts/website/configuration-en.md`
- `drafts/website/configuration-ja.md`
- `drafts/website/environment-variables-en.md`
- `drafts/website/environment-variables-ja.md`
- `drafts/website/settings-reference-en.md`
- `drafts/website/settings-reference-ja.md`
- `test_clean_website_config_env_settings_pack.py` (offline verification suite)

## Apply Procedure (Post-G1 / Muse Apply)

1. Resolve all `null` fields in `undetermined_placeholders` inside `website-config-env-settings-manifest.json` using verified post-G1 Website paths and URLs.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}` as mapped in `documents[].target_placement_placeholder`.
3. Replace all `{{UPPER_SNAKE_CASE}}` placeholders with the resolved URLs and register the 3 pages in Website navigation alongside `#1326` (Download/Verify), `#1331` (Reference/API/CLI), and `#1344` (Operations Runbook/Incident Response/Maintenance).
4. Verify rendered pages against the checklist below before publishing.

## Verification Procedure

Run the offline unit test suite from this pack directory:

```bash
python3 -m unittest test_clean_website_config_env_settings_pack.py -v
```

Post-apply checks:
- Zero unresolved `{{...}}` tokens in rendered EN/JA pages.
- 1:1 heading parity between EN and JA drafts.
- CLI 1.0 contract (`list`, `download`, `verify`, `COMMAND --help`, `--version`) and non-invasive boundary remain intact, with zero fabricated environment variables or config files.
