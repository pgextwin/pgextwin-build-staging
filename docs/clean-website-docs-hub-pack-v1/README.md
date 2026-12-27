# Clean Website Public Docs Direct-Input Pack v1: Docs Hub (EN/JA) — Completing Required 68/68 Documents

This rehearsal pack supplies the final two required public website documents—**Docs Hub (EN)** and **Docs Hub (JA)**—completing the required 34-theme × EN/JA = 68-document public documentation denominator (`66/68 → 68/68`, numerator `+2`).

## Scope

- **Body drafts (2 files)**:
  - `drafts/website/docs-hub-en.md` — English Documentation Hub / Table of Contents for all 34 required themes.
  - `drafts/website/docs-hub-ja.md` — Japanese Documentation Hub / Table of Contents for all 34 required themes.
- **Minimal supporting files (3 files)**:
  - `README.md` — Pack overview and verification command.
  - `website-docs-hub-manifest.json` — Machine-readable 34-theme index (`required_docs_before: 66`, `required_docs_after: 68`, `phase_b_status: "0/2"`, undetermined publication metadata set to `null`).
  - `test_clean_website_docs_hub_pack.py` — Offline `unittest` verification suite (5 test cases).
- No additional free-theme drafts are included in this pack.

## Verification

```bash
python3 -m unittest docs/clean-website-docs-hub-pack-v1/test_clean_website_docs_hub_pack.py -v
```

## Guardrails

- Every linked/referenced theme filename matches an existing verified draft PR (`#1312`, `#1317`, `#1319`, `#1321`, `#1322`, `#1324`, `#1326`, `#1327`, `#1328`, `#1329`, `#1331`) or this Docs Hub pack.
- Undetermined publication URLs, release tags, dates, and slugs remain `null` in the manifest and `{{UPPER_SNAKE_CASE}}` placeholders in the drafts.
- Grounded strictly in the verified CLI 1.0 contract (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`, feed format `pgextwin.catalog.feed/v1`).
- Draft PR rehearsal only; no formal inclusion, publication, signing, merging, or workflow dispatch performed. Phase B remains `0/2`.
