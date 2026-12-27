# Clean Website SEO / Discoverability / Social Sharing Guides Direct-Input Pack v1 (Part 24)

This direct-input pack provides ready-to-apply EN/JA Website public documentation drafts for **SEO Metadata & Structured Data**, **Discoverability & Indexing**, and **Social Sharing & Open Graph** (3 topics × 2 languages = 6 documents).

## Scope & Duplicate Check

- **Part**: 24
- **Duplicate Check**: Checked open draft PRs on `pgextwin/pgextwin-build-staging` up to `#1347` and excluded packs (`#1120`, `#1224`, `#1291`, `#1307`, and Parts 1–23 `#1312`–`#1347`). No overlap found: `#1307` is the external 6-channel submission/site-apply snippet pack (`SEO 外部施策 0/6` maintained), whereas this Part 24 pack provides the 6 bilingual Website public documentation guides covering on-site metadata copy, structured data, `robots.txt`/`sitemap.xml` policies, and OGP/social sharing conventions.
- **Ready Count on Muse Apply**: 6 new public Website documents ready (`seo-metadata-structured-data`, `discoverability-indexing`, `social-sharing-ogp` × EN/JA).
- **Status Maintenance**: `SEO 外部施策 0/6`, `Phase B 0/2` (`delta: 0`). No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, external submission, or upstream submission is performed.

## Clean Repository Baselines (Measured 2026-12-27 JST)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `8ce2b5d943996cf4008f69a4dd7144426b5ef084`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`

## Pack Contents (9 Files)

- `README.md` (this index and apply/verification guide)
- `website-seo-discoverability-social-manifest.json` (structured manifest with `apply_plan` and `undetermined_placeholders`)
- `drafts/website/seo-metadata-structured-data-en.md`
- `drafts/website/seo-metadata-structured-data-ja.md`
- `drafts/website/discoverability-indexing-en.md`
- `drafts/website/discoverability-indexing-ja.md`
- `drafts/website/social-sharing-ogp-en.md`
- `drafts/website/social-sharing-ogp-ja.md`
- `test_clean_website_seo_discoverability_social_pack.py` (offline verification suite)

## Apply Procedure (Post-G1 / Muse Apply)

1. Resolve all `null` fields in `undetermined_placeholders` inside `website-seo-discoverability-social-manifest.json` using verified post-G1 Website URLs, OGP image URL, and CLI release version.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}` as mapped in `documents[].target_placement_placeholder`.
3. Replace all `{{UPPER_SNAKE_CASE}}` placeholders and align `<head>` snippets / `robots.txt` / `sitemap.xml` with `#1307` and `#1341` (Internationalization/Localization/Translation) at post-G1 release.
4. Verify rendered pages against the checklist below before publishing.

## Verification Procedure

Run the offline unit test suite from this pack directory:

```bash
python3 -m unittest test_clean_website_seo_discoverability_social_pack.py -v
```

Post-apply checks:
- Zero unresolved `{{...}}` tokens in rendered EN/JA pages.
- 1:1 heading parity between EN and JA drafts.
- CLI 1.0 contract (`list`, `download`, `verify`, `COMMAND --help`, `--version`) and non-invasive boundary remain intact, with zero fabricated URLs, counts, handles, or verification codes.
