# Single-Slot Final `seq 26`–`seq 30` Direct Dispatch Input Confirmation Pack

- **Target slots (PR `#592` fixed order)**: `seq 26` (`roaringbitmap|17`), `seq 27` (`roaringbitmap|18`), `seq 28` (`roaringbitmap|19`), `seq 29` (`http|16`), `seq 30` (`http|15`)
- **Overall dispatch GO/NO-GO verdict**: **`NO-GO / HOLD` (`0/5` ready)**
- **Live updates reflected**:
  - **Resolved (`DOT-1`)**: `pgport-live-observe` re-run **Run `51810712634`** completed with **`success`**.
  - `private-prep` `candidate/final-296-v1` current short HEAD: **`09ccfe92`**.
  - `host-intake-9` Run `51808551945` (`9/9` success) covers `sdk:15`–`sdk:19` and `curl` on `private-prep`.

## Per-Slot `workflow_dispatch` Verbatim Summary (`.github/workflows/single-slot-final.yml`)

| Seq | `slot` (confirmed) | `mode` (confirmed) | `expected_commit` (`dot`) | `allow_pinned_get` (`Muse`) | `sdk_preflight` (`Muse`) | Host Intake (`51808551945`) | Remaining Blockers | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 26 | `roaringbitmap|17` | `build_compare` | `null` (obs. `09ccfe92`) | `null` (default `false`) | `null` | `sdk:17` (`private-prep`) | `DOT-2`, `DOT-3`, `MUSE-1`, `MUSE-2` | **`NO-GO / HOLD`** |
| 27 | `roaringbitmap|18` | `build_compare` | `null` (obs. `09ccfe92`) | `null` (default `false`) | `null` | `sdk:18` (`private-prep`) | `DOT-2`, `DOT-3`, `MUSE-1`, `MUSE-2` | **`NO-GO / HOLD`** |
| 28 | `roaringbitmap|19` | `build_compare` | `null` (obs. `09ccfe92`) | `null` (default `false`) | `null` | `sdk:19` (`private-prep`) | `DOT-2`, `DOT-3`, `MUSE-1`, `MUSE-2` | **`NO-GO / HOLD`** |
| 29 | `http|16` | `build_compare` | `null` (obs. `09ccfe92`) | `null` (default `false`) | `null` | `sdk:16` + `curl` (`private-prep`) | `DOT-2`, `DOT-3`, `MUSE-1`, `MUSE-2` | **`NO-GO / HOLD`** |
| 30 | `http|15` | `build_compare` | `null` (obs. `09ccfe92`) | `null` (default `false`) | `null` | `sdk:15` + `curl` (`private-prep`) | `DOT-2`, `DOT-3`, `MUSE-1`, `MUSE-2` | **`NO-GO / HOLD`** |

For every slot (`seq 26`–`seq 30`): **2/5** `workflow_dispatch` inputs confirmed verbatim (`slot`, `mode`), **3/5** undetermined (`expected_commit` -> `dot`, `allow_pinned_get` / `sdk_preflight` -> `Muse`).

## Cross-Check Highlights

- **100% static alignment across all 5 slots** between PR `#686` and PR `#680` on `upstream_ref`, `upstream_commit`, `sdk` filename/bytes/SHA-256, and `priorSupplyArtifact` / `priorInnerSha256` / `priorInstallRosterSha256`.
- **`roaringbitmap|17/18/19` (`seq 26`–`seq 28`)**: 2 NOTICE-83 files present in PR `#680`; `delivery-index` `manifest_sha256` (`ad9fbf65...`) differs from `extensions/roaringbitmap/extension.json` (`02fe1ec6...`); `runtimeCondition: ALWAYS_FINAL_LOADED_WITNESS_GAP_TARGETED_IF_SAME`.
- **`http|16/15` (`seq 29`–`seq 30`)**: 2 NOTICE-83 files (`CURL-8.24.0-ISC-INET-NTOP`, `CURL-8.24.0-ISC-INET-PTON`) present in PR `#680`; `delivery-index` `manifest_sha256` (`d1415507...`) differs from `extensions/http/extension.json` (`2956af91...`); `curl` host static intake verified on `private-prep` by Run `51808551945`.
