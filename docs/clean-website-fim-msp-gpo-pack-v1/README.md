# Clean Website Public Docs Direct-Input Pack v1 (Part 44): Windows FIM Baseline / MSP Multi-Client Isolation / GPO-Restricted Workstation

This rehearsal pack supplies six ready-to-apply EN/JA public website documentation drafts (three unstarted operational themes) for the clean Website candidate (`pgextwin/build-clean-candidate` / `pgextwin/catalog-clean-candidate`) without executing publication, formal inclusion, signing, merging, or workflow dispatch.

## Theme Switch Record (Duplicate Avoidance vs. Parts 1–43)

All three originally proposed Part 44 themes overlapped with existing draft PR packs (`#1312`–`#1367`) and were switched to unstarted public documentation themes:

| Proposed Theme | Overlap Basis | Adopted Unstarted Theme | Draft Files |
| --- | --- | --- | --- |
| Accessibility Conformance Report (ACR / VPAT) Details | Overlaps `#1322` (`accessibility-en/ja.md`) & `#1349` (`inclusive-design-readability-en/ja.md`, `usability-navigation-en/ja.md`); formal VPAT/ACR certification is unconfirmed | Windows File Integrity Monitoring (FIM) & Baseline Change Guide | `drafts/website/windows-fim-baseline-guide-en.md`, `drafts/website/windows-fim-baseline-guide-ja.md` |
| Data Residency & Sovereignty FAQ | Overlaps `#1352` (`compliance-regulatory-mapping-en/ja.md`, `data-retention-privacy-ops-en/ja.md`) | MSP & Multi-Client Staging Isolation Guide | `drafts/website/msp-multi-tenant-staging-en.md`, `drafts/website/msp-multi-tenant-staging-ja.md` |
| Vendor Security Questionnaire Answer Pack | Overlaps `#1358` (`enterprise-procurement-review-en/ja.md`) & `#1346` (`supply-chain-audit-en/ja.md`) | GPO-Restricted Corporate Workstation Usage Guide | `drafts/website/windows-gpo-restricted-workstation-en.md`, `drafts/website/windows-gpo-restricted-workstation-ja.md` |

## Pack Contents (9 Files)

- `README.md` — Pack overview, duplicate-check switch table, and verification command.
- `website-fim-msp-gpo-manifest.json` — Machine-readable manifest (`phase_b_status: "0/2"`, undetermined publication fields set to `null`).
- `drafts/website/windows-fim-baseline-guide-en.md` / `drafts/website/windows-fim-baseline-guide-ja.md`
- `drafts/website/msp-multi-tenant-staging-en.md` / `drafts/website/msp-multi-tenant-staging-ja.md`
- `drafts/website/windows-gpo-restricted-workstation-en.md` / `drafts/website/windows-gpo-restricted-workstation-ja.md`
- `test_clean_website_fim_msp_gpo_pack.py` — Offline `unittest` verification suite (5 test cases).

## Verification

```bash
python3 -m unittest docs/clean-website-fim-msp-gpo-pack-v1/test_clean_website_fim_msp_gpo_pack.py -v
```

## Guardrails

- Grounded strictly in the verified CLI 1.0 contract (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`, feed format `pgextwin.catalog.feed/v1`).
- No invented URLs, email addresses, release dates, version numbers, certifications, hashes, or custom `PGEXTWIN_*` environment variables.
- Draft PR rehearsal only; Phase B remains `0/2`.
