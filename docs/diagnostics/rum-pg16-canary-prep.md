# RUM PG16.16 Canary Diagnostic Preparation (Diagnostic Only — NO-GO for Formal Admission)

> **Constraints**: No formal collection, publication, signing, merging, or automatic CI dispatch. All 92 upstream `fixtures/*` files (including all `expected/*.out`) are byte-for-byte unmodified from `postgrespro/rum@d66640112d88572d21dc93ff873cafe3b11c9521`.

## 1. Scope and Referenced Proposals

| Target | Ref / HEAD | Role in this canary lane |
| --- | --- | --- |
| **#536** (NO-GO) | `rehearsal/rum-composite-all-candidates-limited-b-proposal-v3` @ `ac13a743848830c870f834214588f7c2d6e1b0fd` | Primary target design (RUM limited B all-candidate exact recheck; `rum-composite-all-candidates.PROPOSAL.patch`, SHA-256 `e33bdd2d77e2fbafe84deed9dc5f782d793de14693b00524d904c4c3022def0c`). **Not yet rebuilt.** |
| **#529** | `rehearsal/rum-opclass-type-confusion-patch-proposal` @ `41bce05d3d4b8f4a75f3a89112376e959b7a794b` | Redesigned #529 broad ABI + executor recheck proposal. **Not yet rebuilt.** (Distinct from old `#529@42ae8c80`.) |
| **#533** (NO-GO) | `rehearsal/rum-composite-exact-recheck-patch-proposal-v2` @ `870b76598b955982f119b771f6050da7c6b40c39` | Source of the adversarial review, Section 4 canary acceptance matrix, and Section 5 SDK/core ABI evidence inventory. |
| **#531** (existing supply) | `rehearsal/rebuild-supply-rum-v1` @ `ffd168ed8806dcadc7ebdea7700148e394620a6b` (Run `51706150706`, artifact `17816528386`) | **Only currently available rebuilt PG16 `rum` artifact.** Built from **old `#529@42ae8c80` (NO-GO: silently drops incompatible `ORDER BY` keys)** — **NOT** `#536` (`ac13a743`) and **NOT** `#529` (`41bce05d`). Pinned here strictly as a **negative control** (`NEGATIVE_CONTROL_PR531_OLD_529_42AE8C80`) until Muse supplies a freshly rebuilt artifact for `#536`. |

## 2. What Is Ready and Executable with Existing Supplies

Using only currently existing supplies — the pinned EDB PostgreSQL `16.16-4` Windows x64 SDK ZIP (`0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96`), staging artifact `17816528386` (PR #531), and the 92 pinned unmodified upstream fixtures from PR #186 — this Draft PR provides a single-slot dispatchable `windows-2022` diagnostic workflow (`.github/workflows/fleet-rehearsal.yml`) executing inside an isolated, non-elevated `NT AUTHORITY\LOCAL SERVICE` cluster with active Windows Firewall outbound egress blocking:

1. **Exact EDB PG16.16-4 SDK ABI & Symbol Inventory (`ci/sdk_abi.py`, executed in `ci/prepare.py`)**:
   - Inspects the pinned EDB PG16.16-4 ZIP in-memory (zero extra downloads) and records exact member paths, byte sizes, and SHA-256 hashes for all 42 required server headers from `#536`/`#533` Section 5.
   - Extracts real header facts (`PG_VERSION_STR`, `PG_VERSION_NUM`, `F_GIN_CMP_TSLEXEME`, `get_float4_infinity`/`get_float8_infinity` inline status, `Float4GetDatum`/`Float8GetDatum`, `IndexScanDesc` fields).
   - Parses `bin/postgres.exe` PE32+ exports and `lib/postgres.lib` COFF archive symbols in pure Python for all 36 candidate symbols referenced by `#536` and `#529@41bce05d`, recording the exact matrix in `ci-receipt/readback.json`.
2. **Exact Fixed Upstream REGRESS 35/35 (`ci/probe.py` + `scripts/run-upstream-regress.py`)**:
   - Runs all 35 upstream tests against unmodified `fixtures/sql/*`, `fixtures/data/*`, and `fixtures/expected/*` (SHA-256 + gitBlob pinned in `ci/pin.json`, locale-fixed runner pinned by gitBlob `123fc7452d875483a4d8b742ee1c1ec2a58390ca`).
3. **Full 9-Group Differential Canary (`ci/canary.py`) in a Separate Disposable Database**:
   - Compares **Real `Index Scan` (with `Order By: ... <=> ...`)** vs **Real `Seq Scan` + exact `Sort`** inside the **same `REPEATABLE READ` snapshot** using bit-exact IEEE-754 `float4send`/`float8send` hex + `::text` + `NULL` markers.
   - Strictly enforces plans via `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)`: planner fallback to `Seq Scan` or omitting `Order By` on required index-order gates is an explicit FAIL, never a silent pass.
   - Gate groups covered (aligned with `#536` & `#533` Section 4):
     1. `candidate_coverage`: no-qual full scan (empty & NULL vectors), single `@@`, conjunct/OR, phrase `<->`, prefix+negation, selective plain filter (`Rows Removed by Index Recheck` recorded), and nonzero `rum_fuzzy_search_limit = 5` on a 2,000-row posting-tree table.
     2. `methods_and_rank`: normalization methods `0, 1, 2, 4, 8, 16, 32`, combinations `3, 13, 50`, and `NULL` method (`== 0`), plus explicit assertion that the oracle itself re-ranks rows vs method `0`.
     3. `multi_order_by`: two composite `<=>` keys in both orders (`ab`/`ba`), multi-column plain index `(score_f8 rum_float8_ops, a rum_tsvector_norm_ops)` with `a` at `attno = 2` (NOT column 1) testing mixed `float4`+`float8` in both slot orders, plus residual non-indexable SQL tie-break suffix (`tag DESC, id ASC`).
     4. `limit_topk_offset`: `LIMIT 0/1/2/5/full`, `OFFSET 2 LIMIT 4`, equal-distance tie straddling `LIMIT 3`, and explicit assertion that the top-1 row is NOT first in TID order.
     5. `null_empty_error`: literal whole NULL, empty TSQuery `''::tsquery`, NULL query field with matching rows (verifying identical `XX000` `"NULL query value is not allowed"` error), NULL query field with 0 matching rows (verifying 0 rows and no eager decoding error), plus `DESC` and `ASC NULLS FIRST` exact oracle parity.
     6. `rescan_and_params`: `PREPARE`/`EXECUTE` under `plan_cache_mode = force_generic_plan` (including runtime `SK_ISNULL` whole-NULL composite) and `CROSS JOIN LATERAL` asserting `Actual Loops >= 4` on `Index Scan`.
     7. `mvcc_hot_duplicates`: `fillfactor = 70` table across baseline -> `INSERT` + HOT `UPDATE` + non-HOT `UPDATE` + `DELETE` -> `VACUUM ANALYZE`, asserting zero duplicate visible IDs and exact oracle agreement.
     8. `stock_unaffected`: 9 unaffected stock RUM opclasses (`rum_tsvector_ops`, `rum_tsvector_hash_ops`, `rum_timestamp_ops`, `rum_timestamptz_ops`, `rum_inet_ops`, `rum_cidr_ops`, `rum_text_ops`, `rum_varchar_ops`, `rum_anyarray_ops`).
     9. `resource_and_cancel`: 2,000-row `LIMIT 1` footprint (`executionTimeMs`, `rowsRemovedByIndexRecheck`, block hits/reads, owned postmaster working set / peak working set bytes via `GetProcessMemoryInfo`) plus `statement_timeout` (`57014`) cancellation & recovery.
   - **Expected outcome against current PR #531 negative control**: `REGRESS 35/35` PASS + Differential Canary FAIL (`CANARY_FAILED_AFTER_REGRESS_35_OF_35`), proving the harness catches `#531` (`42ae8c80`)'s silent `ORDER BY` drop while returning the verified PG16.16-4 SDK ABI inventory in `readback.json`.

## 3. Outstanding Supply List (不可能分・追加供給一覧)

The following items **cannot** be satisfied by existing supplies alone and must be supplied/authorized separately before `#536` (`ac13a743`) can be evaluated or promoted past HOLD:

| # | Missing Supply / Proof | Why Existing Supply Cannot Satisfy It | Required Action (Muse / Rebuild Lane) |
| --- | --- | --- | --- |
| 1 | **Rebuilt Windows x64 `rum` PG16.16 artifact for `#536` (`ac13a743`)** | Existing PR #531 artifact `17816528386` (`rum.dll` SHA `36f000ce...`) was built from **old `#529@42ae8c80` (NO-GO)**, not `#536`'s `rum-composite-all-candidates.PROPOSAL.patch` (`e33bdd2d...`). Per `#535`/`#536`, `#531` is not substitute evidence. | Run a separate Muse-approved unsigned diagnostic rebuild supply branch binding `postgrespro/rum@d6664011...` + `#536` patch (`e33bdd2d...`) on Windows MSVC against PG16.16-4; verify 306 PE exports, 11 inner members, changed DLL SHA, SPDX/PACKAGE-INFO; then re-pin `ci/pin.json` + workflow approval digest in this canary lane. |
| 2 | **Rebuilt Windows x64 `rum` PG16.16 artifact for `#529` (`41bce05d`)** *(if comparative runtime testing is requested)* | `#529` HEAD `41bce05d` has no rebuilt artifact in staging either (PR #531 predates `41bce05d`). | Optional separate rebuild supply artifact if Muse wants side-by-side runtime canary comparison between `#536` (`ac13a743`) and `#529` (`41bce05d`). |
| 3 | **Actual Windows MSVC compile/link & PE import-table proof for `#536`** | This Linux preparation environment has no MSVC (`cl.exe`, `link.exe`, `dumpbin.exe`) or Windows EDB PG16 SDK locally. Static hunk checks (`17/17`) do not prove compilation, header closure, or real linker imports vs macros/inlines. | Capture compiler/linker logs, exact MSVC toolset version, and `dumpbin /imports` + `/exports` for `#536`'s rebuilt `rum.dll` in the rebuild supply run (note: dispatching this canary PR on `windows-2022` already closes the EDB PG16.16-4 SDK header & `postgres.lib`/`postgres.exe` export inventory automatically). |
| 4 | **Exact EDB PG16.16-4 vendor-matching core C source provenance** (`indxpath.c`, `createplan.c`, `nodeIndexscan.c`, `indexam.c`, `heapam_handler.c`, `float.c`, `pairingheap.c`, `tuplesort.c`) | `postgresql-16.16-4-windows-x64-binaries.zip` contains compiled binaries, `postgres.lib`, and `include/server/*` headers, **not** backend `.c` sources. | Runtime canary proves installed EDB `16.16-4` binary behavior empirically; if source-level vendor patch parity vs community PG `16.16` is additionally required, supply EDB build/source provenance separately. |
| 5 | **Fresh Muse 900s `sdk_preflight` receipt & single-slot `workflow_dispatch`** | Staging governance prohibits self-dispatch; only Muse issues the fresh `v1:canary-rum-pg16-16-limited-b-v1:<HEAD>:<epoch>:<approval_sha>:<sdk_sha>` receipt and dispatches the single slot. | Muse reviews this Draft PR, issues fresh 900s receipt, and dispatches single slot (first optionally as negative control + PG16 SDK ABI harvest on `#531`, then on the re-pinned `#536` artifact). |
| 6 | **Remaining PG majors (PG19.0 compatibility stack, then PG15.20 / PG17.12 / PG18.7)** | This PR is strictly a PG16.16 single-slot canary (`#536` acceptance order step 2–4). Other majors have different EDB SDK pins, `pg19-compat.patch` stacking (PG19.0), and require independent single-slot lanes. | After PG16.16 passes with `#536`'s rebuilt artifact, supply per-major EDB SDK pins + per-major `#536` rebuilt artifacts and prepare separate single-slot canary PRs (PG19.0 next, then PG15.20 / PG17.12 / PG18.7). |

## 4. Single-Slot Dispatch Contract (Muse Only)

```text
workflow: .github/workflows/fleet-rehearsal.yml
ref:      rehearsal/canary-rum-pg16-16-limited-b-v1
inputs:
  extension:            canary-rum-pg16-16-limited-b-v1
  expected_commit:      <40-hex HEAD SHA of this PR>
  allow_edb_get:        true
  allow_prior_artifact: true
  sdk_preflight:        v1:canary-rum-pg16-16-limited-b-v1:<HEAD>:<unix_epoch>:<64-hex-approval-sha>:0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96
```

To switch this canary PR from the `#531` negative control to `#536` (`ac13a743`) once rebuilt:
1. Update `artifact`, `outerMembers`, `innerMembers`, and `candidateProfile` in `ci/pin.json` to the new verified `#536` rebuild artifact.
2. Update the rejected prior-artifact digest in `.github/workflows/fleet-rehearsal.yml` (line checking `$x[4] -ceq "<outer_sha256>"`) and `allow_prior_artifact` description.
3. Keep `fixtures/*` (`expected/*.out`, `sql/*`, `data/*`) 100% unmodified.
