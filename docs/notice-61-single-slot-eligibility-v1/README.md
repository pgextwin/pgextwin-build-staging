# NOTICE 61 Ordinary-Slot `build_compare` Eligibility (Draft Only — DO NOT MERGE)

**NO DISPATCH · OPEN DRAFT ONLY · NEVER MERGE · formalBindingCount = 0**

## Scope

Extends the `single-slot-final.py` / `seq1-same-run-intake.py` / `prepare-seq1-dispatch.py` eligibility boundary so the exact **61 reviewed NOTICE ordinary slots** from `pgextwin/pgextwin-build-staging` PR `#815` (`6d60d56d0a1049c262ad175a58ea599df2e3166e`, `supply-61.csv`) are dispatch-eligible in `build_compare` mode on `pgextwin/private-prep` (`candidate/final-296-v1`).

All existing guards remain intact:
- `github.run_attempt == 1` only (never rerun old attempts; enforced in workflow, `private-context.py`, `single-slot-final.py`, and `invoke-final-private-diagnostic.ps1`).
- Fresh genuine approval ticket and `sdk_preflight` capsule (`<= 900s`, bound to exact frame SHA-256 and approval SHA-256).
- Single private diagnostic concurrency group (`final-296-private-diagnostic`, `cancel-in-progress: false`) and `persist-credentials: false`.
- EDB SDK pinned GET only, fresh preflight (`active_or_queued_runs == 0`, `same_head_workflow_slot_prior_runs == 0`), disposable runner, originals deleted and never uploaded/redistributed.
- `formalBindingCount = 0` everywhere; no formal inclusion, publication, signing, or merge of staging draft PRs.
- All **180** remaining unreviewed ordinary slots in `otherSlots` continue to `HOLD` with `EXACT_ONE_REVIEWED_PRIORITY_SLOT`.
- `runtime_witness` mode is rejected for all 61 slots with `EXACT_NOTICE_61_BUILD_ONLY_MODE`.
- `build/scripts/invoke-final-private-diagnostic.ps1` and `metadata/final-private-prep/q3c-control-roster-candidate.json` are untouched (Q3C 35/35 control roster preserved).

## Machine-Readable Artifacts

- [`slots-61.json`](./slots-61.json) — exact 61 slot keys (`extension|PG`), count=61, 0 overlap with priority 45, Q3C 5, and `plpgsql_check` 5.
- [`dispatch-params-61.json`](./dispatch-params-61.json) — per-slot dispatch parameters (`slotInput` literal, `mode`, `allow_*` flags, `expected_envelope_receipts`, `expected_outputs`, `adapter_external_fetch_gate`, wave tier).
- [`../../metadata/final-private-prep/notice-61-slot-manifest.json`](../../metadata/final-private-prep/notice-61-slot-manifest.json) — locked runtime manifest consumed by `scripts/final-private-prep/notice-61-inputs.py` (exact SHA-256 verified at runtime).

## External Fetch Audit of the 61 Slots

| Tier / Wave | Slots | Extensions | Adapter External Fetch Gate | Dispatch Readiness After Candidate Apply |
|---|---:|---|---|---|
| Wave 0 (Canary) | 1 | `pgmq\|15` (`sql-only`, no adapter) | None | Ready immediately with fresh preflight + genuine approval |
| Wave 1 (Clean self-contained) | 45 | `pgmq\|16..19` (4), `pg_cron\|19` (1), `hypopg\|15..19` (5), `odbc_fdw\|15..19` (5), `pg_show_plans\|15..19` (5), `pg_squeeze\|15..19` (5), `pgq\|15..19` (5), `pldebugger\|15..19` (5), `set_user\|15..19` (5), `pglogical\|15..19` (5) | None (pinned Git source + pinned EDB SDK only) | Ready immediately with fresh preflight + genuine approval (**46/61 total -> private NOTICE pairs 22/83 to 68/83**) |
| Wave 2 (Meson/Ninja gated) | 10 | `orafce\|15..19` (5), `pg_stat_monitor\|15..19` (5) | Unmodified adapters run `pip install meson==1.8.3 ninja==1.11.1.4` | Eligibility wired + gated on `allow_pinned_meson_ninja_get=true` + exact wheel pins (`meson-1.8.3`, `ninja-1.11.1.4`), or #812-style offline wheel adapter port (**-> 78/83**) |
| Wave 3 (H3 FetchContent gated) | 5 | `h3\|15..19` (5) | Upstream `cmake/h3/CMakeLists.txt` runs `FetchContent` for `uber/h3` v4.2.0 (`SHA256 438db46fc2b388785d2a0d8e26aa5509739240a7b50b2510c416778d871a4e11`) | Eligibility wired + gated on `allow_pinned_h3_core_fetch_get=true` + exact H3 v4.2.0 SHA-256 pin, or offline `FETCHCONTENT_SOURCE_DIR` adapter wiring (**-> 83/83**) |

## Muse Adoption Steps (`pgextwin/private-prep`, `candidate/final-296-v1`)

### 1. Verify Current Private Candidate HEAD & Apply Delta
1. Verify current `pgextwin/private-prep` branch `candidate/final-296-v1` HEAD is `07f7a08036f0f6c2cbf5147c8069577a228eadae` (or confirm any newer commit does not conflict with the 4 modified files).
2. Apply only the exact 7 code/metadata files from this draft PR over `#812` to `candidate/final-296-v1` (keep staging draft PR open and unmerged):
   - `.github/workflows/single-slot-final.yml`
   - `metadata/final-private-prep/notice-61-slot-manifest.json`
   - `scripts/final-private-prep/notice-61-inputs.py`
   - `scripts/final-private-prep/seq1-same-run-intake.py`
   - `scripts/final-private-prep/single-slot-final.py`
   - `scripts/final-private-prep/prepare-seq1-dispatch.py`
   - `scripts/final-private-prep/test-notice-61-eligibility.py`
3. Verify byte-for-byte SHA-256 of all 7 files, update `sourceFilesShared` in `metadata/final-private-prep/effective-recipes.json` to include the new scripts/manifest, recompute `common_candidate_files_sha256` and all 296 `effective_recipe_sha256` entries against the new candidate HEAD `NEW_HEAD`.
4. Run offline tests locally on the private candidate worktree before any dispatch:
   - `python3 scripts/final-private-prep/test-notice-61-eligibility.py`
   - `python3 scripts/final-private-prep/test-seq1-same-run.py`
   - `python3 scripts/final-private-prep/test-first-five-same-run.py`
   - `python3 scripts/final-private-prep/test-q3c-same-run.py`
5. Record the pushed `NEW_HEAD` SHA-1 (40 lowercase hex).

### 2. One-Slot Canary First (`pgmq|15`)
Run **one single slot first** (`pgmq|15`, pure `sql-only`, zero compiler/adapter variables) to validate end-to-end private `notice-61` dispatch, artifact upload, and `actualNotice61DiagnosticObservation` readback:

1. Generate planned source reference:
   ```bash
   python3 scripts/final-private-prep/notice-61-inputs.py source-reference --slot 'pgmq|15' --out source.json
   ```
2. Build private frame with Muse's fresh live preflight (`<900s`), prior SDK static receipt (`sdk-15.json`), and isolation receipt (`pgport-readback.json`):
   ```bash
   python3 scripts/final-private-prep/prepare-seq1-dispatch.py frame \
     --slot 'pgmq|15' --expected-commit NEW_HEAD \
     --live-preflight fresh-live.json --source-reference source.json \
     --sdk-receipt sdk-15.json --isolation-receipt pgport-readback.json --out frame
   ```
3. Issue fresh genuine per-slot approval (`approval.json`, `<900s`, `attempt=1`, bound to `NEW_HEAD` and `privateFrameSha256`) using the exact `approval_required_fields` from `dispatch-params-61.json` (`allow_pinned_get=true`, `allow_pinned_source_get=true`, all `allow_pinned_*_artifact_get=false`, `allow_pinned_winflex_get=false`, `allow_pinned_curl_get=false`, `allow_pinned_plpgsql_tool_wheels_get=false`, `no_formal_actions=true`).
4. Pack dispatch JSON:
   ```bash
   python3 scripts/final-private-prep/prepare-seq1-dispatch.py pack \
     --slot 'pgmq|15' --expected-commit NEW_HEAD \
     --inputs frame --approval genuine.json --output dispatch.json
   ```
5. Muse dispatches canary:
   ```bash
   gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < dispatch.json
   ```
6. Verify Run attempt 1 succeeds, downloads `single-slot-final-<RUN_ID>-a1` containing exact pair `{readback.json, unsigned-inner.zip}`, confirms `formalBindingCount == 0`, `workspaceRemoved == true`, and `actualNotice61DiagnosticObservation.status == "MATCH_NOTICE_61_DECLARED_NOTICE_MEMBERS_DIAGNOSTIC_ONLY"`.

### 3. Batch Order for Remaining 60 Slots
Proceed strictly sequentially (respecting `concurrency.group: final-296-private-diagnostic`, `cancel-in-progress: false`) with fresh per-slot preflight and fresh genuine approval (`<900s`, `attempt=1`):

1. **Wave 1a (Fast SQL-only + already-proven adapter, 5 slots):** `pgmq|16..19` (4), `pg_cron|19` (1) -> validates compiled DLL path on an already-proven adapter (`pg_cron` 15..18 already passed).
2. **Wave 1b (Pure MSVC direct builds, 35 slots):** `hypopg|15..19`, `odbc_fdw|15..19`, `pg_show_plans|15..19`, `pg_squeeze|15..19`, `pgq|15..19`, `pldebugger|15..19`, `set_user|15..19` (ordered PG15 -> PG19 per extension).
3. **Wave 1c (Out-of-tree CMake + ClangCL, 5 slots):** `pglogical|15..19` -> completes all **46/61** clean self-contained slots (**private NOTICE pairs: 22/83 -> 68/83**).
4. **Wave 2 (Meson/Ninja gated, 10 slots):** `orafce|15..19`, `pg_stat_monitor|15..19` — after owner explicitly approves `allow_pinned_meson_ninja_get=true` (pinned `meson==1.8.3`, `ninja==1.11.1.4`) OR applies an `#812`-style offline wheel adapter patch (**68/83 -> 78/83**).
5. **Wave 3 (H3 FetchContent gated, 5 slots):** `h3|15..19` — after owner explicitly approves `allow_pinned_h3_core_fetch_get=true` (pinned `uber/h3` v4.2.0 SHA-256) OR applies offline `FETCHCONTENT_SOURCE_DIR` provisioning (**78/83 -> 83/83**).

### 4. How Results Feed the NOTICE Numerator
- Each completed slot produces one private `BUILD_COMPARE` artifact pair (`unsigned-inner.zip` + same-Run `readback.json`), advancing private `BUILD_COMPARE` NOTICE coverage from **22/83** up to **68/83** (Waves 0–1) and **83/83** (Waves 0–3).
- Feed the downloaded private `unsigned-inner.zip` + `readback.json` pairs into the unchanged `#601` / `#664` NOTICE comparison verifier (replacing the 61 historical staging ZIP stand-ins from `#815` with fresh private candidate `BUILD_COMPARE` evidence).
- **Important boundary:** Private `BUILD_COMPARE` pairs remain diagnostic-only (`formalBindingCount = 0`). Production NOTICE closure (**0/83 -> 83/83**) additionally requires final producer ZIPs with standard `PACKAGE-INFO.json` (`package.name`, `upstream.version`) + regenerated linked `.zip.sha256` and Syft SPDX sidecars passing `#664`, plus resolution of the 78 non-delta NOTICE slice differences documented in `#815`.
