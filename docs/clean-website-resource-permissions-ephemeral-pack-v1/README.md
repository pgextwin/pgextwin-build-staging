# Clean Website Resource Management / Windows Permissions / Container & Ephemeral Usage Guides Direct-Input Pack v1 (Part 30 — Theme Switched)

This direct-input pack provides ready-to-apply EN/JA Website public documentation drafts for **Resource Management & Storage Planning**, **Windows Permissions & Least-Privilege Execution**, and **Container, VM & Ephemeral Environment Usage** (3 topics × 2 languages = 6 documents).

## Duplicate Check & Theme Switch Rationale

- **Part**: 30
- **Original Requested Theme**: `Performance Tuning & Benchmarking / Resource Management & Limits / Observability & Metrics Export`
- **Duplicate Evidence Found**:
  - Open draft PR `#1335` (Part 13, `rehearsal/clean-website-performance-tuning-observability-pack-v1`) already contains `performance-en.md`, `performance-ja.md`, `tuning-en.md`, `tuning-ja.md`, `observability-en.md`, and `observability-ja.md` (direct overlap with `Performance Tuning` and `Observability`).
- **Switched Theme (Unstarted Public Docs)**: `Resource Management & Storage Planning` / `Windows Permissions & Least-Privilege Execution` / `Container, VM & Ephemeral Environment Usage` (retaining the unstarted `Resource Management` angle while replacing the two duplicate `#1335` slots with non-overlapping Windows operations guides; verified zero overlap against all open draft PRs up to `#1353` and all excluded packs).
- **Ready Count on Muse Apply**: 6 new public Website documents ready (`resource-management-storage`, `windows-permissions-least-privilege`, `container-vm-ephemeral-usage` × EN/JA).
- **Phase B Clean Cutover Status**: Remains `0/2` (`delta: 0`, post-G1 cutover target `2/2`). No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, external submission, or upstream submission is performed.

## Clean Repository Baselines (Measured 2026-12-27 JST)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `8ce2b5d943996cf4008f69a4dd7144426b5ef084`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`

## Pack Contents (9 Files)

- `README.md` (this index, duplicate-check rationale, and apply/verification guide)
- `website-resource-permissions-ephemeral-manifest.json` (structured manifest with `apply_plan` and `undetermined_placeholders`)
- `drafts/website/resource-management-storage-en.md`
- `drafts/website/resource-management-storage-ja.md`
- `drafts/website/windows-permissions-least-privilege-en.md`
- `drafts/website/windows-permissions-least-privilege-ja.md`
- `drafts/website/container-vm-ephemeral-usage-en.md`
- `drafts/website/container-vm-ephemeral-usage-ja.md`
- `test_clean_website_resource_permissions_ephemeral_pack.py` (offline verification suite)

## Apply Procedure (Post-G1 / Muse Apply)

1. Resolve all `null` fields in `undetermined_placeholders` inside `website-resource-permissions-ephemeral-manifest.json` using verified post-G1 Website paths and URLs.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}` as mapped in `documents[].target_placement_placeholder`.
3. Replace all placeholder tokens with resolved URLs and register the 3 pages in Website navigation alongside `#1335` (Performance/Tuning/Observability), `#1344` (Operations Runbook), `#1350` (CI/CD & Multi-Version PG), and `#1352` (Data Retention & Compliance).
4. Verify rendered pages against the checklist below before publishing.

## Verification Procedure

Run the offline unit test suite from this pack directory:

```bash
python3 -m unittest test_clean_website_resource_permissions_ephemeral_pack.py -v
```

Post-apply checks:
- Zero unresolved `{{...}}` tokens in rendered EN/JA pages.
- 1:1 heading parity between EN and JA drafts.
- CLI 1.0 contract (`list`, `download`, `verify`, `COMMAND --help`, `--version`) and non-invasive boundary remain intact.
