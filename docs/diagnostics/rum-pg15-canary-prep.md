# RUM 15.20 exact new-DLL runtime canary — diagnostic only

## Provenance and independent build acceptance

- Prior PR #564, commit `ec69cb6222ca72ebec5dba8ace53e64e283cb2b0`, workflow `RUM PG15.20 final-ten diagnostic rebuild only`, Run 51734017392 attempt 1, job 159929372602, all fixed job steps matched.
- Artifact 17827139421, `verify-rum-pg15-20-final-ten-rebuild-v1-a1`: 184881 bytes, SHA-256 `4e4c23d96ec588a676be0619268ef361a91160041f2065e232867c848b598a29`, expires 2027-01-01T05:44:40Z.
- Actual readback.json 307971 bytes, SHA-256 `4f0e01db0f9f6457ccecf2e445c2f2e66dca1f580abf88a409df8cbb749e605b`. Independently verified outer 4/4, inner 11/11, CRC, SHA sums, actual SPDX 11/11 (licenseDeclared PostgreSQL, licenseConcluded NOASSERTION).
- New diagnostic ZIP 104077 bytes, SHA-256 `59a696a8bdbde982de93a6b19f722ab5d339b39de1ad4ff1dc0d22b5195f207a`.
- Actual native AMD64 lib/rum.dll 180736 bytes, SHA-256 `8dd2374fa8051f65a244f2bdac6083d9689514dfb7d8dadd14a4c5e743fecf8f`. Independent PE parse: exports 306; postgres imports 196; build receipt reports zero missing. All 15 TUs and link passed on exact EDB PG15.20-4 SDK; required 42 SDK members and 1287 headers retained. Upstream 143 source files, #550 base 21/21 hunks and four postimages, 53 expected unchanged. PG19-specific compatibility patch is not used here.
- Build verdict PASS_TARGET_REBUILD_STATIC_ONLY; actual runtime, suite and canary false; formalBindingCount=0. No previous DLL or another major's SDK is used.
- Prior genuine approval input: `approval-pr564.json`, 1222 bytes, epoch 1798177437, SHA-256 `c8e460dca8d59fe326cb2d6e3d6ebcb70b70a3d7ad525ddf99c58822694ae1e3`. **Before dispatch Muse must explicitly confirm SHA-256 of the actual original approval JSON file equals the above receipt pointer.** Merely copying a receipt field is not a genuine approval. The runner validates Muse's separate exact input and records that it did not read the original approval JSON.

## Conditional diagnostic-only GO

Workflow `.github/workflows/fleet-rehearsal.yml`:
- extension = `verify-rum-pg15-20-final-ten-runtime-canary-v1`
- ref = `rehearsal/verify-rum-pg15-20-final-ten-runtime-canary-v1`; expected_commit = exact new draft HEAD
- allow_edb_get = true; allow_prior_artifact = true (only the exact two temporary reads)
- prior_approval_file_sha256 = `c8e460dca8d59fe326cb2d6e3d6ebcb70b70a3d7ad525ddf99c58822694ae1e3` (actual file MATCH required, not only recorded pointer)
- sdk_preflight = `v1:verify-rum-pg15-20-final-ten-runtime-canary-v1:<HEAD>:<ISSUED_EPOCH>:<NEW_GENUINE_APPROVAL_FILE_SHA256>:7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911`
- Whole SDK `https://get.enterprisedb.com/postgresql/postgresql-15.20-4-windows-x64-binaries.zip`, 376090444 bytes, SHA-256 `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911`. Preflight HEAD 200 / exact length / no redirect, true new approval <=900s, queue/active 0, no secrets/variables/environments, branch Run 0, exact OPEN draft unmerged HEAD, artifact live digest/size/expiry exact. One attempt 1 only. Invalid, stale, input-digest or previous-approval substitution denied before read. No old Run replay. Recommended single-lane serial order PG15 -> PG17 -> PG18 after each finished.

## Strict result gates

Real retained new DLL in isolated LocalService, exact SDK and tool/header hash binding, full fixed upstream REGRESS 35/35 exit0 (92 original files unchanged), fixed differential canary 51/51 (31 comparison +20 supplementary), exact distance order, real index/seq+sort, strict verbose lateral plan order keys and rescan groups, normalization/NULL/multi-key/top-k, spill, generic params, HOT+MVCC, cancellation/recovery; same loaded DLL witnesses; owned normal stop, task/firewall/workspace cleanup. Expected PASS_CANARY_AND_UPSTREAM_REGRESS_35_OF_35 with real owned witnesses and cleanupSafe; failure/HOLD does not count. No synthetic or normalized expected output. Raw upstream result/diff is not published. Prior supply alone is not a runtime pass. Newly issued approval for the actual canary must also be independently rehashed when counting.

The owner separated vendor semantic binding from runtime diagnosis. Formal vendor core/build map and optimizer/executor semantic proof remain UNVERIFIED_HOLD; this is not source certification, adapter enablement, product acceptance, release, signing, redistribution approval or merge. No formal binding.

## Candidate-local checks

Independent build actual 27/27; candidate parser of actual ZIP accepted all 11 inner members, all Python AST and workflow YAML parsed, local synthetic fresh-guard identity accepted, 8 invalid/stale/substitution inputs denied. No Windows runtime invoked by candidate author; Muse alone dispatches.
