# Clean Website PowerShell & Shell Integration / CI/CD Pipeline Integration / Multi-Version PostgreSQL Management Guides Direct-Input Pack v1 (Part 26 — Theme Switched)

This direct-input pack provides ready-to-apply EN/JA Website public documentation drafts for **PowerShell & Shell Integration**, **CI/CD Pipeline Integration**, and **Multi-Version PostgreSQL Management on Windows** (3 topics × 2 languages = 6 documents).

## Duplicate Check & Theme Switch Rationale

- **Part**: 26
- **Original Requested Theme**: `Support & Community Help / Reporting Issues & Feedback / Security Reporting & Disclosure Policy`
- **Duplicate Evidence Found**:
  - Open draft PR `#1317` (Part 2, `rehearsal/clean-2repo-contributing-security-support-pack-v1`) already contains `SECURITY.md`, `SECURITY_ja.md`, `SUPPORT.md`, and `SUPPORT_ja.md` for both clean repositories (direct overlap with `Support` and `Security Reporting & Disclosure Policy`).
  - Open draft PRs `#1321` (Part 4, Issue/PR templates) and `#1338` (Part 16, Roadmap/Governance/Community) also overlap with `Reporting Issues` and `Community`.
- **Switched Theme (Unstarted Public Docs)**: `PowerShell & Shell Integration` / `CI/CD Pipeline Integration` / `Multi-Version PostgreSQL Management on Windows` (verified zero overlap against all open draft PRs up to `#1349` and all excluded packs).
- **Ready Count on Muse Apply**: 6 new public Website documents ready (`powershell-shell-integration`, `cicd-pipeline-integration`, `multi-version-pg-management` × EN/JA).
- **Phase B Clean Cutover Status**: Remains `0/2` (`delta: 0`). No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, external submission, or upstream submission is performed.

## Clean Repository Baselines (Measured 2026-12-27 JST)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `8ce2b5d943996cf4008f69a4dd7144426b5ef084`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`

## Pack Contents (9 Files)

- `README.md` (this index, duplicate-check rationale, and apply/verification guide)
- `website-powershell-cicd-multiversion-manifest.json` (structured manifest with `apply_plan` and `undetermined_placeholders`)
- `drafts/website/powershell-shell-integration-en.md`
- `drafts/website/powershell-shell-integration-ja.md`
- `drafts/website/cicd-pipeline-integration-en.md`
- `drafts/website/cicd-pipeline-integration-ja.md`
- `drafts/website/multi-version-pg-management-en.md`
- `drafts/website/multi-version-pg-management-ja.md`
- `test_clean_website_powershell_cicd_multiversion_pack.py` (offline verification suite)

## Apply Procedure (Post-G1 / Muse Apply)

1. Resolve all `null` fields in `undetermined_placeholders` inside `website-powershell-cicd-multiversion-manifest.json` using verified post-G1 Website paths and URLs.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}` as mapped in `documents[].target_placement_placeholder`.
3. Replace all placeholder tokens with resolved URLs and register the 3 pages in Website navigation alongside `#1331` (CLI Reference), `#1344` (Operations/Maintenance), `#1345` (Configuration), `#1346` (Offline/Audit), and `#1347` (Exit Status/JSON Output).
4. Verify rendered pages against the checklist below before publishing.

## Verification Procedure

Run the offline unit test suite from this pack directory:

```bash
python3 -m unittest test_clean_website_powershell_cicd_multiversion_pack.py -v
```

Post-apply checks:
- Zero unresolved `{{...}}` tokens in rendered EN/JA pages.
- 1:1 heading parity between EN and JA drafts.
- CLI 1.0 contract (`list`, `download`, `verify`, `COMMAND --help`, `--version`) and non-invasive boundary remain intact.
