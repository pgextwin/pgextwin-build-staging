# RUM 18.7 exact new-DLL runtime canary — diagnostic only

## Provenance and independent build acceptance

- Prior PR #566, commit `efd31a6ef2aaaefe8626dc7dc666a153ec23c6d8`, workflow `RUM PG18.7 final-ten diagnostic rebuild only`, Run 51734259964 attempt 1, job 159930128571, all fixed job steps matched.
- Artifact 17828785505, `verify-rum-pg18-7-final-ten-rebuild-v1-a1`: 180828 bytes, SHA-256 `4c677852a48dcabea27080f023c3f33b5f200af9c3df1bb55c1a05ca0f9e0d6b`, expires 2027-01-01T05:46:27Z.
- Actual readback.json 347309 bytes, SHA-256 `fce7006634f71dabde3ec84844207693eeca12ebb7c3c86e30d135dcaf7e0356`. Independently verified outer 4/4, inner 11/11, CRC, SHA sums, actual SPDX 11/11 (licenseDeclared PostgreSQL, licenseConcluded NOASSERTION).
- New diagnostic ZIP 95685 bytes, SHA-256 `94189ea7e16e7ae8d98de0ec30a4392a6682055e84f09683b750a824388c51f6`.
- Actual native AMD64 lib/rum.dll 161280 bytes, SHA-256 `8507bbc9621925dc3c1b406d581be5d1af59ecba5cf07a78744d2c9716d8c366`. Independent PE parse: exports 306; postgres imports 183; build receipt reports zero missing. All 15 TUs and link passed on exact EDB PG18.7-4 SDK; required 42 SDK members and 1370 headers retained. Upstream 143 source files, #550 base 21/21 hunks and four postimages, 53 expected unchanged. PG19-specific compatibility patch is not used here.
- Build verdict PASS_TARGET_REBUILD_STATIC_ONLY; actual runtime, suite and canary false; formalBindingCount=0. No previous DLL or another major's SDK is used.
- Prior genuine approval input: `approval-pr566.json`, 1219 bytes, epoch 1798177553, SHA-256 `d60d90e4cb6b3d2944ae1820eec3ff80d727d5e150f93b913089a3d3b42243f7`. **Before dispatch Muse must explicitly confirm SHA-256 of the actual original approval JSON file equals the above receipt pointer.** Merely copying a receipt field is not a genuine approval. The runner validates Muse's separate exact input and records that it did not read the original approval JSON.

## Conditional diagnostic-only GO

Workflow `.github/workflows/fleet-rehearsal.yml`:
- extension = `verify-rum-pg18-7-final-ten-runtime-canary-v1`
- ref = `rehearsal/verify-rum-pg18-7-final-ten-runtime-canary-v1`; expected_commit = exact new draft HEAD
- allow_edb_get = true; allow_prior_artifact = true (only the exact two temporary reads)
- prior_approval_file_sha256 = `d60d90e4cb6b3d2944ae1820eec3ff80d727d5e150f93b913089a3d3b42243f7` (actual file MATCH required, not only recorded pointer)
- sdk_preflight = `v1:verify-rum-pg18-7-final-ten-runtime-canary-v1:<HEAD>:<ISSUED_EPOCH>:<NEW_GENUINE_APPROVAL_FILE_SHA256>:c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347`
- Whole SDK `https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip`, 389514203 bytes, SHA-256 `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347`. Preflight HEAD 200 / exact length / no redirect, true new approval <=900s, queue/active 0, no secrets/variables/environments, branch Run 0, exact OPEN draft unmerged HEAD, artifact live digest/size/expiry exact. One attempt 1 only. Invalid, stale, input-digest or previous-approval substitution denied before read. No old Run replay. Recommended single-lane serial order PG15 -> PG17 -> PG18 after each finished.

## Strict result gates

Real retained new DLL in isolated LocalService, exact SDK and tool/header hash binding, full fixed upstream REGRESS 35/35 exit0 (92 original files unchanged), fixed differential canary 51/51 (31 comparison +20 supplementary), exact distance order, real index/seq+sort, strict verbose lateral plan order keys and rescan groups, normalization/NULL/multi-key/top-k, spill, generic params, HOT+MVCC, cancellation/recovery; same loaded DLL witnesses; owned normal stop, task/firewall/workspace cleanup. Expected PASS_CANARY_AND_UPSTREAM_REGRESS_35_OF_35 with real owned witnesses and cleanupSafe; failure/HOLD does not count. No synthetic or normalized expected output. Raw upstream result/diff is not published. Prior supply alone is not a runtime pass. Newly issued approval for the actual canary must also be independently rehashed when counting.

The owner separated vendor semantic binding from runtime diagnosis. Formal vendor core/build map and optimizer/executor semantic proof remain UNVERIFIED_HOLD; this is not source certification, adapter enablement, product acceptance, release, signing, redistribution approval or merge. No formal binding.

## Candidate-local checks

Independent build actual 27/27; candidate parser of actual ZIP accepted all 11 inner members, all Python AST and workflow YAML parsed, local synthetic fresh-guard identity accepted, 8 invalid/stale/substitution inputs denied. No Windows runtime invoked by candidate author; Muse alone dispatches.
