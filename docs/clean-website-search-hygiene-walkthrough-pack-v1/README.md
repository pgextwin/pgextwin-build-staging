# Clean Website Catalog Search / Staging Directory Hygiene / Release Verification Walkthrough Guides Direct-Input Pack v1 (Part 31 — Theme Switched)

This direct-input pack provides ready-to-apply EN/JA Website public documentation drafts for **Catalog Search & Filtering Recipes**, **Staging Directory Hygiene & Naming Rules**, and **Release Verification & Checksum Audit Walkthrough** (3 topics × 2 languages = 6 documents).

## Duplicate Check & Theme Switch Rationale

- **Part**: 31
- **Original Requested Theme**: `Backup & Restore Operations / Disaster Recovery & Business Continuity / High Availability & Failover`
- **Duplicate Evidence Found**:
  - Open draft PR `#1336` (Part 14, `rehearsal/clean-website-backup-recovery-ha-pack-v1`) already contains `backup-en.md`, `backup-ja.md`, `recovery-en.md`, `recovery-ja.md`, `high-availability-en.md`, and `high-availability-ja.md` (direct overlap across all three requested topics).
- **Switched Theme (Unstarted Public Docs)**: `Catalog Search & Filtering Recipes` / `Staging Directory Hygiene & Naming Rules` / `Release Verification & Checksum Audit Walkthrough` (verified zero overlap against all open draft PRs up to `#1354` and all excluded packs).
- **Ready Count on Muse Apply**: 6 new public Website documents ready (`catalog-search-filtering`, `staging-directory-hygiene`, `release-verification-walkthrough` × EN/JA).
- **Phase B Clean Cutover Status**: Remains `0/2` (`delta: 0`). No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, external submission, or upstream submission is performed.

## Clean Repository Baselines (Measured 2026-12-27 JST)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `8ce2b5d943996cf4008f69a4dd7144426b5ef084`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`

## Pack Contents (9 Files)

- `README.md` (this index, duplicate-check rationale, and apply/verification guide)
- `website-search-hygiene-walkthrough-manifest.json` (structured manifest with `apply_plan` and `undetermined_placeholders`)
- `drafts/website/catalog-search-filtering-en.md`
- `drafts/website/catalog-search-filtering-ja.md`
- `drafts/website/staging-directory-hygiene-en.md`
- `drafts/website/staging-directory-hygiene-ja.md`
- `drafts/website/release-verification-walkthrough-en.md`
- `drafts/website/release-verification-walkthrough-ja.md`
- `test_clean_website_search_hygiene_walkthrough_pack.py` (offline verification suite)

## Apply Procedure (Post-G1 / Muse Apply)

1. Resolve all `null` fields in `undetermined_placeholders` inside `website-search-hygiene-walkthrough-manifest.json` using verified post-G1 Website paths and URLs.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}` as mapped in `documents[].target_placement_placeholder`.
3. Replace all placeholder tokens with resolved URLs and register the 3 pages in Website navigation alongside `#1326` (Download/Verify), `#1346` (Supply-Chain Audit), `#1351` (Catalog Origins & Signed Feed), and `#1354` (Resource Management).
4. Verify rendered pages against the checklist below before publishing.

## Verification Procedure

Run the offline unit test suite from this pack directory:

```bash
python3 -m unittest test_clean_website_search_hygiene_walkthrough_pack.py -v
```

Post-apply checks:
- Zero unresolved `{{...}}` tokens in rendered EN/JA pages.
- 1:1 heading parity between EN and JA drafts.
- CLI 1.0 contract (`list`, `download`, `verify`, `COMMAND --help`, `--version`) and non-invasive boundary remain intact.
