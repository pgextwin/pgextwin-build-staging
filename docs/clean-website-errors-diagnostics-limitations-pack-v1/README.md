# Clean Website Error Messages & Diagnostics / Exit Status & JSON Output / Known Limitations Guides Direct-Input Pack v1 (Part 23 — Theme Switched)

This direct-input pack provides ready-to-apply EN/JA Website public documentation drafts for **Error Messages & Diagnostics**, **Exit Status & JSON Output**, and **Known Limitations & Platform Constraints** (3 topics × 2 languages = 6 documents).

## Duplicate Check & Theme Switch Rationale

- **Part**: 23
- **Original Requested Theme**: `Troubleshooting / FAQ / Error Messages`
- **Duplicate Evidence Found**:
  - Open draft PR `#1319` (Part 3, `rehearsal/clean-website-install-faq-troubleshooting-pack-v1`) already contains `docs/clean-website-install-faq-troubleshooting-pack-v1/drafts/website/faq-en.md`, `faq-ja.md`, `troubleshooting-en.md`, and `troubleshooting-ja.md` (direct overlap with `Troubleshooting` and `FAQ`).
- **Switched Theme (Unstarted Public Docs)**: `Error Messages & Diagnostics` / `Exit Status & JSON Output` / `Known Limitations & Platform Constraints` (retaining the unstarted `Error Messages` angle and pairing it with two non-overlapping diagnostic/constraint reference pages; verified zero overlap against all open draft PRs up to `#1346` and excluded packs `#1120`, `#1224`, `#1291`).
- **Ready Count on Muse Apply**: 6 new public Website documents ready (`error-messages-diagnostics`, `exit-status-json-output`, `known-limitations-constraints` × EN/JA).
- **Phase B Clean Cutover Status**: Remains `0/2` (`delta: 0`). No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, or upstream submission is performed.

## Clean Repository Baselines (Measured 2026-12-27 JST)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `8ce2b5d943996cf4008f69a4dd7144426b5ef084`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`

## Pack Contents (9 Files)

- `README.md` (this index, duplicate-check rationale, and apply/verification guide)
- `website-errors-diagnostics-limitations-manifest.json` (structured manifest with `apply_plan` and `undetermined_placeholders`)
- `drafts/website/error-messages-diagnostics-en.md`
- `drafts/website/error-messages-diagnostics-ja.md`
- `drafts/website/exit-status-json-output-en.md`
- `drafts/website/exit-status-json-output-ja.md`
- `drafts/website/known-limitations-constraints-en.md`
- `drafts/website/known-limitations-constraints-ja.md`
- `test_clean_website_errors_diagnostics_limitations_pack.py` (offline verification suite)

## Apply Procedure (Post-G1 / Muse Apply)

1. Resolve all `null` fields in `undetermined_placeholders` inside `website-errors-diagnostics-limitations-manifest.json` using verified post-G1 Website paths and URLs.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}` as mapped in `documents[].target_placement_placeholder`.
3. Replace all `{{UPPER_SNAKE_CASE}}` placeholders with the resolved URLs and register the 3 pages in Website navigation alongside `#1319` (Troubleshooting/FAQ), `#1331` (CLI Reference), `#1344` (Incident Response), and `#1346` (Supply-Chain Audit).
4. Verify rendered pages against the checklist below before publishing.

## Verification Procedure

Run the offline unit test suite from this pack directory:

```bash
python3 -m unittest test_clean_website_errors_diagnostics_limitations_pack.py -v
```

Post-apply checks:
- Zero unresolved `{{...}}` tokens in rendered EN/JA pages.
- 1:1 heading parity between EN and JA drafts.
- CLI 1.0 contract (`list`, `download`, `verify`, `COMMAND --help`, `--version`) and non-invasive boundary remain intact, with zero fabricated error codes or non-existent CLI commands.
