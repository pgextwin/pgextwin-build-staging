# Clean Website Public Docs Direct-Input Pack v1 (Part 46): Windows Sandbox Clean-Room VM / Periodic Catalog Change Diffing / Windows BitLocker & EFS Encrypted Volume Staging

This rehearsal pack supplies six ready-to-apply EN/JA public website documentation drafts (three unstarted operational themes) for the clean Website candidate (`pgextwin/build-clean-candidate` / `pgextwin/catalog-clean-candidate`) without executing publication, formal inclusion, signing, merging, or workflow dispatch.

## Theme Switch Record (Duplicate Avoidance & CLI 1.0 Grounding vs. Parts 1–45)

All three originally proposed Part 46 themes overlapped with existing draft PR packs (`#1312`–`#1369`) or fell outside the verified CLI 1.0 contract and were switched to unstarted public documentation themes:

| Proposed Theme | Overlap / Contract Basis | Adopted Unstarted Theme | Draft Files |
| --- | --- | --- | --- |
| Windows Credential Manager & DPAPI Secret Handling Guide | Overlaps `#1345` (Config / Env Vars / Settings) & `#1367` (Zero-Registry No-Daemon Footprint); CLI 1.0 stores no credentials or DPAPI secrets | Windows Sandbox & Clean-Room VM Verification Guide | `drafts/website/windows-sandbox-cleanroom-vm-en.md`, `drafts/website/windows-sandbox-cleanroom-vm-ja.md` |
| PostgreSQL Extension Evaluation Scorecard for Procurement Guide | Overlaps `#1358` (Enterprise Procurement & Security Review Guide) | Periodic Catalog Change Diffing & Release Watch Workflow | `drafts/website/catalog-change-diffing-watch-en.md`, `drafts/website/catalog-change-diffing-watch-ja.md` |
| Community Translation Review & Glossary Governance Guide | Overlaps `#1341` (i18n / l10n / Translation), `#1328` (Glossary), & `#1338` (Governance / Community) | Windows BitLocker & EFS Encrypted Volume Staging Guide | `drafts/website/windows-encrypted-volume-staging-en.md`, `drafts/website/windows-encrypted-volume-staging-ja.md` |

## Pack Contents (9 Files)

- `README.md` — Pack overview, duplicate-check switch table, and verification command.
- `website-sandbox-diff-encvol-manifest.json` — Machine-readable manifest (`phase_b_status: "0/2"`, undetermined publication fields set to `null`).
- `drafts/website/windows-sandbox-cleanroom-vm-en.md` / `drafts/website/windows-sandbox-cleanroom-vm-ja.md`
- `drafts/website/catalog-change-diffing-watch-en.md` / `drafts/website/catalog-change-diffing-watch-ja.md`
- `drafts/website/windows-encrypted-volume-staging-en.md` / `drafts/website/windows-encrypted-volume-staging-ja.md`
- `test_clean_website_sandbox_diff_encvol_pack.py` — Offline `unittest` verification suite (5 test cases).

## Verification

```bash
python3 -m unittest docs/clean-website-sandbox-diff-encvol-pack-v1/test_clean_website_sandbox_diff_encvol_pack.py -v
```

## Guardrails

- Grounded strictly in the verified CLI 1.0 contract (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`, feed format `pgextwin.catalog.feed/v1`).
- No invented URLs, email addresses, release dates, version numbers, hashes, or custom `PGEXTWIN_*` environment variables.
- Draft PR rehearsal only; Phase B remains `0/2`.
