# RUM PG16.16 — integrated limited-B real ABI preflight (diagnostic only)

**Conditional GO for the single ABI-preflight workflow ONLY, not for corrected-RUM runtime/REGRESS/product acceptance.** The five outstanding RUM slots still HOLD_NOT_RUN. The workflow reads the pinned old diagnostic artifact only as a static comparator and the exact official same-version EDB SDK, inspects header/tool/PE facts, then compile/links an unexecuted interface probe against the actual SDK. It does not build/execute/install rum.dll, run initdb/pg_ctl/psql, run a database or suite, dispatch another job, or collect public raw compiler logs. No actual product acceptance, formal collection, publication, signing or merge. The new .PROPOSAL.patch remains inert. Existing branches/PRs/expected/adapter unchanged.

## Single integrated implementation

Based on #541 and #536, adopt narrow complete enumeration B, never general coercibility as a proof of a complete candidate set. In #536 retain exact target COMPOSITE member and supported storage proof; one EVERYTHING driver for the verified plain tsvector column, no qualifier extraction/pruning on this affected path, forward regular scan only, no fuzzy reduction, all original order slots with actual typed float4/float8 lower bound, actual order member/sort family checks, all candidate TIDs receive both exact qualifier and order rechecks, equal internal bounds + TID tie comparator, source-based explicit query/method decoding. Broad #529 binary-coercion / compatible-qualifier pruning remains unadopted: type compatibility alone does not prove that pre-executor qualification preserves a superset, and rechecking returned rows cannot restore omitted candidate TIDs. #533 earlier Variant A is superseded. #531 is older #529-branch supply and not evidence of this implementation.

Adopt #538 five directions concretely:
1. Prevent fuzzy reduction on exact route (no broad unproved WHERE-only fallback).
2. Preserve every order slot and use complete enumeration on the target; all rechecks already forced. Integrate `entry->matchSortstate != NULL` regular-scan choice to protect collected normal scan streams (requires separate ordinary-path test).
3. Exact float_ops sort family/proc/typed bounds. No unverified integer/pseudo families. Vendor planner ASC NULLS LAST, comparator and executor correctness still required.
4. Cheap type-shape check before extension identity; no normal-path pg_depend lookup or per-order slot allocation; missing subtype only through concrete exact declaration and verified named type/member/header; valid conflicting subtype rejected. Reject pseudo order declarations on exact recheck path (no generic IsBinaryCoercible). Decode query/method without retaining an unused TSQuery copy after inspection; no attempt to reimplement score. Legacy ordinary paths remain existing behavior except the materialized-entry scan fix.
5. No adapter registration. Real patch-based rebuild and canary only on later distinct reviewed branch. Formal product acceptance no.

Integrated patch is `extensions/rum/patches/rum-composite-all-candidates-abi-preflight.PROPOSAL.patch` 23808 bytes, SHA256 1688c1c0a1dff444c51bbda858ebd43c3ce70c940e820f42e8a146426631c918. Applied in memory to actual fixed RUM 1.3.15 tar (558950 bytes, SHA256 2f8d691ae675c8caaaefe20b67c14a0c3976b45b7b3b32f1e1f450050094041b, d66640112d88572d21dc93ff873cafe3b11c9521), exact 17/17 hunks. The existing PG19 compatibility patch (blob 2962088b387d71f54b3a0daae855c882b24fcb0b) applies 35/35 after this proposal; reverse order 35+17 yields identical ten affected postimages. Source members and pre/postimage hashes in ci/pin.json. No source archive, vendor headers, old raw artifact, or binary embedded in Git. Implementation not built or executed here; source-only proposal.

## Workflow / approved read-only input scope

Workflow path `.github/workflows/fleet-rehearsal.yml` (existing dispatch workflow ID/path; new branch-specific manual definition), display name **RUM PG16.16 ABI preflight only**, ref `rehearsal/verify-rum-pg16-16-abi-preflight-v1`, exact scope the same without rehearsal/. One Windows-2022 AMD64 github-hosted job, attempt1. No automatic event. Reuses #186 guard semantics before checkout/inputs, source-bound pinned actions, read-only permissions, fresh 900s capsule, strict job/step/artifact provenance and archive safeguards. Two independent approved origins only:
- artifact 17816528386 from #531 Run 51706150706 job 159838997612 HEAD ffd168ed8806dcadc7ebdea7700148e394620a6b, size 92,469B, digest 067c9b8ff4e178edb5494df6b9deb2efb68d8a93fdd4228728d19ed438eae15b, expiry 2027-01-01T02:05:48Z. Verify actual sole fixed outer/inner members, SHA256SUMS, SPDX, package identity, AMD64 DLL and original license. Static comparison; never load the old DLL.
- EDB `postgresql-16.16-4-windows-x64-binaries.zip`, 378,074,150B SHA256 0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96. Same pinned HTTPS no redirect GET, full exact bytes and member bounds, canonical paths, case collisions rejected. Verify actual SDK tools (no invocation) and unique libpq member, header subtree / 39 needed member paths including server headers, generated catalogs and import library/executable, hash actual extracted bytes. Rehash necessary files after probe. Only these origins; no network-accessing build/install/package fetch.

Muse must ensure live exact draft/ref/head, branch Run0, active/queued0 across all lanes, secrets/variables/environments0, prior artifact unexpired digest+size and own successful job roster correct, EDB HEAD 200 exact length no redirect. Create individual genuine approval file expressly for old artifact **static only**, EDB temporary GET/SDK inspection and local unexecuted MSVC ABI probe; metadata-only readback may be attached to public staging artifact; raw ZIP/executable/log not exposed. Rehash actual file (not any input digest); use fresh 900s capsule. Workflow inputs:
```
extension = verify-rum-pg16-16-abi-preflight-v1
expected_commit = EXACT_NEW_HEAD
allow_edb_get = true
allow_prior_artifact = true
sdk_preflight = v1:verify-rum-pg16-16-abi-preflight-v1:EXACT_NEW_HEAD:ISSUED_EPOCH:APPROVAL_FILE_SHA256:0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96
```
No allow_pgtap_artifact input. Deny any wrong identity/alternative origin, stale/replayed approval or missing external supply. Muse alone dispatches. No old run replay.

## Receipt and unresolved runtime gate

`PASS_ABI_PREFLIGHT_ONLY` means old static package and actual SDK intake matched, real MSVC header/interface compile and actual import-library link passed with matching SDK version 160016, AMD64 probe PE, required actual import/export facts recorded, cleanupSafe=true. It is **not** the integrated proposal's actual build or anything about runtime. Inspect selected compiler/link/dumpbin paths and SHA/version, SDK header roster hash and required individual members, generated headers, import lib/PE export table comparisons and exact synthetic compile/link evidence. Failure is HOLD_NOT_RUN with bounded stage/type/code. No raw outputs published; receipt has metadata and SHA only. Old missing import symbols describe old comparison, not new proposal results. Actual test compiler cannot prove semantic planner/executor or candidate completeness. If any real symbol/member absent/unverified, explicit HOLD instead of stubs or skipping. PowerShell executable/runtime not available on local read-only preparation environment; actual Windows workflow remains unrun. JSON and Python AST/YAML/guard/static source checks only.

Separate later full PG16 canary gate:
- Existing original RUM tar privately held, transfer exact bytes to approved new build lane; CI needs artifact/zip identity for that original, never a public raw pack by accident. Use ci/pin.json sourceMembers and proposed postimages for exact apply; full 15 C translation units/headers unchanged outside patch, real EDB version + MSVC with exact output import/export provenance. No #531 reused as new output.
- Supply exact matching vendor core/PG16.16-4 source/build-map proof (not just upstream REL_16_16), with optimizer pathkeys ASC NULLS LAST, executor actual order/qual recheck and queue/visibility/HOT contracts. Required paths and import/export APIs enumerated in #540. Place private owned input/core/build-map.json plus source tree, actual SDK/toolchain metadata, and new package output in input/rebuild/. Receipt from this preflight can provide headers/import libs/export evidence, not vendor source mapping.
- Fixed canary setup and plan in #540 head e9a51572d7acfd868f0eb3083e4b34c83f5e84fe retain 2048 rows and 28 exact paired cases + five actual lifecycle/resource stages. Add explicit stock negative + positive predicate with affected composite order to exercise matchSortstate change, normal mixed tsquery/composite keys, actual generic runtime rescan. Require real IndexScan OrderBy prefix vs same-snapshot SeqScan + exact Sort; suffix/tie incremental sort proper; no full Sort rescuing affected prefix. All candidate coverage, typed exact distance/order/top-k/NULL, same-backend rebuilt loaded DLL SHA, normal path/resource/cancel/cleanup. Original nullable query-field de-toast-before-null-check in rum_ts_utils.c:2133 must be independently tested both routes without claiming known error prior to measurement.
- Exact upstream 35/35 (ci/pin.json 92 original members verified previously: 35 SQL, 51 applicable expected, 4 data, LICENSE/Makefile; separate ISOLATION not counted). No expected modifications/skips or fabricated pass. New exact independent approval and new separate runnable workflow after enough supply, then PG19 with checked compatibility stack and PG15/17/18 independently.

The count remains diagnostic286/296, repair10, formal0/296 until actual patched runtime and original suite independent acceptance. This PR changes only its own branch and is not a release.

## RUM retained upstream LICENSE


```
RUM is released under the PostgreSQL License, a liberal Open Source license, similar to the BSD or MIT licenses.

Portions Copyright (c) 2015-2025, Postgres Professional
Portions Copyright (c) 1996-2017, PostgreSQL Global Development Group
Portions Copyright (c) 1994, The Regents of the University of California

Permission to use, copy, modify, and distribute this software and its documentation for any purpose, without fee, and without a written agreement is hereby granted, provided that the above copyright notice and this paragraph and the following two paragraphs appear in all copies.

IN NO EVENT SHALL POSTGRES PROFESSIONAL BE LIABLE TO ANY PARTY FOR DIRECT, INDIRECT, SPECIAL, INCIDENTAL, OR CONSEQUENTIAL DAMAGES, INCLUDING LOST PROFITS, ARISING OUT OF THE USE OF THIS SOFTWARE AND ITS DOCUMENTATION, EVEN IF POSTGRES PROFESSIONAL HAS BEEN ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

POSTGRES PROFESSIONAL SPECIFICALLY DISCLAIMS ANY WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. THE SOFTWARE PROVIDED HEREUNDER IS ON AN "AS IS" BASIS, AND POSTGRES PROFESSIONAL HAS NO OBLIGATIONS TO PROVIDE MAINTENANCE, SUPPORT, UPDATES, ENHANCEMENTS, OR MODIFICATIONS.
```

