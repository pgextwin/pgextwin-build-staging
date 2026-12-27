# Clean Website Public Docs Direct-Input Pack v1 (Part 45): Catalog JSON Automation / Windows Bastion & Jump-Host Staging / Conference Booth & Demo Station

This rehearsal pack supplies six ready-to-apply EN/JA public website documentation drafts (three unstarted operational themes) for the clean Website candidate (`pgextwin/build-clean-candidate` / `pgextwin/catalog-clean-candidate`) without executing publication, formal inclusion, signing, merging, or workflow dispatch.

## Theme Switch Record (Duplicate Avoidance vs. Parts 1–44)

Two of the three originally proposed Part 45 themes overlapped with existing draft PR packs (`#1312`–`#1368`) and were switched to unstarted public documentation themes; the third theme was unstarted and adopted directly:

| Proposed Theme | Overlap Basis | Adopted Unstarted Theme | Draft Files |
| --- | --- | --- | --- |
| Public Roadmap & Feature Request Triage Guide | Overlaps `#1338` (Roadmap / Governance / Community) & `#1365` (User Feedback & Pre-Release Testing) | Catalog JSON Output Automation & Parsing Guide (PowerShell & jq) | `drafts/website/catalog-json-automation-guide-en.md`, `drafts/website/catalog-json-automation-guide-ja.md` |
| Third-Party Integration Partner Onboarding Guide | Overlaps `#1353` (Extensibility / Custom Extension Packaging) & `#1332` (Migration / Interop / Deployment) | Windows Bastion & Jump-Host Staging Workflow Guide | `drafts/website/windows-bastion-jumphost-staging-en.md`, `drafts/website/windows-bastion-jumphost-staging-ja.md` |
| Conference Booth & Demo Station Operations Guide | Unstarted (no overlap in `#1312`–`#1368`) | Conference Booth & Demo Station Operations Guide | `drafts/website/conference-booth-demo-station-en.md`, `drafts/website/conference-booth-demo-station-ja.md` |

## Pack Contents (9 Files)

- `README.md` — Pack overview, duplicate-check switch table, and verification command.
- `website-json-bastion-demo-manifest.json` — Machine-readable manifest (`phase_b_status: "0/2"`, undetermined publication fields set to `null`).
- `drafts/website/catalog-json-automation-guide-en.md` / `drafts/website/catalog-json-automation-guide-ja.md`
- `drafts/website/windows-bastion-jumphost-staging-en.md` / `drafts/website/windows-bastion-jumphost-staging-ja.md`
- `drafts/website/conference-booth-demo-station-en.md` / `drafts/website/conference-booth-demo-station-ja.md`
- `test_clean_website_json_bastion_demo_pack.py` — Offline `unittest` verification suite (5 test cases).

## Verification

```bash
python3 -m unittest docs/clean-website-json-bastion-demo-pack-v1/test_clean_website_json_bastion_demo_pack.py -v
```

## Guardrails

- Grounded strictly in the verified CLI 1.0 contract (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`, feed format `pgextwin.catalog.feed/v1`).
- No invented URLs, email addresses, release dates, version numbers, undocumented JSON field names, or custom `PGEXTWIN_*` environment variables.
- Draft PR rehearsal only; Phase B remains `0/2`.
