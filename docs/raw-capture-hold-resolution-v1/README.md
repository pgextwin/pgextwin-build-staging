# Raw-Capture-Design Hold Resolution (2 Artifacts)

**Metadata-only decision record. No workflow dispatch, no merge, no formal collection, no publication, no signing, and no new GitHub raw-payload download.** No private filesystem locations, raw diff/log payloads, ZIP archives, binary payloads, or private approval JSON files are included in this branch.

---

## Executive Decision

PR `#577` (`docs/diagnostic-adoption-preparation-v1/summary.json`, HEAD `35d67f0c04828a7196a2cfa01c844ca7fca5db8e`) reconciled the 360-item deadline-priority central success-readback cohort as **358 preserved/reported + 2 raw-capture-design HOLD** (`17817275510` and `17817731510`).

The two held artifacts are **not symmetrical** in necessity for diagnostic adoption or formal integration. Resolving each on primary evidence clears both HOLDs (`2 -> 0`) with **zero** new GitHub raw-payload retrieval:

| Artifact ID | Slot | PR / Run / HEAD | Expires (UTC / JST) | Diagnostic Need | Formal Integration Need | Decision |
|---|---|---|---|---|---|---|
| `17817275510` | `roaringbitmap\|15` (PG15.20) | `#455` / Run `51704871627` / `3489e0f2` | `2026-12-26T01:52:42Z` (`10:52:42 JST`) | **Required** (sole successful runtime Run) | **Required** (already `#581` Stage 2 baseline) | **HOLD cleared — privately preserved & verified raw-free from existing local original (no new GitHub download)** |
| `17817731510` | `rum\|15` (PG15.20) | `#460` / Run `51706826345` / `5f3c145c` | `2026-12-26T02:08:18Z` (`11:08:18 JST`) | **Not needed** (superseded by `#575` / `17829771042`) | **Not needed** (superseded by `#550`/`#564`/`#575`/`#585`) | **Closed without retrieval — metadata-only, allow natural expiry** |

### Updated Deadline-Priority Cohort Accounting

- **Initial snapshot cohort**: `360` mapped central successful readbacks (`2026-12-25T06:26:07Z` through `2026-12-26T06:12:42Z`)
- **Privately preserved / custody-reported**: `358 -> 359` (`+1`: `17817275510`, verified byte-exact & raw-free)
- **Closed superseded without retrieval**: `0 -> 1` (`17817731510`, superseded by preserved `17829771042`)
- **Remaining raw-capture-design HOLD**: `2 -> 0`
- **Formal binding count**: `0 / 296` (unchanged)

---

## Item-by-Item Analysis

### 1. `17817275510` (`roaringbitmap|15`, PR `#455`, Run `51704871627`) — Preserve & Clear HOLD

- **Public metadata**:
  - Artifact name: `verify-roaringbitmap-pg15-20-upstream-regress-v3-a1`
  - Size: `4,913` bytes; GitHub digest: `sha256:d327d7000d8bf2e73561ad73c62f6d6de1e8a56b2ff2cd23352e386f637e1f58`
  - Run: `51704871627` (attempt `1`, `completed/success`), HEAD `3489e0f274a69c637bdc106019138899bb8fb9ee`, expires `2026-12-26T01:52:42Z`
- **Why originally held**:
  - `ci/probe.py:230-235` embeds `upstream-regress-output/regression.diffs` when the file exists, without an explicit `status != PASS` guard.
- **Why required for both diagnostic adoption and formal integration**:
  - In PR `#577` `slots.csv`, Run `51704871627` (artifact `17817275510`) is the **sole** successful runtime diagnostic Run for `roaringbitmap|15` (the other success Run `51704203011` is build-supply only, artifact `17817160231`).
  - In PR `#581` `generation-runtime-receipt-join.csv`, `17817275510` is already wired as the Stage 2 generation-comparison runtime baseline for `roaringbitmap|15` (`readback.json` inner SHA-256 `0080a039f059d2e90679ce4cf9c3bffef09c87311867b2562718c46f2a90a2f1`, installed `lib/roaringbitmap.dll` SHA-256 `162224d49fa7b33b6dd7e6a515495c3843995f687ed8a461e0689cc5b9315af2`).
  - All four sibling PG16–19 `roaringbitmap` runtime receipts (`17816616575`, `17817185471`, `17816672488`, `17817400914`) are already privately preserved; omitting PG15 would leave 1 of the 296 slots without private runtime custody after `2026-12-26T01:52:42Z`.
- **Direct verification of zero raw text (from existing local original — zero new GitHub download)**:
  - The byte-exact original archive (`4,913` bytes, SHA-256 `d327d7000d8bf2e73561ad73c62f6d6de1e8a56b2ff2cd23352e386f637e1f58`, CRC-valid `zip_bad = null`, single member `readback.json` of `25,254` bytes / CRC `0x9a985408` / SHA-256 `0080a039f059d2e90679ce4cf9c3bffef09c87311867b2562718c46f2a90a2f1`) was already retained locally from the originating rebuild-supply run and has now been placed into private custody and reverified.
  - Bounded observations: `status = PASS_UPSTREAM_REGRESS_3_OF_3`, `matchedCases = 3`, `declaredCases = 3`, `suiteExit = 0`, `cleanupSafe = true`, `workspaceRemoved = true`, `taskRemoved = true`, `egressRulesRemoved = true`, `productAcceptance = false`, `formalBindingCount = 0`.
  - **Raw-text absence proof**: `pg_regress` produced no `regression.diffs` on `3/3 PASS`; `logFileDigests` contains only `harness.stderr` (0 B), `harness.stdout` (362 B), and the three `.out` digests. `regressionDiffsText`, `regressionDiffsBytes`, and `regressionDiffsTruncated` are completely absent, and top-level / `result` key-set diff against non-capture sibling PG16 receipt `17816616575` is **empty (`[]`, `[]`)**.
  - **Genuine approval rehash match**: `stage.preflight.approvalRecordSha256` (`2070d91d10a9a998fae911f28e5333a69438d45c8a232ce4ff94f8dc861e642a`, `issuedEpoch = 1798163511`) matches the originator's retained private approval JSON (`671` bytes, exact SHA-256 match).

---

### 2. `17817731510` (`rum|15`, PR `#460`, Run `51706826345`) — Close Without Retrieval

- **Public metadata**:
  - Artifact name: `verify-rum-pg15-20-upstream-regress-v3-a1`
  - Size: `6,726` bytes; GitHub digest: `sha256:94722b39cf02efe4401dc547f76a9592f029c361ad940f0e8abddfc44ff7bffe`
  - Run: `51706826345` (attempt `1`, `completed/success`), HEAD `5f3c145c40c3e9a58fc4c3a30faccb8ca4ae9e04`, expires `2026-12-26T02:08:18Z`
- **Why originally held**:
  - `ci/probe.py:230-232` embeds `upstream-regress-output/regression.diffs` (bounded to 32 KiB) when the file exists, without an explicit `status != PASS` guard. No local ZIP copy was retained.
- **Why unneeded for both diagnostic adoption and formal integration**:
  - Run `51706826345` tested the **superseded** intermediate rebuild supply from PR `#531` Run `51706150706` (`lib/rum.dll` SHA-256 `d59a6ffb4d94954699faaae3e90deec9bf49c3ad49517511a8b15f152390d3eb`), prior to the `#550` final-ten design repair.
  - Both diagnostic adoption (`#577` `slots.csv` & `final-ten-runtime-witnesses.csv`) and formal integration preparation (`#580` / `#581` / `#583` / `#584` / `#585`) bind `rum|15` strictly to **PR `#575`, Run `51737523186`, HEAD `3626ee40364b70e0884baffef212c1332bf91536`, artifact `17829771042`** (`verify-rum-pg15-20-final-ten-runtime-canary-v2-a1`, `17,444` bytes, SHA-256 `5797072ad21a313166406fed301dcd073937dbdc92df820da0756f86b3355ed3`, `PASS_CANARY_AND_UPSTREAM_REGRESS_35_OF_35` + 51/51 runtime differential canaries + 88/88 loaded-module witnesses + genuine approval rehash `3738f04a...` MATCH, paired with PR `#564` Run `51734017392` supply `17827139421`, `lib/rum.dll` SHA-256 `8dd2374fa8051f65a244f2bdac6083d9689514dfb7d8dadd14a4c5e743fecf8f`).
  - Superseding artifact `17829771042` is **already privately preserved and verified intact** (`17,444` B, SHA-256 match, `zip_bad = null`, single member `readback.json`).
- **Decision**:
  - Do **not** download `17817731510` from GitHub. Close as `CLOSE_SUPERSEDED_NO_RETRIEVAL_ALLOW_NATURAL_EXPIRY` (metadata-only) and accept natural GitHub Actions expiry at `2026-12-26T02:08:18Z`.

---

## Next Operational Step (Metadata Sync Only)

- `#577` (`docs/diagnostic-adoption-preparation-v1`) may update its cohort summary from `358 preserved + 2 raw HOLD` to `359 preserved + 1 closed-superseded-no-retrieval (0 raw HOLD remaining)` and record `17817275510`'s genuine approval rehash match (`2070d91d...`) on the `roaringbitmap|15` row.
- No workflow dispatch, merge, formal collection, signing, or publication is requested.
