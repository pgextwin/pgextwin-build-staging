# Clean Website Support Lifecycle & EOL / Catalog Origins & Categories / Signed Feed & Proofs Guides Direct-Input Pack v1 (Part 27 — Theme Switched)

This direct-input pack provides ready-to-apply EN/JA Website public documentation drafts for **Support Lifecycle & End-of-Life**, **Catalog Origins & Categories**, and **Signed Feed, Receipts & Proof Format** (3 topics × 2 languages = 6 documents).

## Duplicate Check & Theme Switch Rationale

- **Part**: 27
- **Original Requested Theme**: `Changelog & Versioning Policy / Deprecation Policy / Support Lifecycle & End-of-Life`
- **Duplicate Evidence Found**:
  - Open draft PR `#1324` (Part 6, `rehearsal/clean-2repo-changelog-versioning-deprecation-pack-v1`) already contains `CHANGELOG_en.md`, `CHANGELOG_ja.md`, `VERSIONING_en.md`, `VERSIONING_ja.md`, `DEPRECATION_en.md`, and `DEPRECATION_ja.md` (direct overlap with `Changelog & Versioning Policy` and `Deprecation Policy`).
- **Switched Theme (Unstarted Public Docs)**: `Support Lifecycle & End-of-Life` / `Catalog Origins & Categories` / `Signed Feed, Receipts & Proof Format` (retaining the unstarted `Support Lifecycle & End-of-Life` topic while replacing the two duplicate `#1324` slots with `Catalog Origins & Categories` and `Signed Feed, Receipts & Proof Format`; verified zero overlap against all open draft PRs up to `#1350` and all excluded packs).
- **Ready Count on Muse Apply**: 6 new public Website documents ready (`support-lifecycle-eol`, `catalog-origins-categories`, `signed-feed-receipts-proofs` × EN/JA), contributing to post-Muse-apply readiness while `Phase B` remains `0/2` (`delta: 0`).
- **Governance**: No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, external submission, or upstream submission is performed.

## Clean Repository Baselines (Measured 2026-12-27 JST)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `8ce2b5d943996cf4008f69a4dd7144426b5ef084`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`

## Pack Contents (9 Files)

- `README.md` (this index, duplicate-check rationale, and apply/verification guide)
- `website-lifecycle-origins-proofs-manifest.json` (structured manifest with `apply_plan` and `undetermined_placeholders`)
- `drafts/website/support-lifecycle-eol-en.md`
- `drafts/website/support-lifecycle-eol-ja.md`
- `drafts/website/catalog-origins-categories-en.md`
- `drafts/website/catalog-origins-categories-ja.md`
- `drafts/website/signed-feed-receipts-proofs-en.md`
- `drafts/website/signed-feed-receipts-proofs-ja.md`
- `test_clean_website_lifecycle_origins_proofs_pack.py` (offline verification suite)

## Apply Procedure (Post-G1 / Muse Apply)

1. Resolve all `null` fields in `undetermined_placeholders` inside `website-lifecycle-origins-proofs-manifest.json` using verified post-G1 Website paths and URLs.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}` as mapped in `documents[].target_placement_placeholder`.
3. Replace all placeholder tokens with resolved URLs and register the 3 pages in Website navigation alongside `#1324` (Changelog/Versioning/Deprecation), `#1345` (Settings Reference), `#1346` (Offline/Supply-Chain Audit), and `#1350` (Multi-Version PG Management).
4. Verify rendered pages against the checklist below before publishing.

## Verification Procedure

Run the offline unit test suite from this pack directory:

```bash
python3 -m unittest test_clean_website_lifecycle_origins_proofs_pack.py -v
```

Post-apply checks:
- Zero unresolved `{{...}}` tokens in rendered EN/JA pages.
- 1:1 heading parity between EN and JA drafts.
- CLI 1.0 contract (`list`, `download`, `verify`, `COMMAND --help`, `--version`) and non-invasive boundary remain intact, with zero fabricated dates, URLs, or hashes.
