# Clean Website Public Docs Direct-Input Pack v1 (Part 47): BranchCache Staging Bandwidth / Case-Study & Testimonial Consent / Windows NTFS, ReFS & exFAT Staging Filesystem Guide

This rehearsal pack supplies six ready-to-apply EN/JA public website documentation drafts (three unstarted themes) for the clean Website candidate (`pgextwin/build-clean-candidate` / `pgextwin/catalog-clean-candidate`) without executing publication, formal inclusion, signing, merging, or workflow dispatch.

## Theme Switch Record (Duplicate Avoidance vs. Parts 1–46)

Two of the three proposed Part 47 themes were unstarted and adopted directly (strictly scoped to the verified CLI 1.0 contract); the third overlapped with existing draft PR packs (`#1312`–`#1370`) and was switched to an unstarted public documentation theme:

| Proposed Theme | Overlap Basis | Adopted Unstarted Theme | Draft Files |
| --- | --- | --- | --- |
| Windows Delivery Optimization & BranchCache Staging Bandwidth Guide | Unstarted (no overlap in `#1312`–`#1370`; scoped honestly to central staging + OS-level BranchCache) | Windows Delivery Optimization & BranchCache Staging Bandwidth Guide | `drafts/website/windows-branchcache-staging-bandwidth-en.md`, `drafts/website/windows-branchcache-staging-bandwidth-ja.md` |
| Extension Adoption Case-Study Interview & Testimonial Consent Guide | Unstarted (no overlap in `#1312`–`#1370`) | Extension Adoption Case-Study Interview & Testimonial Consent Guide | `drafts/website/case-study-testimonial-consent-en.md`, `drafts/website/case-study-testimonial-consent-ja.md` |
| Public FAQ Maintenance & Stale-Answer Retirement Workflow | Overlaps `#1319` (Install / FAQ / Troubleshooting) & `#1349` (Doc Style & Brand Voice) | Windows NTFS, ReFS & exFAT Staging Filesystem Guide | `drafts/website/windows-filesystem-ntfs-refs-staging-en.md`, `drafts/website/windows-filesystem-ntfs-refs-staging-ja.md` |

## Pack Contents (9 Files)

- `README.md` — Pack overview, duplicate-check switch table, and verification command.
- `website-branchcache-casestudy-fs-manifest.json` — Machine-readable manifest (`phase_b_status: "0/2"`, undetermined publication fields set to `null`).
- `drafts/website/windows-branchcache-staging-bandwidth-en.md` / `drafts/website/windows-branchcache-staging-bandwidth-ja.md`
- `drafts/website/case-study-testimonial-consent-en.md` / `drafts/website/case-study-testimonial-consent-ja.md`
- `drafts/website/windows-filesystem-ntfs-refs-staging-en.md` / `drafts/website/windows-filesystem-ntfs-refs-staging-ja.md`
- `test_clean_website_branchcache_casestudy_fs_pack.py` — Offline `unittest` verification suite (5 test cases).

## Verification

```bash
python3 -m unittest docs/clean-website-branchcache-casestudy-fs-pack-v1/test_clean_website_branchcache_casestudy_fs_pack.py -v
```

## Guardrails

- Grounded strictly in the verified CLI 1.0 contract (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`, feed format `pgextwin.catalog.feed/v1`).
- No invented URLs, email addresses, release dates, version numbers, hashes, or custom `PGEXTWIN_*` environment variables.
- Draft PR rehearsal only; Phase B remains `0/2`.
