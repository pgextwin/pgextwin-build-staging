# Clean Website Usability & Information Architecture / Inclusive Design & Plain Language / Documentation Style & Brand Voice Guides Direct-Input Pack v1 (Part 25 — Theme Switched)

This direct-input pack provides ready-to-apply EN/JA Website public documentation drafts for **Usability & Information Architecture**, **Inclusive Design & Plain Language**, and **Documentation Style & Brand Voice** (3 topics × 2 languages = 6 documents).

## Duplicate Check & Theme Switch Rationale

- **Part**: 25
- **Original Requested Theme**: `Accessibility / Usability / Inclusive Design`
- **Duplicate Evidence Found**:
  - Open draft PR `#1322` (Part 5, `rehearsal/clean-website-privacy-terms-accessibility-pack-v1`) already contains `docs/clean-website-privacy-terms-accessibility-pack-v1/drafts/website/accessibility-en.md` and `accessibility-ja.md` (direct overlap with `Accessibility`).
- **Switched Theme (Unstarted Public Docs)**: `Usability & Information Architecture` / `Inclusive Design & Plain Language` / `Documentation Style & Brand Voice` (retaining the unstarted `Usability` and `Inclusive Design` topics while replacing the duplicate `Accessibility` slot with `Documentation Style & Brand Voice`, cross-linking to `#1322` for accessibility commitments; verified zero overlap against all open draft PRs up to `#1348` and excluded packs `#1120`, `#1224`, `#1291`).
- **Ready Count on Muse Apply**: 6 new public Website documents ready (`usability-navigation`, `inclusive-design-readability`, `documentation-style-voice` × EN/JA).
- **Phase B Clean Cutover Status**: Remains `0/2` (`delta: 0`). No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, external submission, or upstream submission is performed.

## Clean Repository Baselines (Measured 2026-12-27 JST)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `8ce2b5d943996cf4008f69a4dd7144426b5ef084`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`

## Pack Contents (9 Files)

- `README.md` (this index, duplicate-check rationale, and apply/verification guide)
- `website-usability-inclusive-style-manifest.json` (structured manifest with `apply_plan` and `undetermined_placeholders`)
- `drafts/website/usability-navigation-en.md`
- `drafts/website/usability-navigation-ja.md`
- `drafts/website/inclusive-design-readability-en.md`
- `drafts/website/inclusive-design-readability-ja.md`
- `drafts/website/documentation-style-voice-en.md`
- `drafts/website/documentation-style-voice-ja.md`
- `test_clean_website_usability_inclusive_style_pack.py` (offline verification suite)

## Apply Procedure (Post-G1 / Muse Apply)

1. Resolve all `null` fields in `undetermined_placeholders` inside `website-usability-inclusive-style-manifest.json` using verified post-G1 Website paths and URLs.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}` as mapped in `documents[].target_placement_placeholder`.
3. Replace all `{{UPPER_SNAKE_CASE}}` placeholders with the resolved URLs and register the 3 pages in Website navigation alongside `#1322` (Accessibility), `#1341` (Internationalization/Translation), and `#1348` (SEO/Discoverability).
4. Verify rendered pages against the checklist below before publishing.

## Verification Procedure

Run the offline unit test suite from this pack directory:

```bash
python3 -m unittest test_clean_website_usability_inclusive_style_pack.py -v
```

Post-apply checks:
- Zero unresolved `{{...}}` tokens in rendered EN/JA pages.
- 1:1 heading parity between EN and JA drafts.
- CLI 1.0 contract (`list`, `download`, `verify`, `COMMAND --help`, `--version`) and non-invasive boundary remain intact, with zero fabricated URLs or features.
