# Clean Website Offline & Air-Gapped / Proxy & Networking / Supply-Chain & Audit Guides Direct-Input Pack v1 (Part 22 — Theme Switched)

This direct-input pack provides ready-to-apply EN/JA Website public documentation drafts for **Offline & Air-Gapped Usage**, **Proxy & Corporate Networking**, and **Supply-Chain & Audit Verification** (3 topics × 2 languages = 6 documents).

## Duplicate Check & Theme Switch Rationale

- **Part**: 22
- **Original Requested Theme**: `CLI Reference / Command Examples / Exit Codes`
- **Duplicate Evidence Found**:
  - Open draft PR `#1331` (Part 11, `rehearsal/clean-website-reference-api-cli-pack-v1`) already contains `docs/clean-website-reference-api-cli-pack-v1/drafts/website/cli-reference-en.md` and `cli-reference-ja.md` (direct overlap with `CLI Reference`).
  - Open draft PRs `#1327` (Part 8, `CLI Quick Reference`) and `#1329` (Part 10, `Use Cases / Examples / Recipes`) also partially overlap with `Command Examples`.
- **Switched Theme (Unstarted Public Docs)**: `Offline & Air-Gapped Usage` / `Proxy & Corporate Networking` / `Supply-Chain & Audit Verification` (verified zero overlap against all open draft PRs up to `#1345` and excluded packs `#1120`, `#1224`, `#1291`).
- **Ready Count on Muse Apply**: 6 new public Website documents ready (`offline-airgapped`, `proxy-networking`, `supply-chain-audit` × EN/JA).
- **Phase B Clean Cutover Status**: Remains `0/2` (`delta: 0`). No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, or upstream submission is performed.

## Clean Repository Baselines (Measured 2026-12-27 JST)

- `pgextwin/build-clean-candidate` (ID `1512723678`, `public`, `main`): `8ce2b5d943996cf4008f69a4dd7144426b5ef084`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private`, `main`): `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`

## Pack Contents (9 Files)

- `README.md` (this index, duplicate-check rationale, and apply/verification guide)
- `website-offline-network-audit-manifest.json` (structured manifest with `apply_plan` and `undetermined_placeholders`)
- `drafts/website/offline-airgapped-en.md`
- `drafts/website/offline-airgapped-ja.md`
- `drafts/website/proxy-networking-en.md`
- `drafts/website/proxy-networking-ja.md`
- `drafts/website/supply-chain-audit-en.md`
- `drafts/website/supply-chain-audit-ja.md`
- `test_clean_website_offline_network_audit_pack.py` (offline verification suite)

## Apply Procedure (Post-G1 / Muse Apply)

1. Resolve all `null` fields in `undetermined_placeholders` inside `website-offline-network-audit-manifest.json` using verified post-G1 Website paths and public endpoints.
2. Copy the 6 Markdown drafts from `drafts/website/` into `{{WEBSITE_EN_DOCS_DIR}}` and `{{WEBSITE_JA_DOCS_DIR}}` as mapped in `documents[].target_placement_placeholder`.
3. Replace all `{{UPPER_SNAKE_CASE}}` placeholders with the resolved URLs and register the 3 pages in Website navigation alongside `#1326` (Download/Verify), `#1340` (Licensing/Notices), `#1342` (Distribution Channels), `#1344` (Operations/Incident), and `#1345` (Configuration/Environment).
4. Verify rendered pages against the checklist below before publishing.

## Verification Procedure

Run the offline unit test suite from this pack directory:

```bash
python3 -m unittest test_clean_website_offline_network_audit_pack.py -v
```

Post-apply checks:
- Zero unresolved `{{...}}` tokens in rendered EN/JA pages.
- 1:1 heading parity between EN and JA drafts.
- CLI 1.0 contract (`list`, `download`, `verify`, `COMMAND --help`, `--version`) and non-invasive boundary remain intact, with zero fabricated proxy/offline flags or endpoints.
