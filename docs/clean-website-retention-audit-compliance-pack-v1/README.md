# Clean Website Data Retention & Privacy Operations / Audit Logging & Evidence / Compliance & Regulatory Mapping Guides Direct-Input Pack v1 (Part 28)

This direct-input pack provides ready-to-apply EN/JA Website public documentation drafts for **Data Retention & Privacy Operations**, **Audit Logging & Evidence**, and **Compliance & Regulatory Mapping** (3 topics × 2 languages = 6 documents).

## Scope & Duplicate Check

- **Part**: 28
- **Duplicate Check**: Checked open draft PRs on `pgextwin/pgextwin-build-staging` up to `#1351` and all previously excluded packs (`#1120`, `#1224`, `#1291`, `#1307`, `#1308`, `#1309`, and Parts 1–27 `#1312`–`#1351`). No overlap found (`#1322` covers the static Privacy Policy/Terms/Accessibility statements, whereas Part 28 covers operational retention/disposal, organizational audit logging/evidence handling, and non-legal compliance control mapping).
- **Ready Count on Muse Apply**: 6 new public Website documents ready (`data-retention-privacy-ops`, `audit-logging-evidence`, `compliance-regulatory-mapping` × EN/JA).
- **Phase B Clean Cutover Status**: Remains `0/2` (`delta: 0`). No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, external submission, or upstream submission is performed.

## Clean Repository Baselines (Measured 2026-12-27 JST)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `8ce2b5d943996cf4008f69a4dd7144426b5ef084`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`

## Pack Contents (9 Files)

- `README.md` (this index and apply/verification guide)
- `website-retention-audit-compliance-manifest.json` (structured manifest with `apply_plan` and `undetermined_placeholders`)
- `drafts/website/data-retention-privacy-ops-en.md`
- `drafts/website/data-retention-privacy-ops-ja.md`
- `drafts/website/audit-logging-evidence-en.md`
- `drafts/website/audit-logging-evidence-ja.md`
- `drafts/website/compliance-regulatory-mapping-en.md`
- `drafts/website/compliance-regulatory-mapping-ja.md`
- `test_clean_website_retention_audit_compliance_pack.py` (offline verification suite)

## Apply Procedure (Post-G1 / Muse Apply)

1. Resolve all `null` fields in `undetermined_placeholders` inside `website-retention-audit-compliance-manifest.json` using verified post-G1 Website paths and URLs.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}` as mapped in `documents[].target_placement_placeholder`.
3. Replace all placeholder tokens with resolved URLs and register the 3 pages in Website navigation alongside `#1322` (Privacy Policy), `#1340` (Licensing), `#1346` (Supply-Chain Audit), and `#1351` (Signed Feed & Proofs).
4. Verify rendered pages against the checklist below before publishing.

## Verification Procedure

Run the offline unit test suite from this pack directory:

```bash
python3 -m unittest test_clean_website_retention_audit_compliance_pack.py -v
```

Post-apply checks:
- Zero unresolved `{{...}}` tokens in rendered EN/JA pages.
- 1:1 heading parity between EN and JA drafts.
- CLI 1.0 contract (`list`, `download`, `verify`, `COMMAND --help`, `--version`) and non-invasive boundary remain intact, with zero fabricated retention schedules, certifications, or legal claims.
