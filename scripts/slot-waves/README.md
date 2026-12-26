# Bounded Private Slot Waves (`scripts/slot-waves/`)

**NO DISPATCH · OPEN DRAFT ONLY · DO NOT MERGE · `formalBindingCount = 0`**

Bounded parallel `workflow_dispatch` wave mechanism for scaling `pgextwin/private-prep` (`candidate/final-296-v1`) `BUILD_COMPARE` diagnostic evidence collection across all `otherSlots` (`251` slots beyond priority 45) while preserving every existing single-slot security, freshness, and isolation guard.

---

## Live Candidate Baseline (Verified 2026-12-26)

| Item | Verified State |
| --- | --- |
| Private candidate repo / branch | `pgextwin/private-prep` · `candidate/final-296-v1` |
| Live candidate HEAD | `4dae85aa636583999014a3821fd9c487fb8fb0c6` (advanced beyond `07f7a080` and `cb9f17e9`; applies PR `#817` NOTICE-61 eligibility + exact pointer/gitlink allowance after canary Run `51872805840`) |
| `otherSlots` roster (`slot-plan.json`) | **251** slots total (`0` overlap with priority 45) |
| Already built (`otherSlots`) | `q3c|15..19` **5/5** (`#697`); `plpgsql_check|15..19` **5/5** `BUILD_COMPARE` (`#818`) |
| Eligible NOTICE-61 (`#817`, applied in `4dae85aa`) | **61** slots across 13 extensions: Wave 0 canary `pgmq|15` (1) + Wave 1 clean (45) + Wave 2 Meson/Ninja gated (10) + Wave 3 H3 FetchContent gated (5). (`4dae85aa` Runs `#82..#88` already succeeded serially; `#89` queued at verification time.) |
| Remaining unreviewed `otherSlots` | **180** slots across 40 extensions (`NO_GO_HOLD` until reviewed/wired; `51` pinned pack PRs tracked in `packs.tsv`, `251/251` source/manifest/SDK pins match, `0/251` match current `effective_recipe_sha256` after candidate HEAD advances) |
| True formal-integration blockers (`#821`) | **2/6** closed (`HOLD-DATA-01`, `HOLD-LIVE-02`); `3/5` technical blockers still open (`HOLD-DATA-02`, `HOLD-IMPL-03`, `HOLD-LIVE-01`); `HOLD-OWN-01` owner-only; `formalBindingCount = 0/296` |
| Excluded from independent wave runner | `timeseries|*` (seq42–45 untouched), `pgfr_record|*`, `pgfr_analyze|*`, `q3c|*` |

---

## Architecture & How the 900s Freshness Problem Is Solved

### Components

| File | Role |
| --- | --- |
| `batch-slot-final.yml.in` | Private workflow template (`.github/workflows/batch-slot-final.yml`): `workflow_dispatch` with `expected_commit`, `width` (`1..5`), `packets`; `strategy.fail-fast: false`, `strategy.max-parallel: 5`, `runs-on: windows-2022`, `timeout-minutes: 45`. |
| `install.py` | Local deterministic renderer into a private candidate checkout. Writes 4 new files (`.github/workflows/batch-slot-final.yml`, `scripts/final-private-prep/{slot_wave.py,prepare-wave.py,wave-build.py}`) without modifying any existing single-slot file (`single-slot-final.yml`, `single-slot-final.py`, `prepare-seq1-dispatch.py`, `invoke-final-private-diagnostic.ps1`, `q3c-control-roster-candidate.json` untouched). |
| `slot_wave.py` | Shared Muse packet encoder and Windows lane worker. Enforces wave width `1..5`, no duplicate slots, excluded slots, exact per-lane capsule binding, zlib-compressed per-lane packets (`<= 65,535` bytes total `workflow_dispatch` inputs), and lane isolation. |
| `muse.py` | Local Muse controller (`review`, `frames`, `check`, `send`, `collect`). Only `send` can `POST` one `workflow_dispatch` request. Supports both staging pack PR admission (`--pr` + `--reviewed-body`, with PR-body dispatch-prohibition backstop) and candidate-locked NOTICE-61 manifest admission (`--notice61-manifest`), plus same-HEAD multi-wave duplicate-slot protection (`--ledger`) and private `{readback.json, unsigned-inner.zip}` pair verification. |
| `catalog.py` | Offline inventory of the 51 pinned staging pack PRs (`packs.tsv`), refreshed `NO_GO_HOLD` worksheet generator (`--propose`), and deterministic extension-grouped wave planner (`--plan-waves`). |
| `packs.tsv` | Exact pinned `(PR, commit)` table covering all 251 `otherSlots` packs (`#697`–`#808`). |
| `test_waves.py` | Offline unit test suite (all GitHub API calls stubbed; positive + negative guard/expiry/tamper/isolation tests). |

### Solving the 900-Second Capsule / Ticket Freshness Problem Under Queue Delay

1. **Tight local packing budget (`<= 300s`):** `slot_wave.packet()` and `muse.prepare()` reject any approval or live preflight older than **300 seconds** at dispatch time (`limit=300`), leaving at least **600 seconds (10 minutes)** of headroom before the hard **900-second** worker admission deadline (`limit=900` in `slot_wave.select()` and `wave-build.py`).
2. **All lanes launch simultaneously (`width <= 5`, `max-parallel: 5`):** Because `max-parallel` equals the hard wave width cap (`5`), no lane waits behind an earlier lane in the same wave. Across 64 measured `windows-2022` runs on `pgextwin/private-prep`, observed queue delay (`run_started_at - created_at`) was **0s median / 0s max**.
3. **Serialized across waves, parallel within a wave:** Workflow-level `concurrency: { group: final-296-private-diagnostic, cancel-in-progress: false }` prevents overlapping waves from stacking in the queue while permitting all `1..5` lanes of the active wave to execute concurrently.
4. **Fail-closed on actual queue delay:** If GitHub runner scheduling ever delays a lane beyond `900s`, `slot_wave.select()` and `wave-build.py` fail closed (`HOLD`) on that lane without affecting sibling lanes (`fail-fast: false`), and never re-stamp or refresh the approval. Muse simply issues a fresh preflight + genuine approval for the single expired lane and dispatches a new `attempt=1` run.
5. **Payload headroom verified for all 61 NOTICE slots:** Grouping all PG15–19 versions per extension (width 5) compresses to **26,601–36,211 bytes** (`40.6%–55.3%` of GitHub's `65,535`-byte `workflow_dispatch` inputs limit).

---

## Guard Preservation Matrix

| Guard | Where Enforced | Preserved? |
| --- | --- | --- |
| **`attempt == 1` only (never rerun)** | `batch-slot-final.yml` job `if: ... && github.run_attempt == 1`, `private-context.py`, `slot_wave.check_attempt()` (approval, preflight, `collect()` run attempt), `wave-build.py` | **Yes** |
| **Fresh ticket & capsule `< 900s`** | `<= 300s` at pack/send (`slot_wave.packet`, `muse.prepare`); `<= 900s` at worker admission (`slot_wave.select`, `wave-build.py`); raw approval bytes never mutated/re-stamped; capsule `v1:<scope>:<head>:<epoch>:<approval_sha256>:<sdk_sha256>` verified exact | **Yes** |
| **Per-ref concurrency (`cancel-in-progress: false`)** | Workflow-level `concurrency: { group: final-296-private-diagnostic, cancel-in-progress: false }` (shared mutex with `single-slot-final.yml`); `muse.live()` also rejects any wave while any branch run is active/queued | **Yes** |
| **`formalBindingCount == 0` / no merge, publication, signing** | `slot_wave.validate()` requires `no_formal_actions=True`, `private_diagnostic_output_only=True`; `muse.readback()` verifies `formalBindingCount == 0`, `runtimeExecuted == False`, `BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY`, `actual_final_package_outer_sha256 = None` | **Yes** |
| **Pinned GET only & strict `allow_*` flags** | `slot_wave.validate()` requires `allow_pinned_get=True`, `no_other_external_get_or_public_output=True`, and forbids all `allow_*artifact*` grants; `seq1-same-run-intake.approved()` enforces exact per-slot source/SDK/extra pins (`allow_pinned_meson_ninja_get`, `allow_pinned_h3_core_fetch_get`, etc.); `muse.notice61_admission()` refuses to mix clean and gated external-fetch tiers in one wave | **Yes** |
| **No raw originals uploaded / private artifact only** | `batch-slot-final.yml` runs only on private `pgextwin/private-prep` (`github.event.repository.private == true`); `wave-build.py` deletes raw SDK/WinFlex/curl originals before readback and verifies `HOST_ORIGINAL_NOT_ARTIFACT_MEMBER`; `muse.readback()` accepts only `{readback.json}` or `{readback.json, unsigned-inner.zip}` and verifies exact `packageSha256` / `packageBytes` | **Yes** |
| **Preflight commit cap `<= 5` & PR-body prohibition check** | `muse.live()` enforces `behind_by == 0 and 0 <= ahead_by <= 5`, zero secrets/variables/environments; `muse.policy()` rejects `HOLD`/`NO_GO`/dispatch-prohibition in pack PR bodies and requires exact body digest | **Yes** |
| **Failure isolation & no duplicate dispatch** | `strategy.fail-fast: false`; per-lane artifact `wave-<run_id>-a1-<lane>`; `muse.collect()` saves surviving lanes even when one lane fails; `pending.json` (`xb` exclusive create) prevents re-posting an ambiguous dispatch; `--ledger` blocks re-dispatching a slot already dispatched at the same HEAD | **Yes** |

---

## Throughput Estimate (Grounded in Live `private-prep` Measurements)

### Empirical Baseline (`pgextwin/private-prep`, 64 succeeded `single-slot-final.yml` runs through `2026-12-26T00:58Z`)

- **Per-slot `windows-2022` execution time (`n = 64`):**
  - `min = 31s`, `p25 = 54s`, `median = 66s` (`1.10 min`), `mean = 83.9s` (`1.40 min`), `p75 = 86s`, `p90 = 182s` (`3.03 min`), `max = 199s` (`3.32 min`).
  - Recent NOTICE-61 & `plpgsql_check` runs (`#76..#88` on `07f7a080` and `4dae85aa`): `31s–71s` (`median = 54s`).
- **Observed GitHub queue delay:** `0s` median / `0s` max across all 64 runs.
- **Measured serial inter-run operator overhead** (preflight, genuine approval, pack, dispatch, artifact collect; `n = 50` consecutive runs `< 600s` apart): `min = 13s`, `median = 55s`, `mean = 106.2s`.
- **Serial effective pace:** `~121s/slot` (`2.0 min/slot`, median+median) to `~190s/slot` (`3.2 min/slot`, mean+mean).
- **Wave effective pace (`max-parallel: 5`, batching all PG15–19 versions per extension together):**
  - **Typical wave (5 slots, e.g., NOTICE-61 clean/C/SQL):** `max(5 builds) ≈ p75 (86s)` + shared wave preflight/approval/collect (`75s`) = **`~161s` (`2.7 min/wave` = `0.54 min/slot`)**.
  - **Conservative wave (5 slots, heavy compiled extension):** `max(5 builds) ≈ p90 (182s)` + shared overhead (`90s`) = **`~272s` (`4.5 min/wave` = `0.91 min/slot`)**.
  - GitHub Actions concurrent job limit (`20+` on `windows-2022`) is well above `max-parallel: 5`.

### Wall-Clock Comparison (Serial vs Extension-Batched Waves)

| Cohort | Slots | Extension Waves (`w <= 5`) | Serial (`2.0–3.2 min/slot`) | Wave (`2.7–4.5 min/wave`) | Speedup | Wall-Clock Saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **NOTICE-61 full roster** (`#817`) | 61 | 13 (`12×w5 + 1×w1`) | 122–195 min (2.0–3.3 h) | **35–59 min (0.6–1.0 h)** | **3.3×–3.5×** | 1.4–2.3 h |
| **NOTICE-61 Wave 1 clean** (excl. canary) | 45 | 10 (`8×w5 + 1×w4 + 1×w1`) | 90–144 min (1.5–2.4 h) | **27–45 min (0.5–0.8 h)** | **3.2×–3.3×** | 1.0–1.6 h |
| **NOTICE-61 Wave 2 + Wave 3** (gated) | 15 | 3 (`3×w5`) | 30–48 min (0.5–0.8 h) | **8–14 min (0.1–0.2 h)** | **3.5×–3.7×** | 0.4–0.6 h |
| **Remaining unreviewed `otherSlots`** (once wired) | 180 | 40 (`30×w5, 5×w4, 2×w3, 1×w2, 2×w1`) | 360–576 min (6.0–9.6 h) | **108–180 min (1.8–3.0 h)** | **3.2×–3.3×** | 4.2–6.6 h |
| **All non-built `otherSlots`** (`251 - 5 q3c - 5 plpgsql`) | 241 | 53 waves | 482–771 min (8.0–12.9 h) | **143–239 min (2.4–4.0 h)** | **3.2×–3.4×** | 5.6–8.9 h |
| **Full `otherSlots` baseline** | 251 | 55 waves | 502–803 min (8.4–13.4 h) | **149–248 min (2.5–4.1 h)** | **3.2×–3.4×** | 5.9–9.3 h |

---

## Muse Adoption Steps

### Step 1: Apply to Private Candidate (`pgextwin/private-prep`, `candidate/final-296-v1`)

1. Verify clean checkout at current live HEAD (`4dae85aa636583999014a3821fd9c487fb8fb0c6` or newer; confirm `ahead_by <= 5` from reviewed base).
2. Render the 4 new wave files locally into the private candidate checkout (no existing single-slot file is modified):
   ```bash
   python3 -B scripts/slot-waves/install.py /path/to/private-prep
   ```
   This creates:
   - `.github/workflows/batch-slot-final.yml`
   - `scripts/final-private-prep/slot_wave.py`
   - `scripts/final-private-prep/prepare-wave.py`
   - `scripts/final-private-prep/wave-build.py`
3. Update `metadata/final-private-prep/effective-recipes.json`: add the 4 new files to `sourceFilesShared`, recompute `effective_recipe_sha256` for all 296 slots (keeping `formalBindingCount = 0`).
4. Run offline tests (`test-notice-61-eligibility.py`, existing candidate regression suites, and `scripts/slot-waves/test_waves.py`).
5. Commit and push `NEW_HEAD` to `pgextwin/private-prep` `candidate/final-296-v1` (never merge to `main`). Keep this staging PR **OPEN as draft**.

### Step 2: Canary Order (1-Slot Canary Before 5-Slot Waves)

1. **NOTICE-61 Wave 0 canary (`pgmq|15`):** Already proven on `4dae85aa` after the pointer/gitlink fix (`#82..#86` succeeded on `4dae85aa`).
2. **`batch-slot-final.yml` width-1 canary:** Before dispatching a 5-slot wave, dispatch **one 1-lane wave (`width=1`)** on the first remaining unbuilt clean NOTICE-61 slot (e.g., `pg_cron|19` if not yet built on `4dae85aa`, otherwise the first unbuilt clean slot such as `hypopg|15`):
   ```bash
   # Emit deterministic extension-grouped wave plan
   python3 -B scripts/slot-waves/catalog.py /path/to/private-prep --plan-waves

   # Prepare frames for width-1 canary (using locked NOTICE-61 manifest + same-HEAD ledger)
   python3 -B scripts/slot-waves/muse.py frames \
     --work /private/work/canary-w1 \
     --candidate /path/to/private-prep \
     --receipts /private/receipts/canary-w1 \
     --head "$NEW_HEAD" --base "$REVIEWED_BASE" \
     --notice61-manifest \
     --ledger /private/work/dispatched-ledger.json \
     'pg_cron|19'

   # Obtain fresh genuine owner approval (<300s before send), place at /private/work/canary-w1/pg_cron-19/approval.json
   python3 -B scripts/slot-waves/muse.py check /private/work/canary-w1
   python3 -B scripts/slot-waves/muse.py send /private/work/canary-w1
   python3 -B scripts/slot-waves/muse.py collect /private/work/canary-w1
   ```
   Verify: `attempt == 1`, `DIAGNOSTIC_PAIR_COLLECTED`, `{readback.json, unsigned-inner.zip}` sha256 match, `workspaceRemoved == true`, `actualSdkOriginalDeleted == true`, `formalBindingCount == 0`, `actualNotice61DiagnosticObservation.status == "MATCH_NOTICE_61_DECLARED_NOTICE_MEMBERS_DIAGNOSTIC_ONLY"`.

### Step 3: Wave Batching — All Versions per Extension Together (`width <= 5`)

Dispatch one extension wave at a time (sharing `$NEW_HEAD` via `--ledger`, skipping any slots already completed on `4dae85aa`), verifying `collect` after each wave:

1. **Wave 1 — Clean self-contained NOTICE-61 slots (45 slots after `pgmq|15` canary; 0 extra external-fetch flags):**
   - `pgmq|16..19` (width 4 — skip if already completed on `4dae85aa`), `pg_cron|19` (width 1)
   - `hypopg|15..19` (width 5)
   - `odbc_fdw|15..19` (width 5)
   - `pg_show_plans|15..19` (width 5)
   - `pg_squeeze|15..19` (width 5)
   - `pgq|15..19` (width 5)
   - `pldebugger|15..19` (width 5)
   - `set_user|15..19` (width 5)
   - `pglogical|15..19` (width 5)
   - *Effect:* Moves private NOTICE `BUILD_COMPARE` pairs from `22/83` -> **`68/83`**.
2. **Wave 2 — Meson/Ninja-gated NOTICE-61 slots (10 slots; gated on explicit owner `allow_pinned_meson_ninja_get=true` + pins OR offline wheel adapter port):**
   - `orafce|15..19` (width 5)
   - `pg_stat_monitor|15..19` (width 5)
   - *Effect:* Moves private NOTICE `BUILD_COMPARE` pairs from `68/83` -> **`78/83`**.
3. **Wave 3 — H3 FetchContent-gated NOTICE-61 slots (5 slots; gated on explicit owner `allow_pinned_h3_core_fetch_get=true` + `uber/h3` v4.2.0 pin OR offline `FETCHCONTENT_SOURCE_DIR` port):**
   - `h3|15..19` (width 5)
   - *Effect:* Moves private NOTICE `BUILD_COMPARE` pairs from `78/83` -> **`83/83`**.
4. **Remaining 180 `otherSlots` (40 extensions, `NO_GO_HOLD`):**
   - Generate refreshed HOLD worksheets per extension using `catalog.py /path/to/private-prep --propose <ext|15> ... <ext|19>`.
   - Only after an extension's route is reviewed and wired in `seq1-same-run-intake.py` + `single-slot-final.py` and its pack PR is reviewed (`muse.py review <PR>`), dispatch that extension's versions together in one `width <= 5` wave.

### Failure Handling

- `strategy.fail-fast: false`: one failing lane does not abort sibling lanes.
- `muse.py collect` verifies and persists `receipt.zip` + `summary.json` for every passing lane and reports `HOLD, inspect lane <N>` for any failed lane.
- **Never rerun a failed attempt (`attempt > 1` is rejected everywhere).** Fix the root cause, issue a fresh preflight + genuine approval (`<300s`), and dispatch only the failed slot(s) in a new `attempt=1` run (using a fresh `--work` directory).

---

## Exact Remaining Blockers & Smallest Muse / Owner Actions

1. **`wave-candidate-apply` (Muse):** Run `install.py` on `pgextwin/private-prep` `candidate/final-296-v1`, update `sourceFilesShared` + recompute `effective-recipes.json`, run offline tests, push `NEW_HEAD`.
2. **`wave2-meson-ninja-gate` (`orafce|15..19`, `pg_stat_monitor|15..19` — Owner / Adapter):** Approve `allow_pinned_meson_ninja_get=true` + pinned wheels OR port adapters to offline wheel root before Wave 2.
3. **`wave3-h3-fetchcontent-gate` (`h3|15..19` — Owner / Adapter):** Approve `allow_pinned_h3_core_fetch_get=true` + `uber/h3` v4.2.0 SHA-256 OR port adapter to offline `FETCHCONTENT_SOURCE_DIR` before Wave 3.
4. **`remaining-180-slot-routes` (Muse / Review):** The 180 non-NOTICE, non-Q3C, non-`plpgsql_check` `otherSlots` remain `NO_GO_HOLD` in `wave-build.py` until their fixed routes are reviewed and added to `seq1-same-run-intake.py` and `single-slot-final.py`.
5. **`downstream-formal-and-sidecars` (Downstream, `formalBindingCount = 0`):** Standard `PACKAGE-INFO.json` + `#664`-accepted `.spdx.json` sidecars (`0/83`), bounded runtime witnesses for DLL-diff cohorts (`#821` `HOLD-IMPL-03` / `HOLD-LIVE-01`), and owner Step-5 decision (`HOLD-OWN-01`) remain separate gates outside this wave runner.
