# RUM 15.20 exact new-DLL runtime canary — diagnostic only

## Provenance and independent build acceptance

- Prior PR #564, commit `ec69cb6222ca72ebec5dba8ace53e64e283cb2b0`, workflow `RUM PG15.20 final-ten diagnostic rebuild only`, Run 51734017392 attempt 1, job 159929372602, all fixed job steps matched.
- Artifact 17827139421, `verify-rum-pg15-20-final-ten-rebuild-v1-a1`: 184881 bytes, SHA-256 `4e4c23d96ec588a676be0619268ef361a91160041f2065e232867c848b598a29`, expires 2027-01-01T05:44:40Z.
- Actual readback.json 307971 bytes, SHA-256 `4f0e01db0f9f6457ccecf2e445c2f2e66dca1f580abf88a409df8cbb749e605b`. Independently verified outer 4/4, inner 11/11, CRC, SHA sums, actual SPDX 11/11 (licenseDeclared PostgreSQL, licenseConcluded NOASSERTION).
- New diagnostic ZIP 104077 bytes, SHA-256 `59a696a8bdbde982de93a6b19f722ab5d339b39de1ad4ff1dc0d22b5195f207a`.
- Actual native AMD64 lib/rum.dll 180736 bytes, SHA-256 `8dd2374fa8051f65a244f2bdac6083d9689514dfb7d8dadd14a4c5e743fecf8f`. Independent PE parse: exports 306; postgres imports 196; build receipt reports zero missing. All 15 TUs and link passed on exact EDB PG15.20-4 SDK; required 42 SDK members and 1287 headers retained. Upstream 143 source files, #550 base 21/21 hunks and four postimages, 53 expected unchanged. PG19-specific compatibility patch is not used here.
- Build verdict PASS_TARGET_REBUILD_STATIC_ONLY; actual runtime, suite and canary false; formalBindingCount=0. No previous DLL or another major's SDK is used.
- Prior genuine approval input: `approval-pr564.json`, 1222 bytes, epoch 1798177437, SHA-256 `c8e460dca8d59fe326cb2d6e3d6ebcb70b70a3d7ad525ddf99c58822694ae1e3`. Muse confirmed actual original approval JSON SHA-256 MATCH by direct sha256sum on 2026-12-25 14:51 JST. Recheck before dispatch. Merely copying a receipt field is not a genuine approval. The runner validates Muse's separate exact input and records that it did not read the original approval JSON.

## Conditional diagnostic-only GO

Workflow `.github/workflows/fleet-rehearsal.yml`:
- extension = `verify-rum-pg15-20-final-ten-runtime-canary-v2`
- ref = `rehearsal/verify-rum-pg15-20-final-ten-runtime-canary-v2`; expected_commit = exact new draft HEAD
- allow_edb_get = true; allow_prior_artifact = true (only the exact two temporary reads)
- prior_approval_file_sha256 = `c8e460dca8d59fe326cb2d6e3d6ebcb70b70a3d7ad525ddf99c58822694ae1e3` (actual file MATCH required, not only recorded pointer)
- sdk_preflight = `v1:verify-rum-pg15-20-final-ten-runtime-canary-v2:<HEAD>:<ISSUED_EPOCH>:<NEW_GENUINE_APPROVAL_FILE_SHA256>:7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911`
- Whole SDK `https://get.enterprisedb.com/postgresql/postgresql-15.20-4-windows-x64-binaries.zip`, 376090444 bytes, SHA-256 `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911`. Preflight HEAD 200 / exact length / no redirect, true new approval <=900s, queue/active 0, no secrets/variables/environments, branch Run 0, exact OPEN draft unmerged HEAD, artifact live digest/size/expiry exact. One attempt 1 only. Invalid, stale, input-digest or previous-approval substitution denied before read. No old Run replay. Only the PG15 diagnostic lane is covered; PG17/18 are independent and must not be rerun here.

## Strict result gates

Real retained new DLL in isolated LocalService, exact SDK and tool/header hash binding, full fixed upstream REGRESS 35/35 exit0 (92 original files unchanged), fixed differential canary 51/51 (31 comparison +20 supplementary), exact distance order, real index/seq+sort, strict verbose lateral plan order keys and rescan groups, normalization/NULL/multi-key/top-k, spill, generic params, HOT+MVCC, cancellation/recovery; same loaded DLL witnesses; owned normal stop, task/firewall/workspace cleanup. Expected PASS_CANARY_AND_UPSTREAM_REGRESS_35_OF_35 with real owned witnesses and cleanupSafe; failure/HOLD does not count. No synthetic or normalized expected output. Raw upstream result/diff is not published. Prior supply alone is not a runtime pass. Newly issued approval for the actual canary must also be independently rehashed when counting.

The owner separated vendor semantic binding from runtime diagnosis. Formal vendor core/build map and optimizer/executor semantic proof remain UNVERIFIED_HOLD; this is not source certification, adapter enablement, product acceptance, release, signing, redistribution approval or merge. No formal binding.

## Candidate-local checks

Independent build actual 27/27; candidate parser of actual ZIP accepted all 11 inner members, all Python AST and workflow YAML parsed, local synthetic fresh-guard identity accepted, 8 invalid/stale/substitution inputs denied. No Windows runtime invoked by candidate author; Muse alone dispatches.


## Why v2 is needed: #572 actual failure

Run 51735593112, attempt 1, job 159934387303, completed/failure after successful guard and checkout. Artifact 17829275498, 14,906 bytes, SHA-256 `af01d194344444275a01f3bcd9500267984cd572c9933c6e6573a4cfae3ea232`, sole bounded readback 81,081 bytes SHA-256 `165fd8059820e327f73250cb737a11dcdd6ea0bd9597f5e5ab00ba2f86acf6bc` (CRC OK). Exact actual #564 DLL, fixed REGRESS 35/35 exit 0, all outer cleanup true. Differential 14/51: 35 ORDERED_PLAN_UNAVAILABLE, 2 INDEX_DIRECTION. Actual expected Index Scan and loops recorded in the 35; lateral had four actual index loops, four independent Sort loops and all four exact rank/window groups equal before the direction-only gate. MVCC stopped at direction gate. The old bounded receipt proves only that its label was not Forward; it does not disclose the actual alternate label. **No product or remaining canary result is presumed passed.** The actual #572 approval JSON (1163 B, epoch 1798178204) was independently rehashed by Muse at 15:06 JST and MATCH. This confirms the failure's genuine authorization, not success. Previous failed artifact not retrieved in CI; its outer SHA/readback SHA/approval pointer are deny-listed for fresh approval digest substitution.

Fixed RUM source (retained tar) `src/rumutil.c` SHA-256 `12b114ced270036bee1c9b0ecfdfa99efe5a09c3981cae04f61813dcf6c2d168`: lines 118-120 declare amcanorder=false, amcanorderbyop=true, amcanbackward=false. PG15's actual planner label may be NoMovement; source flag facts alone are not a vendor executor contract. The revision accepts that **exact literal only** on PG15 if the same querying backend independently proves actual own-fixture index AM rum, can_order false, index_scan true, backward_scan false and order operators in that exact index's opfamilies. It rejects Backward, absent, unknown and wrong-type direction, wrong AM or missing catalog proof. No physical-forward claim is made for NoMovement; it represents only a non-backward operator-order path. Exact ascending result order remains independently compared.

Only expected plan representation/path-gate exceptions enter complete revalidation of the same captured rows and plans (no query rerun). Exact index/relation, executed loop count, full order-key sequence/list/scalar, no ancestor Sort/Gather (or suffix sort rescue), mandatory independent Seq Scan plus executed exact Sort with no same-relation index, exact rank/window membership, spill etc. retain their strict gates; zero-window case unchanged. Wrong key order, wrong index, unknown direction, incorrect rank or missing evidence must fail. The fixed 31-pair manifest, fixed rank adapter, fixed upstream runner, 92 fixture files and all expected bytes are unchanged. The only behavior change is the PG15-aware diagnostic harness; source patch, SDK, built artifact and native DLL remain identical to #572. The resulting runtime record includes direction type/known literal and bounded enum/hash as well as actual catalog evidence; if this PG15 label is not NoMovement or Forward, report the actual bounded fact and HOLD rather than claiming pass or guessing another representation.

Candidate local mock tests only: 25 direction/plan/rank assertions; actual prior build artifact validator inner 11/11; Python AST/YAML and 8 synthetic fresh-guard denials. They do not imply actual Windows canary success. No new raw failure output or vendor core GET performed.

