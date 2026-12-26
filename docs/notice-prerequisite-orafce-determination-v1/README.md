# NOTICE Prerequisite Determination (+1): `orafce` (`orafce/orafce` `4.17.3` vs `4.17.4` / `pgextwin/build#1052`)

- **Status**: Directly reviewable Draft PR (**NOTICE-prerequisite determination only** / `DETERMINATION_READY_FOR_OWNER_DECISION`)
- **Molecule Increment**: `+1` NOTICE-prerequisite item (`orafce` determination across the 5 slots `orafce|15`, `orafce|16`, `orafce|17`, `orafce|18`, `orafce|19` within the 83-frame NOTICE scope)
- **Scope & Non-Overlap**:
  - Distinct from `#1021` (`rehearsal/orafce-4-17-4-candidate-1052-repair-v1`), which audited and supplied the 8-line adapter pin repair for earlier `pgextwin/build#1052` HEAD `383a6cb952c317272f5059d560e89ae1da8b1c9c`.
  - Distinct from `#977` (upstream outreach preparation for `orafce/orafce` `v4.17.3`).
  - Does **not** restart or modify any `#930`-bound NOTICE ready batch (including `#954`) and does **not** touch bridge `#1033`.
- **Non-Execution Guard**: No formal catalog inclusion, no publication, no signing, no merging, no `workflow_dispatch`, no actual upstream send, no repository mutation, no private master transcription, and no personal email addresses.

## 1. Public Primary-Source Comparison (`4.17.3` Baseline vs `4.17.4` Candidate)

| Attribute | `pgextwin/build` `main` Baseline (`4.17.3`) | Open Candidate `pgextwin/build#1052` (`4.17.4`) | Parity / Determination |
| --- | --- | --- | --- |
| Upstream repository | `orafce/orafce` | `orafce/orafce` | Identical |
| Upstream ref / version | `VERSION_4_17_3` / `4.17.3` | `VERSION_4_17_4` / `4.17.4` | Patch release (`2026-12-26T11:08:48Z`) |
| Upstream commit | `c03eefe5fcfe59c4a5b564676be3ffb33e191e5d` | `273288a02a6996882ff1b32b325241e9c85fc861` | Audited in `#1021` & `build#1052` |
| Candidate PR HEAD | N/A (`main`) | `d2f6710d1b4e31255fc3c03c51eda9e2d96464a2` (`OPEN`, `MERGEABLE`) | 9/9 CI checks `COMPLETED / SUCCESS` |
| PostgreSQL majors | `15, 16, 17, 18, 19` | `15, 16, 17, 18, 19` | Identical (5 slots) |
| SQL `default_version` | `4.17` | `4.17` | Identical |
| Distribution kind | `dll-sql` (MSVC x64) | `dll-sql` (MSVC x64) | Identical |
| License SPDX | `0BSD` ("Zero Clause BSD") | `0BSD` ("Zero Clause BSD") | Identical |
| `LICENSE` file bytes / SHA-256 | 713 bytes / `d4896998c79c09e70cf3404ad6c6b5451b366e049b3f7dc989019e5f86182aeb` | 713 bytes / `d4896998c79c09e70cf3404ad6c6b5451b366e049b3f7dc989019e5f86182aeb` | **Exact 4-way match** (local `LICENSE`, `4.17.3/LICENSE`, `4.17.4/LICENSE`, `4.17.4/COPYRIGHT.orafce`) |
| Upstream `NOTICE` file | None (`LICENSE` + `COPYRIGHT.orafce` only) | None (`LICENSE` + `COPYRIGHT.orafce` only) | **No new NOTICE obligation** |
| `pgextwin` patches | None | None | Identical |

### Primary Source URLs
1. `https://github.com/pgextwin/build/blob/main/extensions/orafce/extension.json`
2. `https://github.com/pgextwin/build/pull/1052`
3. `https://github.com/orafce/orafce/releases/tag/VERSION_4_17_3`
4. `https://github.com/orafce/orafce/releases/tag/VERSION_4_17_4`
5. `https://github.com/orafce/orafce/blob/VERSION_4_17_4/LICENSE`
6. `https://github.com/orafce/orafce/blob/VERSION_4_17_4/COPYRIGHT.orafce`

## 2. NOTICE-Prerequisite Determination & Owner Decision Options

### License / NOTICE Verdict
- **Zero license or NOTICE regression**: Both `VERSION_4_17_3` and `VERSION_4_17_4` carry the exact same 713-byte `0BSD` (`Zero Clause BSD`) `LICENSE` and `COPYRIGHT.orafce` (`sha256: d4896998c79c09e70cf3404ad6c6b5451b366e049b3f7dc989019e5f86182aeb`), with no `NOTICE` file and no new third-party attribution requirement.
- **CI Readiness of `pgextwin/build#1052`**: All 9 checks (`resolver`, `Windows package contract`, `Offline signed package route regression`, and `Selective extension CI (orafce)` for PostgreSQL 15, 16, 17, 18, and 19 on Windows x64) completed with `SUCCESS` on HEAD `d2f6710d1b4e31255fc3c03c51eda9e2d96464a2`.

### Actionable Owner Options (Binary Choice)
- **Option A — Hold `4.17.3` for the 83-frame NOTICE closure wave (Recommended for minimal churn)**:
  - Keep `orafce|15..19` pinned to `VERSION_4_17_3` (`c03eefe5fcfe59c4a5b564676be3ffb33e191e5d`) for the 83-frame NOTICE closure scope, avoiding mid-flight candidate churn.
  - Land `pgextwin/build#1052` (`4.17.4`) in the subsequent routine release wave.
- **Option B — Adopt `4.17.4` before NOTICE closure**:
  - Merge `pgextwin/build#1052` (`d2f6710d1b4e31255fc3c03c51eda9e2d96464a2`, `VERSION_4_17_4` / `273288a02a6996882ff1b32b325241e9c85fc861`) first, then regenerate the 5 `orafce|15..19` NOTICE-closure inputs against `4.17.4` (no license/NOTICE change required; `0BSD` SHA-256 is identical).

## 3. Offline Verification Test

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/notice-prerequisite-orafce-determination-v1/test_orafce_notice_prerequisite.py
```
