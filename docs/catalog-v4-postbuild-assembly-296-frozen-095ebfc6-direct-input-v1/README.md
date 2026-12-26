# Frozen `095ebfc6` 296-Slot Post-Build Catalog-v4 & Release-Manifest Assembly Direct Input (`0/296 -> 296/296`)

## Numerator Impact
- **Frozen-`095ebfc6` 296-slot post-build catalog-v4 & release-manifest assembly direct-input coverage**: **`0/296 -> 296/296` (+296)** across all **63 extensions** (PG15–19).
- **Formal counters (unchanged)**: `formalCatalogInclusionCount = 0/296`, `formalPublishedCount = 0/296`, `formalSignedCount = 0/296`, `formalCombinationCount = 0/296`.

## Purpose & Non-Duplication
Downstream of the pre-run execution sequence (`#1086`), per-cohort frozen recipe inputs (`#1075`/`#1076`/`#1079`/`#1084`), and 28-edge bridge dependency graph (`#1082`), this pack provides Muse's **post-build catalog-v4 & release-manifest assembly direct input** for every one of the 296 frozen `095ebfc6` slots:
- Exact frozen upstream identity (`host`, `repository`, `ref`, `commit`, `version`) and recipe/manifest/tree/SDK SHA-256 pins directly from frozen `095ebfc6` `effective-recipes.json`.
- Expected Windows x64 package asset stems, NOTICE/SPDX 2.3 attachment requirements (83 NOTICE slots vs. 213 non-NOTICE slots), bridge provider/SDK dependencies (12 consumer slots from `#1082`), and explicit `HOLD-OWN-01` Policy A formal-inclusion gate on `timeseries|15..18`.
- Strict post-build ingest placeholders (`packageZipSha256`, `readbackReceiptSha256`, `spdx23SbomSha256`, `authenticodeSignatureStatus = UNSET_PROHIBITED_UNTIL_OWNER_SIGNING`) so zero output hashes or signatures are ever fabricated prior to genuine `095ebfc6` execution and owner signing.
- Complete 63-extension catalog-v4 rollup table in `catalog-v4-postbuild-assembly-296-frozen-095ebfc6-summary.json`.

## Frozen Candidate Anchors (`pgextwin/private-prep`, `refs/heads/candidate/final-296-v1`)
- **Frozen HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f`
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **`slot-plan.json` SHA-256**: `bf0adbee37d54c3b7003dc15a52a83e924c83f40174eb878b2c67042cda332fa`
- **`common_candidate_files_sha256`**: `43eada5572f3f4037ea263743fa50dcc267f22ccd224ea07ef3d2fa7942de7be`
- **Assembly JSONL SHA-256**: `3b4eb31ac677c8669d9e521e5a325cf587ea659c6116eb9fd1b4254617334da1`

## Expected SDK Pins by PostgreSQL Major Version

| PG Major | PG Version | Slots | Expected SDK SHA-256 | Expected SDK Bytes |
|---|---|---:|---|---:|
| PG15 | `15.20` | 59 | `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911` | 376,090,444 |
| PG16 | `16.16` | 61 | `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96` | 378,074,150 |
| PG17 | `17.12` | 61 | `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08` | 386,261,230 |
| PG18 | `18.7` | 62 | `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347` | 389,514,203 |
| PG19 | `19.0` | 53 | `f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80` | 68,540,492 |

## Governance & Offline Verification
- No formal catalog inclusion, publication, signing, merging, workflow dispatch, upstream sending, or `#930` NOTICE-bound ready batch restart is performed.
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/catalog-v4-postbuild-assembly-296-frozen-095ebfc6-direct-input-v1/test_catalog_v4_postbuild_assembly_296.py
```
