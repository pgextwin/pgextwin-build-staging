# `plpgsql_check|15` Direct Dispatch-Ready Input on `#930` (`candidate/final-296-v1`) — Draft Only

**NO DISPATCH · OPEN DRAFT ONLY · NEVER MERGE · formalBindingCount = 0**

## Scope & `#880` Cross-Check

Finalizes the minimal single slot **`plpgsql_check|15`** (1 of 5 `plpgsql_check` slots) as a direct dispatch-ready input anchored to **PR `#930`** (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, base `candidate/final-296-v1`).

- **Why not duplicate with `#880`**: `#880` (`ea34571c3f4ecb3c82eb1cb692f78d28a1a61da7`, base `main`) pinned pre-`#926`/`#929`/`#930` HEAD `3525b403` (`effective_recipe_sha256 = 4b02f693...`, `common_candidate_files_sha256 = fdb57111...`).
- **Bound to `#930`**: Recomputes `plpgsql_check|15` `effective_recipe_sha256 = 9d9c72bd1c081d5aa026b6ebdc444f2f59a4ed6e6e95c0bfbe62be645ca9ee5e` (`common_candidate_files_sha256 = 253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`), binds `#926`'s sole `readback.json` + separate `unsigned-inner.zip` upload (`central-extension-attested.yml` `c5dbf3c1...`), and binds `#929`'s `project_build_compare_stage` 12 `stage.*` fields (11 unconditional fields present; 12th `curlSourceReceiptSha256` omitted for non-`http` slot).

## Dispatch Target & Inputs (`plpgsql_check|15`)

- **Repository**: `pgextwin/private-prep`
- **Workflow**: `Private single-slot final diagnostic only` (`.github/workflows/single-slot-final.yml`, git blob `b21d1e412b2610c6b955525b10fd0386bb34e233`, raw SHA-256 `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`) → routes via `diagnostic` job to `.github/workflows/central-extension-attested.yml` (`c5dbf3c18e7f3bb66862b216b878dd3be5a3d5b627c27de29217f18c983a07dc`)
- **Ref**: `refs/heads/candidate/final-296-v1`
- **`workflow_dispatch` inputs**:
  - `expected_commit`: 40-char SHA of `pgextwin/private-prep` `candidate/final-296-v1` after `#930` sync (staging ref `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`)
  - `slot`: `plpgsql_check|15`
  - `mode`: `build_compare`
  - `allow_pinned_get`: `true`
  - `sdk_preflight`: fresh `<900s` capsule from `prepare-seq1-dispatch.py pack` (operator-supplied, never fabricated)
  - `private_input_envelope`: packed frame + genuine approval from `prepare-seq1-dispatch.py pack` (operator-supplied, never fabricated)
- **Pinned Source / SDK / Wheels**:
  - Upstream: `okbob/plpgsql_check` `v2.12.1` (`12c9e748218eac6c04a5dd57b4a6974826fbbf6d`)
  - SDK: `sdk:15` (`15.20`, `376090444` bytes, `21876` entries, SHA-256 `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911`)
  - Tool wheels (explicit approval required): `meson-1.8.3-py3-none-any.whl` (`ef02b806...`), `ninja-1.11.1.4-py3-none-win_amd64.whl` (`4617b3c1...`)

## Expected Receipt

- **Artifacts (`#926`)**: sole `readback.json` artifact + separate `unsigned-inner.zip` artifact (7 members: `LICENSE`, `PACKAGE-INFO.json`, `PACKAGE-INFO.txt`, `UPSTREAM-README.md`, `lib/plpgsql_check.dll`, `share/extension/plpgsql_check--2.12.sql`, `share/extension/plpgsql_check.control`)
- **Readback identity**: `schema = pgextwin.final-private-build-readback/v1`, `slot = plpgsql_check|15`, `mode = BUILD_COMPARE`, `scope = build-final-plpgsql-check-pg15-20-private-compare-v1`, `attempt = 1`, `formalBindingCount = 0`, `result.status = BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY`, `actualPlpgsqlCheckDiagnosticMetadataComparison.status = MATCH_PLPGSQL_DISPLAY_AND_FIXED_NOTICE_DIAGNOSTIC_ONLY`
- **`stage.*` projection (`#929`)**: `effectiveRecipeSha256 = 9d9c72bd1c081d5aa026b6ebdc444f2f59a4ed6e6e95c0bfbe62be645ca9ee5e` + all 11 unconditional `project_build_compare_stage` fields (`candidateSourceHead`, `extensionUpstreamCommit`, `sourceReceiptSha256`, `toolchainReceiptSha256`, `noticeInputRosterSha256`, `sdkIntakeReceiptSha256`, `reviewedWorkflowRawSha256`, `transportReceiptSha256`, `isolationPreflightSha256`, `winflexHostIntakeReceiptSha256`, `providerInputs`); `curlSourceReceiptSha256` omitted (`http`-only).
- **Cleanup**: `cleanupSafe = true`, `workspaceRemoved = true`, `driverWorkspaceRemoved = true`, `taskRemoved = true`, `egressRulesRemoved = true`, tool wheel originals deleted & never uploaded.

## Failure Triage

See `failureTriage` in [`plpgsql-check-pg15-dispatch-input.json`](./plpgsql-check-pg15-dispatch-input.json) for exact handling of `ACTUAL_CANDIDATE_RECIPE_IDENTITY`, `PLPGSQL_CHECK_EXACT_WHEEL_APPROVAL_REQUIRED`, `EXACT_EXISTING_651_COMPONENT_REVIEW`, `STALE_PREFLIGHT_OR_NON_ATTEMPT_1`, `EXACT_DIAGNOSTIC_OUTPUT_ROSTER_OR_STAGE_MISSING`, and `EXACT_EXISTING_PLPGSQL_CHECK_SOURCE_NOTICE_AND_SQL`.

## Offline Verification

```bash
python3 scripts/final-private-prep/test-plpgsql-check-pg15-candidate-930-ready.py
```
