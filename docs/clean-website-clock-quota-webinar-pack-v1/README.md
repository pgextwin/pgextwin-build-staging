# Clean Website Public Docs Direct-Input Pack v1 (Part 48): Windows System Clock & NTP / Disk Quota & Partial-Run Recovery / Community Office Hours & Webinar Runbook

This rehearsal pack supplies six ready-to-apply EN/JA public website documentation drafts (three unstarted operational themes) for the clean Website candidate (`pgextwin/build-clean-candidate` / `pgextwin/catalog-clean-candidate`) without executing publication, formal inclusion, signing, merging, or workflow dispatch.

## Theme Switch Record (Duplicate Avoidance vs. Parts 1–47)

Two of the three proposed Part 48 themes overlapped with existing draft PR packs (`#1312`–`#1372`) and were switched to unstarted public documentation themes; the third theme was unstarted and adopted directly:

| Proposed Theme | Overlap Basis | Adopted Unstarted Theme | Draft Files |
| --- | --- | --- | --- |
| Windows Print Spooler & Print-to-PDF Staging Notes | Overlaps `#1367` (Print-Friendly & Offline PDF Docs Usage) | Windows System Clock, NTP Drift & TLS Verification Guide | `drafts/website/windows-clock-ntp-tls-verification-en.md`, `drafts/website/windows-clock-ntp-tls-verification-ja.md` |
| Extension Evaluation Scorecard & Weighted Decision Matrix | Overlaps `#1358` (Enterprise Procurement & Security Review Guide) | Windows Disk Quota, Low-Space & Partial-Run Recovery Guide | `drafts/website/windows-disk-quota-low-space-recovery-en.md`, `drafts/website/windows-disk-quota-low-space-recovery-ja.md` |
| Community Office Hours & Webinar Runbook | Unstarted (no overlap in `#1312`–`#1372`) | Community Office Hours & Webinar Runbook | `drafts/website/community-office-hours-webinar-runbook-en.md`, `drafts/website/community-office-hours-webinar-runbook-ja.md` |

## Pack Contents (9 Files)

- `README.md` — Pack overview, duplicate-check switch table, and verification command.
- `website-clock-quota-webinar-manifest.json` — Machine-readable manifest (`phase_b_status: "0/2"`, undetermined publication fields set to `null`).
- `drafts/website/windows-clock-ntp-tls-verification-en.md` / `drafts/website/windows-clock-ntp-tls-verification-ja.md`
- `drafts/website/windows-disk-quota-low-space-recovery-en.md` / `drafts/website/windows-disk-quota-low-space-recovery-ja.md`
- `drafts/website/community-office-hours-webinar-runbook-en.md` / `drafts/website/community-office-hours-webinar-runbook-ja.md`
- `test_clean_website_clock_quota_webinar_pack.py` — Offline `unittest` verification suite (5 test cases).

## Verification

```bash
python3 -m unittest docs/clean-website-clock-quota-webinar-pack-v1/test_clean_website_clock_quota_webinar_pack.py -v
```

## Guardrails

- Grounded strictly in the verified CLI 1.0 contract (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`, feed format `pgextwin.catalog.feed/v1`).
- No invented URLs, email addresses, release dates, version numbers, hashes, or custom `PGEXTWIN_*` environment variables.
- Draft PR rehearsal only; Phase B remains `0/2`.
