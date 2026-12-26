# True blockers · 3/6 technically closed, Step 5 on hold

Muse · 2026-12-26 14:28 JST · staging draft only

The change from [#821](https://github.com/pgextwin/pgextwin-build-staging/pull/821) is **2/6 → 3/6**. The new closure covers the technical data input in [#844](https://github.com/pgextwin/pgextwin-build-staging/pull/844). **Two technical holds still block 5/6.** Owner decision 0/1, formal NOTICE 0/83, connected bridge closure 0/28 and formal binding 0/296 remain unchanged. No dispatch, merge, promotion, signing or publication.

| Hold | Verdict | Blocks technical 5/6 | Evidence |
|---|---|---|---|
| HOLD-DATA-01 | Closed previously | No | Run 51808551945, artifact 17857825772. Rehashed all nine HOST9 receipts against #821 and confirmed deletion flags. |
| HOLD-LIVE-02 | Closed previously | No | Run 51810712634, artifact 17858506165. Rehashed PGPORT readback, verified netsh, bind on 15432, PostgreSQL start, stop and cleanup. |
| HOLD-DATA-02 | **Closed for technical data supply (+1)** | No | All 83 original pairs, 83 generated checksum/SPDX pairs accepted and all 113 historical differences accounted for. Full component result below remains HOLD. |
| HOLD-IMPL-03 | Open | **Yes** | #842 present. #847 and #850 changes absent at the observed HEAD. Connected review still expects a different archive layout. |
| HOLD-LIVE-01 | Open | **Yes** | 14/14 bounded witnesses passed. All 24 #814 originals checked at the artifact level. No connected approval and package proof across the 28 edges. |
| HOLD-OWN-01 | Open, owner only | No | #844 packet 1/1, decision 0/1. No option or Policy A signoff selected. |

The [decision record](true-blockers-6-rejudgment.json) pins staging PRs, candidate blobs, original receipt references and SHA-256s. The observed private candidate was `candidate/final-296-v1` at `3525b403ee04f0a4150b42670fbd0a0f23b75715`. Each result below belongs to its recorded Run and HEAD.

## Data supplied and independently checked

#837 had already reached 83 private pairs. The ready batches ending in #866, #870 and #871 reached 78, 79 and 83. No ready increment is claimed here. The additional evidence is actual generation and verification of both sidecars on every unmodified native inner ZIP, the remaining technical input specified by #844. The [verification ledger](notice-verification.csv) identifies the original outer ZIP, readback, inner ZIP, recipe and generated files by digest.

| Native producer HEAD | Slots | Run references |
|---|---:|---|
| `1c802371c2e90be2692bbc610397e9fb5ec83824` | 15 | orafce, pg_stat_monitor and h3 PG15–19, from 51879952850 through 51882162485 |
| `2f31be10fdd3cdfe8a2e34611d7f88e33ea52b10` | 64 | pgmq through pg_tle, from 51891904448 through 51900617835 |
| `3525b403ee04f0a4150b42670fbd0a0f23b75715` | 4 | HTTP PG15/17/18/19, 51901017657, 51901509462, 51901696540, 51901916578 |

For private reproduction, select the successful attempt-one artifacts in the ledger. Check the GitHub archive digest and CRC, then the readback Run, HEAD, slot, package length and SHA-256. Use the #829 lock's transport names and its generation path with pinned Syft 1.54.1. Keep the inner bytes unchanged. For this observation all 83 passed the SPDX root, checksum, unchanged `validate-sbom.py` and #664 `verify_checksum_and_spdx` checks. SPDX file digests identify this generation only. All files containing originals or generated SPDX stay private.

**Separate #664 component result — HOLD, exit 2.** With the exact #601 lock, 17 baseline and 17 selected manifests, 33 sources, pinned retained index and 83 rehashed retained release ZIPs, all 163 deltas matched and all 234 non-delta members were present. Only pldebugger PG15–19 passed the full byte comparison. Across the other 78 slots, all 113 differing member names and both SHA-256s per member matched [#815's difference index](https://github.com/pgextwin/pgextwin-build-staging/blob/6d60d56d0a1049c262ad175a58ea599df2e3166e/docs/notice-61-staging-zip-delta-and-22-sidecars-v1/non-delta-differences.csv). Of these, 73 upstream documents differ only by CRLF/LF and 40 PGEXTWIN READMEs have other byte changes. No normalization entered the verdict.

The data comparison is complete. **The 78 slots remain ineligible for component closure.** Under unchanged #664, dot must preserve the pinned non-delta member bytes in genuine producer output and Muse must repeat the same-ZIP checks before claiming those components. Production also needs final producer, recipe and license bindings. The technical count uses #844's data-supply criterion and gives no credit toward final acceptance.

## Implementation and live evidence still needed

**Implementation — dot and Muse.** Successful native builds and bounded runs cover the earlier checkout, external-input, metadata and runtime driver gaps. The live timeseries blob `c32fbf0d6ee788f743f339f3a6f730b224e8694d` matches #842. Its pinned offline test reproduced 4/4 prior omissions and verified 4/4 corrected projections. It leaves the old receipts unchanged.

At this HEAD the #847 own-package capture helper is absent and the producer lacks #850's observed epoch and SDK echo. Apply those changes in the existing bridge lane, preserve #842 and the native producer, refresh effective recipes and demonstrate the #853 handoff. #853 can run outside the candidate. dot also needs to demonstrate original-byte connected review for the actual two-member producer archives. #662 still requires a sole readback after #622 review (`CONNECTED_SOLE_REVIEWED_READBACK`). No ZIP was repacked or validator changed.

**Runtime — Muse.** The [14 original readbacks](runtime-verification.csv) verified cleanup and loaded DLL hashes. Roaringbitmap PG15–19 passed 3/3 regressions per Run on `c391f381`. On `2f31be10`, plpgsql_check PG15–19 passed both lint probes and HTTP PG15/17/18/19 passed nine loopback requests and eleven API checks per Run. The latter nine producer archives were independently joined to their readbacks. Roaringbitmap used a new package in the witness Run. All five roaringbitmap and four HTTP DLLs in the later NOTICE set differ from those exercised. If selected, those exact packages need their own runtime evidence. Blank NOTICE hashes denote plpgsql_check outside this cohort.

**Bridge — Muse and the authorized bridge lane.** Rehashed all 12 build and 12 runtime archives and readbacks against #814, including 20 provider and eight SDK edge references. The 28/28 diagnostic observations stand. The exact missing inputs are as follows.

* All 12 original cron, record and partman producers on PG15–18 lack **both** `stage.preflight.guardObservedEpoch` and `sdkPreflight`. This includes PG16 Runs 51828331539, 51833359719 and 51831527929. #853 requires actual producer evidence for all twelve. An approval timestamp cannot supply it.
* For the selected 12 producer and 12 consumer Runs, Muse needs the original dispatch frames, independently rehashed genuine approvals, workflow bytes, observations and bound receipts per #839. The approval digests in the readbacks only locate the tickets. Join each chosen producer to the exact consumer package and matching runtime evidence across all 28 edges.
* All eight analyze/timeseries own ZIPs were deleted by the historical jobs. Supply genuine retained same-Run pairs for replay. Different packages require their own matching Runs. The four timeseries receipts still lack `stage.derivedLibpqZipMember`. The existing #853/#856 inputs remain with their lane. #856 covers 21 edges outside PG16, with a further seven PG16 edges in the full review.

## Owner boundary

The decision form in #844 remains unfilled. The owner alone selects A (full), B (explicit subset) or C (defer), records scope, time and approval, and decides Policy A for timeseries (basic_usage only, 1/3). Policy A is a prerequisite for accepting that scope. It cannot substitute for connected technical evidence.

Separate owner grants cover clean repository creation, renaming, visibility, cutover window and rollback operator, wording and Actions settings, formal binding scope, signing, release, site/profile switching, each SEO channel and outreach order. Deletion remains disabled without explicit targets and permission. Clean inputs (#841) and SEO inputs (#830) are prepared. #845 records 25/79 outreach inputs with 54 private permission mappings outstanding. Those later operations do not block technical 5/6. The owner packet and the earlier fetch permission authorize none of them.
