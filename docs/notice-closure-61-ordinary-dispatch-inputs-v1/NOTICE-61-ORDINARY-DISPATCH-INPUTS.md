# NOTICE Closure — 61 Ordinary Slots Direct Dispatch Inputs Pack (Unsigned Build-Only, No Re-Diagnosis)

This draft derives the exact **61 ordinary NOTICE slots** (`83` NOTICE slots from PR `#617` minus `22` slots overlapping PR `#592` priority `45`) and audits their direct `workflow_dispatch` compatibility against live `pgextwin/private-prep` `candidate/final-296-v1`.

- **Measured Live `candidate/final-296-v1` HEAD**: `b077e034baf068a7fc38c6bfa15969d4bf9cb8a6`
- **Target Scope**: `61` ordinary NOTICE slots (`13` extensions × PG `15`–`19`, with `pg_cron` only on PG `19` since `pg_cron|15..18` are in priority `45`)
- **Overall Verdict**: **`NO-GO / HOLD` (`0/61` ready)**
- **Governance**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no fabrication of unsupported `mode` or Muse-turn inputs (`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`), no edits to dot-owned lanes (`q3c`/`pg_tle`/`#708`).

## Primary-Source Workflow Compatibility Audit (`@ b077e034`)

1. **Unsupported `mode` (`DOT-WF-MODE-UNSUPPORTED`)**: `.github/workflows/single-slot-final.yml` limits `mode` to `choice: [build_compare, runtime_witness]` and `scripts/final-private-prep/single-slot-final.py:281` enforces `args.mode in ('build_compare', 'runtime_witness')`. Unsigned build-only without re-diagnosis does not exist in the workflow (`build-extension.yml` has `workflow_dispatch: False`). Therefore `mode` is kept **`null`** (never fabricated).
2. **Priority-45 Slot Restriction (`DOT-WF-SLOT-45-ONLY`)**: `single-slot-final.py:272` only looks up `plan['actions']` (the 45 priority slots). All 61 ordinary NOTICE slots live in `plan['otherSlots']` and are rejected fail-closed.
3. **`effective-recipes.json` Absent (`DOT-EFFECTIVE-RECIPES`)**: `single-slot-final.py:216` requires `metadata/final-private-prep/effective-recipes.json`, which is present on `b077e034baf068a7fc38c6bfa15969d4bf9cb8a6`.

## Input Breakdown per Slot (`2/6` fixed, `4/6` `null`)

- **Fixed (`2/6`)**:
  - `expected_commit`: `b077e034baf068a7fc38c6bfa15969d4bf9cb8a6` (re-pin if `dot` advances HEAD when adding ordinary build-only route)
  - `slot`: verbatim from PR `#617` `slot-results-83.json` \ PR `#592` priority 45 (all 61 verified in `#592` `otherSlots`)
- **`null` (`4/6`, Never Fabricated)**:
  - `mode`: `null` (Owner: `dot` — missing unsigned build-only mode without re-diagnosis)
  - `allow_pinned_get`: `null` (Owner: `Muse`)
  - `sdk_preflight`: `null` (Owner: `Muse`)
  - `private_input_envelope`: `null` (Owner: `Muse`, contingent on `dot` route extension)

## 61 Ordinary NOTICE Slots by Extension (`13` Extensions)

| extension | count | PG majors | PR `#680` `extension.json` SHA-256 (prefix) | upstream repo |
| :--- | :--- | :--- | :--- | :--- |
| `h3` | 5 | 15, 16, 17, 18, 19 | `aca7ffb22e42…` | `zachasme/h3-pg` |
| `hypopg` | 5 | 15, 16, 17, 18, 19 | `6a3ecc2b8c6f…` | `HypoPG/hypopg` |
| `odbc_fdw` | 5 | 15, 16, 17, 18, 19 | `be50de3f2452…` | `CartoDB/odbc_fdw` |
| `orafce` | 5 | 15, 16, 17, 18, 19 | `e2baf735d6f8…` | `orafce/orafce` |
| `pg_cron` | 1 | 19 | `a32d96ed7afc…` | `citusdata/pg_cron` |
| `pg_show_plans` | 5 | 15, 16, 17, 18, 19 | `306efa46f5a9…` | `cybertec-postgresql/pg_show_plans` |
| `pg_squeeze` | 5 | 15, 16, 17, 18, 19 | `da280dc3d358…` | `Cybertec-PostgreSQL/pg_squeeze` |
| `pg_stat_monitor` | 5 | 15, 16, 17, 18, 19 | `cbc8840e07e7…` | `percona/pg_stat_monitor` |
| `pglogical` | 5 | 15, 16, 17, 18, 19 | `9f1fffdb7fcf…` | `2ndQuadrant/pglogical` |
| `pgmq` | 5 | 15, 16, 17, 18, 19 | `7665f521a95e…` | `pgmq/pgmq` |
| `pgq` | 5 | 15, 16, 17, 18, 19 | `e7c20f8106e3…` | `pgq/pgq` |
| `pldebugger` | 5 | 15, 16, 17, 18, 19 | `ca12c2feb925…` | `EnterpriseDB/pldebugger` |
| `set_user` | 5 | 15, 16, 17, 18, 19 | `95fbef172d10…` | `pgaudit/set_user` |

## Excluded 22 Slots Overlapping PR `#592` Priority 45

`http|15`, `http|16`, `http|17`, `http|18`, `http|19`, `pg_cron|15`, `pg_cron|16`, `pg_cron|17`, `pg_cron|18`, `pg_tle|15`, `pg_tle|16`, `pg_tle|17`, `pg_tle|18`, `pg_tle|19`, `roaringbitmap|15`, `roaringbitmap|16`, `roaringbitmap|17`, `roaringbitmap|18`, `roaringbitmap|19`, `pg_hint_plan|17`, `pg_hint_plan|18`, `pg_hint_plan|19`
