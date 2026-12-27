# Ordinary-180 Batch 1 (30 Slots) — Clean Build HEAD `f285ef1c` Bound Apply & Dispatch Direct Input (`0/180 -> 30/180` post-apply)

## Overview
This pack binds **Ordinary-180 Batch 1 (30 slots)** from `#1298` (`5d56caca370e743952c29bc771f4ea64f3e098b3`) directly to the live **`pgextwin/build-clean-candidate` `main` HEAD `f285ef1c57b9bc5035a545d015216cee22e2f301`** (repository ID `1512723678`, private) so Muse can verify HEAD pins and dispatch production immediately without recreating `#1298`.

### Numerator Projection (Zero Execution in This PR)
- **通常180正式採用**: `0/180` → **Museのclean適用・生産後 `30/180`（`+30`）**
- **正式結合生産（296枠）**: `5/296` → **Museのclean適用・生産後 `35/296`（`+30`）**
- **本PRでの実実行・dispatch**: `0/30`

## Live Clean Build HEAD `f285ef1c` Verification
- **Bound HEAD**: `f285ef1c57b9bc5035a545d015216cee22e2f301` (`Fetch pinned supply archives in the build workflow`, `2026-12-27T01:53:49Z`)
- **Workflow**: `.github/workflows/build-extension.yml` (`git_sha: bd4a209aacb70da64a1d562e90611fe57220ae86`, `sha256: 6467e28ae1f3292ddf3ada23140e232ce09346dff02387806c329e229af5bf99`)
- **PostgreSQL Matrix**: `metadata/postgresql.json` (`git_sha: 062ef4d2fea0e0641e89a36cfaa8ef438b66242d`, `sha256: 86b7e55aab4972ad69350144575e9e83b6b298208b3ae980ab3a7652c6055bc9`)
- **Code Patch Delta on `f285ef1c`**: **None required (`clean_patch_required: false`)** — all 6 Batch-1 extensions already have verified `extensions/<ext>/extension.json` and `extensions/<ext>/tests/test-contract.json` on `f285ef1c57b9bc5035a545d015216cee22e2f301` (`anon`, `credcheck`, `duckdb_fdw`, `index_advisor` match frozen `095ebfc6` bit-for-bit; `ip4r` `f3701e27d2d5...` and `pg_background` `88d11323bd36...` carry updated clean `f285ef1c` manifests pinned verbatim in `clean-f285ef1c-batch1-apply-manifest.json`).

## Target 30 Slots (6 Extensions × PG 15–19)

| Batch # | 296-Plan Ordinals | Extension | Upstream Ref | Target PG Majors | `f285ef1c` `extension.json` SHA-256 | `f285ef1c` `test-contract.json` SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| 1–5 | `46–50` | `anon` | `3.4.0` | PG15, PG16, PG17, PG18, PG19 | `911e9ca430d6...` (matches `095ebfc6`) | `20be4ba4b458...` |
| 6–10 | `51–55` | `credcheck` | `v6.0` | PG15, PG16, PG17, PG18, PG19 | `1fe9abe50516...` (matches `095ebfc6`) | `04995ff0b7bb...` |
| 11–15 | `56–60` | `duckdb_fdw` | `v2.0.2` | PG15, PG16, PG17, PG18, PG19 | `b641895f36e3...` (matches `095ebfc6`) | `3e00e9ef77d1...` |
| 16–20 | `71–75` | `index_advisor` | `v0.2.1` | PG15, PG16, PG17, PG18, PG19 | `ee757798165d...` (matches `095ebfc6`) | `c10997dd8c1e...` |
| 21–25 | `76–80` | `ip4r` | `2.4.3` | PG15, PG16, PG17, PG18, PG19 | `f3701e27d2d5...` (updated at `f285ef1c`) | `10df0a051436...` |
| 26–30 | `91–95` | `pg_background` | `v2.0.5` | PG15, PG16, PG17, PG18, PG19 | `88d11323bd36...` (updated at `f285ef1c`) | `c79e62953518...` |

## Muse Apply & Dispatch Procedure
1. **Preflight HEAD & Workflow Pin Check (read-only)**:
   ```bash
   bash docs/ordinary180-batch1-clean-f285ef1c-apply-input-v1/apply-and-dispatch-commands.sh
   ```
   Confirms `pgextwin/build-clean-candidate` `main` == `f285ef1c57b9bc5035a545d015216cee22e2f301` and prints the exact dispatch commands (dry-run by default; zero workflow dispatch).
2. **Dispatch Production (Muse's turn only)**:
   - Per-extension 5-major matrix (`6` dispatches = `30` slots):
     ```bash
     bash docs/ordinary180-batch1-clean-f285ef1c-apply-input-v1/apply-and-dispatch-commands.sh --execute
     ```
   - Or strict single-slot serial dispatch (`30` dispatches = `30` slots):
     ```bash
     bash docs/ordinary180-batch1-clean-f285ef1c-apply-input-v1/apply-and-dispatch-commands.sh --single-slot --execute
     ```
3. **Post-Run Verification**: Verify each run concludes `success` on `f285ef1c57b9bc5035a545d015216cee22e2f301`, passes `validate-test-contract.py` + `smoke-test.ps1` on Windows x64 PG 15–19, and records run artifacts before incrementing `0/180 -> 30/180` (`5/296 -> 35/296`).

## Governance
- Draft PR to `pgextwin/pgextwin-build-staging` (`base: main`) only.
- No new gates/denominators; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repo mutation, external/upstream submission, `#930` restart, or priority-12 re-run.
