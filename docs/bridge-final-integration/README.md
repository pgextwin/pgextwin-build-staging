# Bridge Final Integration (1/1) and Candidate-Freeze Handoff

Staging draft only · no merge · no dispatch · no candidate/private push · no signing · `formalBindingCount = 0`.

## Scope and numerator judgment

- **Step 4 — `bridge最終統合実装`: `0/1 → 1/1` (COMPLETE — implementation + offline integration verification).**
- **Explicitly out of scope (held unchanged):**
  - `bridge実機dispatch供給`: `0/9` (live Windows dispatch after candidate HEAD freeze)
  - `bridge技術実閉包`: `0/28` (live run collection + edge review + Policy A)
  - `真ブロッカー実閉鎖`: `3/6` (`HOLD-IMPL-03` and `HOLD-LIVE-01` require live dispatch; `HOLD-OWN-01` is Step 5 owner decision)
  - `formal bridge closure`: `0/28`, `formal combination`: `0/296`, `owner final confirmation`: `0/1`

## What completes `bridge最終統合実装 1/1`

Every bridge implementation item is verified in place without modifying any existing validator or workflow:

1. **Already on `pgextwin/private-prep@candidate/final-296-v1` (`1717da22717ab975c63577262c63861d34a1b4c1`):**
   - `#926` sole bounded readback + separate package uploads in `.github/workflows/central-extension-attested.yml` and `.github/workflows/record16-extension-attested.yml` (byte-identical to staging `#930`/`#956`/`#965`).
   - `#850` observed preflight readback binding + `#929` `project_build_compare_stage` and `installedMemberCount` for all `BUILD_COMPARE` bridge producers in `single-slot-final.py` and private `invoke-final-private-diagnostic.ps1`.
   - `#847` `same-run-own-package-artifact.py` retention helper.
   - Private driver SHA-256 `2e820dc6de8758c474454fccb4abd72913fea3cec337fa00afd3c36d9b7d34c8` and 35/35 private Q3C pins preserved (distinct from public `#930` driver `d1522df813dbce6686108e2b351a3dbe6bc58f704c52b1e6fffa7cd1cfe2e243`).
2. **Stacked staging PR `#956` (`c4ebcc1b2d3d1bd3a93452ec390d0826e49ef019`, base `#930`):**
   - Original host WinFlex receipt (`db6ddfec...`, Run `51808551945` / artifact `17857825772`) archive and executable sizes/hashes bound across all 24 bridge operations (12 producer builds + 12 runtime witnesses, PG15–18).
   - Separate offline `#592` local-only preparation (`scripts/prepare-local-bridge-frame.py`) requiring `branch_prior_runs=0`, local SDK, and 6 independently bound receipt files.
3. **Stacked staging PR `#965` (`94aed1e35bb67453c1a2d1b17ea5355951a0b07c`, base `#956`):**
   - 12/12 producer direct diagnostic inputs and 24 scoped operation pins/worksheets (`docs/bridge-scoped-inputs/pins.json`).
   - Runtime evidence path fixes: `#598` own-package `installedMembers` projection (`observed_own_members`) in `record16-runtime.py`, `analyze-runtime.py`, `timeseries-runtime.py` while keeping full `#662` before/after maps, plus dedicated backend loaded-cron observation in `timeseries-runtime/probe.py`.
   - `test-bridge-first-inputs.py` roster expectation updated to 103 slots while preserving PG19 bridge rejection.
4. **This PR (base `#965`):**
   - Brings the `plpgsql_check` PG15–19 `1717da22` runtime witness lock update (`metadata/final-private-prep/plpgsql-http-runtime-fixed-inputs.json` + `scripts/final-private-prep/plpgsql-http-runtime-inputs.py`, `LOCK = a1fc443f5334ce9a6effdaa0032cb140dee11dd87bdf44a3dc38e67aa3d7cb9e`, 4 `http` slots preserved, `http|16` excluded) into the linear staging PR chain so zero unpushed local-only patches remain before candidate HEAD freeze.
   - Adds `docs/bridge-final-integration/manifest.json`, `scripts/verify-bridge-final-integration.py`, and `scripts/test-bridge-final-integration.py` to mechanically verify `bridge最終統合実装 1/1` and compute/verify the exact 8-file (7 `sourceFilesShared` + 1 metadata JSON) combined final-candidate freeze 296-slot `effective-recipes.json`.

## Next step handoff: `最終候補HEAD固定 0/1` (for Muse only)

All inputs required to freeze `pgextwin/private-prep@candidate/final-296-v1` in a **single commit** are ready and pinned in [manifest.json](manifest.json).

### Merge order and exact 8-file allowlist onto `1717da22717ab975c63577262c63861d34a1b4c1`

1. Keep `1717da22717ab975c63577262c63861d34a1b4c1` as base (`#847+#850+#926+#929` semantics already applied). **Do NOT overwrite** the 5 private originals from staging:
   - `metadata/final-private-prep/effective-recipes.json` (recompute locally in private)
   - `metadata/final-private-prep/notice-61-slot-manifest.json`
   - `metadata/final-private-prep/q3c-control-roster-candidate.json`
   - `build/scripts/invoke-final-private-diagnostic.ps1`
   - `scripts/final-private-prep/single-slot-final.py`
2. Apply the 6 bridge files from `#956` → `#965`:
   - `scripts/final-private-prep/prepare-seq1-dispatch.py`
   - `scripts/final-private-prep/record16-runtime.py`
   - `scripts/final-private-prep/analyze-runtime.py`
   - `scripts/final-private-prep/timeseries-runtime.py`
   - `scripts/final-private-prep/timeseries-runtime/probe.py`
   - `scripts/final-private-prep/test-bridge-first-inputs.py`
3. Apply the 2 witness-lock files from this PR:
   - `scripts/final-private-prep/plpgsql-http-runtime-inputs.py`
   - `metadata/final-private-prep/plpgsql-http-runtime-fixed-inputs.json`
4. Recompute `metadata/final-private-prep/effective-recipes.json` in private (expected 7-shared-file `common_candidate_files_sha256` = `43eada5572f3f4037ea263743fa50dcc267f22ccd224ea07ef3d2fa7942de7be`, `effective-recipes.json` SHA-256 = `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`).

### Offline verification commands

```sh
# 1. Standalone public staging check
python3 -B scripts/verify-bridge-final-integration.py verify-staging
python3 -B scripts/test-bridge-final-integration.py

# 2. Full private-base check + combined 296-slot recomputation + disposable scratch tree
python3 -B scripts/verify-bridge-final-integration.py verify-private \
  --private-base "$PRIVATE_1717DA22" \
  --private-out "$SCRATCH/combined-effective-recipes.json" \
  --materialize-scratch "$SCRATCH/combined-candidate"

# 3. Full test suite with private base (includes tamper rejection)
python3 -B scripts/test-bridge-final-integration.py --private-base "$PRIVATE_1717DA22"

# 4. Pre-push check directly on Muse's updated private candidate checkout
python3 -B scripts/verify-bridge-final-integration.py verify-combined-tree \
  --candidate-dir "$PRIVATE_CANDIDATE_CHECKOUT"
```

No private originals or generated private index are committed here. No existing validator, workflow, or `#956/#965` file is modified.
