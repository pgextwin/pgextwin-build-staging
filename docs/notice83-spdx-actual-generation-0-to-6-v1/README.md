# NOTICE 83-Slot SPDX 2.3 Actual Generation (0/83 -> 6/83)

**Draft only · no formal catalog inclusion · no publication · no signing · no merge · no upstream sending · no `#930` NOTICE-bound ready batch restart.**

## Numerator Advancement

- **NOTICE SPDX actual generation:** **0/83 -> 6/83 (+6)**
- **Prerequisite anchor:** PR `#1068` (`af20d259ef34d90cb84f559520a789fba5525d9a`, 83-slot frozen input) + PR `#1064` (`orafce` determination)
- **Frozen candidate HEAD:** `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (`pgextwin/private-prep`, `refs/heads/candidate/final-296-v1`)
- **Generator & validator:** Official pinned Anchore Syft `1.54.1` (`syft_1.54.1_linux_amd64.tar.gz`, SHA-256 verified against `syft_1.54.1_checksums.txt`) and unmodified `scripts/validate-sbom.py` (`--expected-tool-version 1.54.1`).
- **No fabrication:** Only the **6** slots that already have a real completed `095ebfc6` unsigned diagnostic package ZIP and readback receipt in `pgextwin/private-prep` were generated. The remaining **77/83** slots have no `.spdx.json` generated and are explicitly separated in `notice83-spdx-actual-generation-manifest.json`.

## Actually Generated Slots (6/83)

All 6 unmodified `unsigned-inner.zip` payloads were scanned with Syft `1.54.1`, passed unmodified `scripts/validate-sbom.py`, and matched 13/13 `#1068` declared NOTICE delta bytes and SHA-256 digests.

| Slot | Version | Source Run | Package Artifact | Inner ZIP Bytes | Inner ZIP SHA-256 (prefix) | Generated SPDX Sidecar | #1068 Deltas | `validate-sbom.py` |
| --- | --- | ---: | ---: | ---: | --- | --- | :---: | :---: |
| `pg_cron|16` | `1.6.8` | `51957702269` | `17915970930` | `106309` | `f7752c418f0f9412...` | `spdx/pg_cron-1.6.8-pg16-windows-x64.spdx.json` (`3009 B`, `c75a9091c1e434f4...`) | 3/3 | PASS |
| `orafce|15` | `4.17.3` | `51967141901` | `17920005323` | `184163` | `0da70aa394932aa4...` | `spdx/orafce-4.17.3-pg15-windows-x64.spdx.json` (`2390 B`, `3036e04367ed44ce...`) | 2/2 | PASS |
| `orafce|16` | `4.17.3` | `51967366272` | `17919154381` | `184206` | `bea135411d73a41e...` | `spdx/orafce-4.17.3-pg16-windows-x64.spdx.json` (`2390 B`, `a87dcb8c6a0d9245...`) | 2/2 | PASS |
| `orafce|17` | `4.17.3` | `51967600329` | `17919876599` | `184227` | `aac253f6009cbf02...` | `spdx/orafce-4.17.3-pg17-windows-x64.spdx.json` (`2390 B`, `82c0f12754ab3ae4...`) | 2/2 | PASS |
| `orafce|18` | `4.17.3` | `51967780115` | `17919367355` | `184353` | `129e9c4622a7f40a...` | `spdx/orafce-4.17.3-pg18-windows-x64.spdx.json` (`2390 B`, `4ce6024c2333f033...`) | 2/2 | PASS |
| `orafce|19` | `4.17.3` | `51968000236` | `17919333804` | `184978` | `3d7d02b78e0720da...` | `spdx/orafce-4.17.3-pg19-windows-x64.spdx.json` (`2390 B`, `a882afee8b64b5f5...`) | 2/2 | PASS |

Full SHA-256 digests (outer archive, inner ZIP, readback JSON, `.zip.sha256` sidecar, and `.spdx.json` sidecar) are recorded in `notice83-spdx-actual-generation-manifest.json`.

## Missing Slots Not Generated (77/83)

Across all 18 completed workflow runs on frozen candidate HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` in `pgextwin/private-prep` (12 non-NOTICE bridge/witness runs for `pgfr_analyze`, `pgfr_record`, `timeseries` plus the 6 NOTICE runs above), the following **77** slots have no real `095ebfc6` package ZIP or readback receipt yet and therefore have **no** SPDX output generated:

| Extension | Missing Count | PG Majors | Reason Code | Explanation |
| --- | ---: | --- | --- | --- |
| `h3` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `http` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `hypopg` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `odbc_fdw` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `pg_cron` | 4 | PG15, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP/readback yet in `pgextwin/private-prep` (PG15/17/18 are listed as bridge cron reuse-only projections in #1068, not yet built on `095ebfc6`). |
| `pg_hint_plan` | 3 | PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `pg_show_plans` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `pg_squeeze` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `pg_stat_monitor` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `pg_tle` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `pglogical` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `pgmq` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `pgq` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `pldebugger` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `roaringbitmap` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |
| `set_user` | 5 | PG15, PG16, PG17, PG18, PG19 | `NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` | No completed `095ebfc6` single-slot package ZIP or readback receipt yet in `pgextwin/private-prep`. |

## Offline Verification

```sh
PYTHONDONTWRITEBYTECODE=1 python3 docs/notice83-spdx-actual-generation-0-to-6-v1/test_notice83_spdx_actual_generation.py
```

Verifies:
1. Exact 83-slot partition (`6` generated + `77` missing = `83`, zero overlap, `0/83 -> 6/83`).
2. Every generated `.spdx.json` under `spdx/` matches its recorded byte length and SHA-256, conforms to SPDX 2.3 (`SPDX-2.3`, `CC0-1.0`, `SPDXRef-DOCUMENT`, `Tool: syft-1.54.1`, `Organization: pgextwin`, valid `documentNamespace`, `DESCRIBES` relationship, matching root package name/version/SHA-256).
3. Zero fabricated SPDX files for the 77 missing slots (exactly 6 files in `spdx/`).
4. Governance flags (`formalBindingCount == 0`, draft-only, unsigned, unpublished) and zero private-master forbidden strings, local temporary paths, or personal email addresses.
