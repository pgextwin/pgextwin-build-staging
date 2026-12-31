# External binary update prep: pg_trickle 0.111.0 / psqlodbc 18.00.0011

Staging-only preparation, moved from `pgextwin/catalog` draft PR #49 on
2026-12-30 (owner instruction: all preparation in staging; build/catalog only
for approved production reflection). The catalog draft PR is closed and its
branch deleted; this directory is the surviving preparation record.

- Source: `pgextwin/catalog` PR #49, base `92f318db042ca775dbe96aedeb34a23161073dba`,
  head `6f56ad2ae77223b5a4ccd7f162bbbec12656ffa8`.
- `catalog.patch` is the exact PR diff (5 files). To apply after owner
  approval, in a `pgextwin/catalog` checkout at the base (or rebased):
  `git apply catalog.patch`, then regenerate/validate per catalog tooling
  before opening the production PR.
- Do not merge this staging PR into staging main as a catalog change; it is a
  preparation record. Production reflection happens only after owner approval,
  as a fresh catalog PR.

## Verification allocation

- ChatGPT dot (sub-agent Astra): independent re-download/hash of the 3
  assets; ZIP/MSI internal re-inspection; recompute the psqlodbc
  MSI-embedded license hash; confirm no other catalog/site surfaces reference
  the old versions.
- Gemini app Task / agy (not dot): wording review of owner-facing approval
  summary.

## Original catalog PR #49 body

## Status

- Preparation only. Do not merge, publish, sign, or reflect to feed/grant/Pages before owner publication approval.
- Both routes: `approval.status = pending`, `reviewedBy/reviewedAt/reviewDigest = null`.
- `compile_feed` therefore blocks these routes (`preferred route is not approved; no fallback`), as intended.

## pg_trickle 0.110.0 -> 0.111.0 (PG18, external)

- Upstream: `trickle-labs/pg-trickle`, tag `v0.111.0`, tag object `a8d6d11b1050c4dc78e099cb72580eceb19b8e38`, commit `ec724ccff321db9487e401afcbbb2fe47c650443`, releaseId `497438230`, published `2026-12-25T15:10:07Z`.
- Asset: `pg_trickle-0.111.0-pg18-windows-amd64.zip`, assetId `941229724`, bytes `5745277`, SHA-256 `3280e5ae6fad75b7b7e0f958fae286882fe63cc93a393f4f22820987722eeb3a` (downloaded and re-hashed; matches GitHub digest).
- License: repo `LICENSE` at the new commit is byte-identical to 0.110.0 (`c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4`, Apache-2.0).
- ZIP inspection (not executed): 168 entries, `testzip` clean; `lib/pg_trickle.dll` (15,405,568 bytes, PE32+ x86-64, no Authenticode certificate table), `extension/pg_trickle.control` (`default_version = '0.111.0'`), 159 SQL files including `pg_trickle--0.111.0.sql` and `pg_trickle--0.110.0--0.111.0.sql`, bundled `LICENSE`, no `NOTICE` file, `release-candidate.json` present.

## psqlodbc 18.00.0010 -> 18.00.0011 (x64/x86 MSI, standalone)

- Upstream: `postgresql-interfaces/psqlodbc`, tag `REL-18_00_0011` (not the `-mimalloc` variant), tag object `7884cd4f6953fded1369c76f16f3188d27fc1d79`, commit `488f389eaad103eaeaecffdcb570e15771981485`, releaseId `500859128`, published `2026-12-28T12:41:22Z`.
- Assets (downloaded and re-hashed; match GitHub digests):
  - `psqlodbc_x64.msi`, assetId `958420505`, bytes `4718592`, SHA-256 `6eadf614c43edfebf7c77bbd10f1b7011792ebca2e06701b555bf43d9fe24096`
  - `psqlodbc_x86.msi`, assetId `958420170`, bytes `4177920`, SHA-256 `8bbf4c098444ccd550cdc0e9148da25e12b12510609e07404978f3d294fb2108`
- License: `license.txt` at the new commit is byte-identical to 18.00.0010 (`3892f5f0585c553b72d0d4942d5a75935d0e8b0dcd0f5caa000a6853d648c67b`, LGPL-2.0-or-later).
- MSI inspection (not executed/installed): OLE/CFB MSI, WiX 6.0.2.0, templates `x64;1033` / `Intel;1033`, version string `18.00.0011`, no `DigitalSignature` stream (`osslsigncode`: "MSI file has no signature" for both). Embedded CAB lists 22 files (x64).
- Evidence note: the two `license` refs pointing at the MSI files keep the 18.00.0010 hash `46877f59...` with URLs updated to the new assets; recomputing that embedded-license hash is a delegated verification item below. The `upstream` ref URL now uses the real tag `REL-18_00_0011` (previously `18.00.0010`, which is not a tag).

## Site

- `site/data/package-meta.json` dates updated (UTC release dates): pg_trickle `2026-12-25`, psqlodbc `2026-12-28`.
- `tools/site/build_site.py`: pending routes (`reviewedAt = null`) now render `Last reviewed: —` instead of `None`; approved routes are unchanged.
- Regenerated `site/en/index.html`, `site/ja/index.html` only.

## Local validation (validate.yml equivalent)

- `test_contract.py` 19 tests OK; `test_inventory_consistency.py` pass; `test_materialize_current_registry.py` 21 tests OK; `test_build_registry_candidate.py` 3 tests OK; `test_optional_parity_candidate.py` OK; `build_site.py --check` PASS (55 files); site-data counts PASS.
- Simulated approval (not committed): `compile_feed` passes with 369 items including the 3 updated slots, confirming the pending state is the only feed blocker.

## Delegated verification still required before approval

- ChatGPT dot (sub-agent Astra): independent re-download/hash of the 3 assets; ZIP/MSI internal re-inspection; recompute the psqlodbc MSI-embedded license hash `46877f59...`; confirm no other catalog/site surfaces reference the old versions.
- Gemini app Task / agy (not dot): wording review of this PR text and any owner-facing approval summary.
- Owner: publication approval (sets `reviewedBy/reviewedAt/reviewDigest`), then merge, signing, feed/grant, Pages, in that order.

