# RUM 17.12 exact new-DLL runtime canary — diagnostic only

## Provenance and independent build acceptance

- Prior PR #565, commit `54a3c7dfe179e8b58718f2daaf603cd1243f60a0`, workflow `RUM PG17.12 final-ten diagnostic rebuild only`, Run 51734134485 attempt 1, job 159929746273, all fixed job steps matched.
- Artifact 17828746180, `verify-rum-pg17-12-final-ten-rebuild-v1-a1`: 179160 bytes, SHA-256 `80bd26cab14ca26e19de652afb8d702a1bb0db7e7bbd4fa666b2211e089530fc`, expires 2027-01-01T05:45:30Z.
- Actual readback.json 334969 bytes, SHA-256 `ea8ebe439fd60bc15f1a5d9c232f90bcc0d18448364afc479a1d7ce0ce150e94`. Independently verified outer 4/4, inner 11/11, CRC, SHA sums, actual SPDX 11/11 (licenseDeclared PostgreSQL, licenseConcluded NOASSERTION).
- New diagnostic ZIP 95774 bytes, SHA-256 `cbdc3c4d12796b291b57fdc360f916a27668e48f9099710d9255edb9e1c127d6`.
- Actual native AMD64 lib/rum.dll 161280 bytes, SHA-256 `1001d85178eed5334de9e8095ca11969dfbcfdf8844fe83ad2a78e13b5c4fd23`. Independent PE parse: exports 306; postgres imports 184; build receipt reports zero missing. All 15 TUs and link passed on exact EDB PG17.12-4 SDK; required 42 SDK members and 1332 headers retained. Upstream 143 source files, #550 base 21/21 hunks and four postimages, 53 expected unchanged. PG19-specific compatibility patch is not used here.
- Build verdict PASS_TARGET_REBUILD_STATIC_ONLY; actual runtime, suite and canary false; formalBindingCount=0. No previous DLL or another major's SDK is used.
- Prior genuine approval input: `approval-pr565.json`, 1222 bytes, epoch 1798177495, SHA-256 `eca8b12ab4cb048222dd96f9e6f3abe44eafa73f7d1da9d9dbe71c40d7c3ed2b`. **Before dispatch Muse must explicitly confirm SHA-256 of the actual original approval JSON file equals the above receipt pointer.** Merely copying a receipt field is not a genuine approval. The runner validates Muse's separate exact input and records that it did not read the original approval JSON.

## Conditional diagnostic-only GO

Workflow `.github/workflows/fleet-rehearsal.yml`:
- extension = `verify-rum-pg17-12-final-ten-runtime-canary-v1`
- ref = `rehearsal/verify-rum-pg17-12-final-ten-runtime-canary-v1`; expected_commit = exact new draft HEAD
- allow_edb_get = true; allow_prior_artifact = true (only the exact two temporary reads)
- prior_approval_file_sha256 = `eca8b12ab4cb048222dd96f9e6f3abe44eafa73f7d1da9d9dbe71c40d7c3ed2b` (actual file MATCH required, not only recorded pointer)
- sdk_preflight = `v1:verify-rum-pg17-12-final-ten-runtime-canary-v1:<HEAD>:<ISSUED_EPOCH>:<NEW_GENUINE_APPROVAL_FILE_SHA256>:a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`
- Whole SDK `https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip`, 386261230 bytes, SHA-256 `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`. Preflight HEAD 200 / exact length / no redirect, true new approval <=900s, queue/active 0, no secrets/variables/environments, branch Run 0, exact OPEN draft unmerged HEAD, artifact live digest/size/expiry exact. One attempt 1 only. Invalid, stale, input-digest or previous-approval substitution denied before read. No old Run replay. Recommended single-lane serial order PG15 -> PG17 -> PG18 after each finished.

## Strict result gates

Real retained new DLL in isolated LocalService, exact SDK and tool/header hash binding, full fixed upstream REGRESS 35/35 exit0 (92 original files unchanged), fixed differential canary 51/51 (31 comparison +20 supplementary), exact distance order, real index/seq+sort, strict verbose lateral plan order keys and rescan groups, normalization/NULL/multi-key/top-k, spill, generic params, HOT+MVCC, cancellation/recovery; same loaded DLL witnesses; owned normal stop, task/firewall/workspace cleanup. Expected PASS_CANARY_AND_UPSTREAM_REGRESS_35_OF_35 with real owned witnesses and cleanupSafe; failure/HOLD does not count. No synthetic or normalized expected output. Raw upstream result/diff is not published. Prior supply alone is not a runtime pass. Newly issued approval for the actual canary must also be independently rehashed when counting.

The owner separated vendor semantic binding from runtime diagnosis. Formal vendor core/build map and optimizer/executor semantic proof remain UNVERIFIED_HOLD; this is not source certification, adapter enablement, product acceptance, release, signing, redistribution approval or merge. No formal binding.

## Candidate-local checks

Independent build actual 27/27; candidate parser of actual ZIP accepted all 11 inner members, all Python AST and workflow YAML parsed, local synthetic fresh-guard identity accepted, 8 invalid/stale/substitution inputs denied. No Windows runtime invoked by candidate author; Muse alone dispatches.
