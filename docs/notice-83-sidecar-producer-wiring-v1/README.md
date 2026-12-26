# NOTICE-83 Standard `PACKAGE-INFO.json` Producer Wiring & Batched Sidecar Pipeline

**Draft preparation only · NO DISPATCH · DO NOT MERGE · `formalBindingCount = 0`**

## Summary

Resolves the producer-side metadata gap tracked in `#815`, `#821` (`notice-83-standard-package-info-and-spdx-sidecars`, blocking `HOLD-DATA-02`/`HOLD-IMPL-03`), and `#822` (`SUP-SPDX22-1`) across all **83 NOTICE-priority slots (17 extensions, PG 15–19)** without modifying or weakening `#664` (`scripts/verify-notice-final-closure.py`) or `scripts/validate-sbom.py`.

### Root Cause
`pgextwin/private-prep` (`candidate/final-296-v1`, verified live at `4dae85aa636583999014a3821fd9c487fb8fb0c6`) emits diagnostic `PACKAGE-INFO.json` in `build/scripts/invoke-final-private-diagnostic.ps1` (lines 235–239) with `schema = "pgextwin.unsigned-diagnostic-package/v1"` and top-level `extension` / `upstreamCommit`, omitting standard `package.{name,platform,architecture}` and `upstream.{repository,ref,version,commit}` objects. Because unchanged `#664` `verify_checksum_and_spdx` and `scripts/validate-sbom.py` both read `package.name`, `package.platform`, `package.architecture`, `postgresql.major`, `upstream.version` (string), and `upstream.commit` directly from embedded `PACKAGE-INFO.json`, diagnostic sidecars scored **0/22** `#664`-accepted despite **22/22** `.zip.sha256` and **22/22** Syft 1.54.1 root SHA-256 matches.

### What This PR Delivers
1. **Producer wiring installer** ([`scripts/notice-sidecar/install_producer.py`](../../scripts/notice-sidecar/install_producer.py)) — fail-closed, idempotent installer targeting `pgextwin/private-prep` (`candidate/final-296-v1`, verified against `4dae85aa636583999014a3821fd9c487fb8fb0c6`):
   - Wires standard `package = {name, platform: "windows", architecture: "x64"}` and `upstream = {repository, ref, version, commit}` (resolved from existing `$tokens` / `resolve-matrix.ps1`, supporting per-PG versions such as `pg_hint_plan` 1.7.2/1.8.1/1.9.0 and string-typed versions such as `pldebugger` `"1.11"`) into `build/scripts/invoke-final-private-diagnostic.ps1` while preserving every diagnostic field (`schema`, `extension`, `upstreamCommit`, `postgresql`, `candidateHead`, `formalBindingCount = 0`, `runtimeExecuted = false`).
   - Updates exact diagnostic metadata assertions in `scripts/final-private-prep/notice-61-inputs.py`, `scripts/final-private-prep/test-notice-61-eligibility.py`, `scripts/final-private-prep/plpgsql-check-inputs.py`, and `scripts/final-private-prep/test-plpgsql-check-inputs.py`.
   - Syncs `metadata/final-private-prep/q3c-control-roster-candidate.json` (`35/35` hashes) and deterministically recomputes `metadata/final-private-prep/effective-recipes.json` (`common_candidate_files_sha256` and all `296/296` `effective_recipe_sha256` entries, `formalBindingCount = 0`).
   - **Zero file overlap** with PR `#824` (`scripts/slot-waves/install.py`); both single-slot (`single-slot-final.yml`) and wave (`batch-slot-final.yml`) paths invoke the same `invoke-final-private-diagnostic.ps1`.
   - **Zero new network GETs** and **zero changes** to the `{readback.json, unsigned-inner.zip}` artifact contract.
2. **83-slot extension-batched input lock** ([`scripts/notice-sidecar/notice-83-standard-package-info-inputs.json`](../../scripts/notice-sidecar/notice-83-standard-package-info-inputs.json)) — covers all **83/83** NOTICE slots across **17 extensions** (`22` existing `#810` private pairs + `61` incoming `#815`/`#817` slots), cross-verified against `4dae85aa`, `#601` `input-lock.json`, and `build/metadata/postgresql.json`.
3. **Batched sidecar CLI** ([`scripts/notice-sidecar/notice_sidecar.py`](../../scripts/notice-sidecar/notice_sidecar.py)) — generates `.zip.sha256` + pinned Syft `1.54.1` SPDX 2.3 `.spdx.json` sidecars batched by extension across all PG versions (`plan`, `generate`, `validate`, `simulate-producer`), validates against unchanged `#664` and `validate-sbom.py`, and extracts verified `{readback.json, unsigned-inner.zip}` private artifacts without mutating input ZIPs.
4. **Offline tests & verification record** ([`scripts/notice-sidecar/test_notice_sidecar.py`](../../scripts/notice-sidecar/test_notice_sidecar.py), [`verification-22-and-83.json`](verification-22-and-83.json)).

---

## Local Verification Results (Zero Dispatch · Zero Validator Changes)

| Verification Scope | Slots | `.zip.sha256` | Syft `1.54.1` Root SHA | Unchanged `validate-sbom.py` | Unchanged `#664` Sidecar (`verify_checksum_and_spdx`) | Unchanged `#664` Delta | Unchanged `#664` Full Component | Formal Closure |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Unmodified `#810` private 22 ZIPs + regenerated sidecars | 22 | **22/22** | **22/22** | **0/22** | **0/22** | **22/22** (55/55) | **0/22** | 0/83 |
| Producer-wired local proof on existing 22 (`LOCAL_PRODUCER_WIRE_PROOF_ONLY`) | 22 | **22/22** | **22/22** | **22/22** | **22/22** | **22/22** (55/55) | **0/22**\* | 0/83 |
| Offline patched-producer proof on incoming 61 (`notice-61-inputs.py` + Syft `1.54.1`) | 61 | **61/61** | **61/61** | **61/61** | **61/61** | **61/61** | N/A (synthetic) | 0/83 |
| Historical `#815` staging 61 ZIPs + producer sidecars | 61 | **61/61** | **61/61** | **61/61** | **61/61** | **61/61** (108/108) | **5/61** (`pldebugger\|15..19`) | 0/83 |
| Combined 83 (`22` producer-wired local proof + `61` staging) under full `#664` `--mode final-closure` | 83 | **83/83** | **83/83** | **83/83** | **83/83** | **83/83** (163/163) | **5/83**\* (`HOLD_FINAL_NOTICE_COMPONENTS_INCOMPLETE`) | 0/83 |

\* **Honest distinction on `#664` `unchangedByteProof`:** Fixing `PACKAGE-INFO.json` and regenerating sidecars moves `#664` sidecar acceptance (`verify_checksum_and_spdx`) and `validate-sbom.py` from **`0/22 → 22/22`** (and **`83/83`** across all NOTICE slots). Full `#664` `finalNoticeComponentMatched` remains **`0/22`** on the 22 private pairs (`5/83` combined) solely because of non-delta README byte differences against retained release ZIPs (`22/22` `UPSTREAM-README.md` CRLF-vs-LF and `15/22` `PGEXTWIN-README.md` template updates; `56/61` on staging). Per `#664`'s contract, `#664` is intentionally left unmodified.

### Automated Test Counts
- `scripts/notice-sidecar/test_notice_sidecar.py`: **10/10 PASS**
- Disposable `4dae85aa` candidate checkout after `install_producer.py --apply`:
  - `install_producer.py --check` before/after (idempotence + `296/296` recipe recomputation): **PASS**
  - `test-notice-61-eligibility.py`: **379/379 PASS** (`61/61` positive, `315` negative, `3` guards, `180/180` unreviewed HOLD, `61/61` runtime rejected) + legacy-metadata negative rejection verified
  - `test-seq1-same-run.py`: **15/15 PASS**
  - `test-first-five-same-run.py`: **57/57 PASS** (`28 + 29`)
  - `test-q3c-same-run.py`: **15/15 PASS** (`5/5` slots + `10/10` negatives; synced 35-file control roster)
  - `test-driver-failure-observation.py`: **13/13 PASS**
  - `test-owned-workspace-cleanup.py`: **13/13 PASS**
  - Static Python AST + JSON + `git diff --check`: **PASS**

---

## Live Candidate Baseline Observed (`2026-12-26 UTC`)

- `pgextwin/private-prep` branch `candidate/final-296-v1` HEAD: `4dae85aa636583999014a3821fd9c487fb8fb0c6`
- At verification time, `29` `single-slot-final.yml` runs had already succeeded on `4dae85aa` (`pgmq`, `pg_cron|19`, `hypopg`, `odbc_fdw`, `pg_show_plans`, etc.), all emitting the pre-patch `PACKAGE-INFO.json` without `package` / `upstream`.
- Applying `install_producer.py` on `candidate/final-296-v1` ensures every subsequent single-slot or `#824` wave run emits `#664`-compatible standard `PACKAGE-INFO.json` natively.

---

## Muse Adoption Steps (Existing 22 + Incoming 61 Batched by Extension)

1. **Apply producer wiring to `pgextwin/private-prep` (`candidate/final-296-v1`):**
   ```sh
   python3 -B scripts/notice-sidecar/install_producer.py /path/to/private-prep --check
   python3 -B scripts/notice-sidecar/install_producer.py /path/to/private-prep --apply
   python3 -B scripts/notice-sidecar/install_producer.py /path/to/private-prep --check  # confirms ALREADY_APPLIED
   ```
   (If PR `#824` `scripts/slot-waves/install.py` was applied first, pass `--allow-drifted-base` only if `effective-recipes.json` already includes the 4 `#824` files, or apply `install_producer.py` first and then `install.py` + recompute `effective-recipes.json`.)
   Run candidate offline tests (`test-notice-61-eligibility.py`, `test-q3c-same-run.py`, `test-seq1-same-run.py`, `test-first-five-same-run.py`), commit and push `NEW_HEAD` to `candidate/final-296-v1` (never merge to `main`; keep this staging PR OPEN draft).

2. **Collect genuine producer-wired private pairs (batched by extension, all PG versions together via `#824` `batch-slot-final.yml` or `single-slot-final.yml` on `NEW_HEAD`):**
   - **Existing 22 slots (5 extension batches, re-run on `NEW_HEAD` to obtain unmodified run ZIPs carrying standard `PACKAGE-INFO.json`):**
     - `http` (PG 15–19), `pg_cron` (PG 15–19 — covers both existing PG 15–18 and incoming PG 19 in one batch!), `pg_hint_plan` (PG 17–19), `pg_tle` (PG 15–19), `roaringbitmap` (PG 15–19).
   - **Incoming 61 Wave 1 clean slots (10 extensions, PG 15–19 each; `pg_cron|19` batched with `pg_cron`):**
     - `pgmq`, `hypopg`, `odbc_fdw`, `pg_show_plans`, `pg_squeeze`, `pgq`, `pldebugger`, `set_user`, `pglogical`.
   - **Incoming 61 Wave 2 Meson/Ninja slots (2 extensions, PG 15–19 each — after owner approval or offline wheel port):**
     - `orafce`, `pg_stat_monitor`.
   - **Incoming 61 Wave 3 H3 FetchContent slots (1 extension, PG 15–19 — after owner approval or offline `FETCHCONTENT_SOURCE_DIR` port):**
     - `h3`.

3. **Generate & validate `.zip.sha256` + Syft `1.54.1` `.spdx.json` sidecars as each extension batch arrives:**
   ```sh
   # Extract verified {readback.json, unsigned-inner.zip} artifacts and generate sidecars for an extension batch:
   python3 -B scripts/notice-sidecar/notice_sidecar.py generate \
     --extension http \
     --artifact-dir /path/to/downloaded-private-artifacts \
     --zip-dir /path/to/notice-83-work \
     --syft /path/to/syft-1.54.1 \
     --workers 5

   # Validate against unchanged #664 and validate-sbom.py:
   python3 -B scripts/notice-sidecar/notice_sidecar.py validate \
     --cohort all-83 \
     --zip-dir /path/to/notice-83-work \
     --selected-dir /path/to/selected-manifests \
     --verifier /path/to/verify-notice-final-closure.py \
     --validate-sbom scripts/validate-sbom.py \
     --spec /path/to/601-input-lock.json \
     --baseline-dir /path/to/baseline-manifests \
     --source-dir /path/to/601-sources \
     --retained-ref /path/to/664-slot-results-83.json \
     --retained-zip-dir /path/to/retained-zips
   ```

## Remaining Separate Blockers
- **Candidate apply & fresh run collection (`SUP-SPDX22-2`):** Existing `unsigned-inner.zip` artifacts built prior to `install_producer.py` (including `#810` 22 and `4dae85aa` runs) remain `0/N` strict unmodified `#664` until re-built under `NEW_HEAD` with standard `PACKAGE-INFO.json`.
- **Wave 2 (`orafce`, `pg_stat_monitor` — 10 slots) & Wave 3 (`h3` — 5 slots):** Require owner approval for extra pinned fetches or offline adapter wiring.
- **Non-delta README/CRLF differences (`HOLD_UNCHANGED_NOTICE_BYTES_DIFFER`):** Separate from `PACKAGE-INFO.json` / SPDX linkage; tracked without weakening `#664`.
- **Formal binding & Step-5 owner approval (`HOLD-OWN-01`):** `formalBindingCount = 0/296`, `finalProductionNoticeClosure = 0/83`.
