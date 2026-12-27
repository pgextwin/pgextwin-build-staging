# Wave1–3 bridge runtime direct producer input: pgfr_record

Follow-up to #1294 BRIDGE-GAP-01 (manifest/audit, already credited there). No additional Wave1–3 count claimed. This changes only the real record smoke input routing for its supported PG15–18 slots, not the manifest, SQL regression, package data, runtime scope, reviewer, policy or provider-selection rules. The other consumers remain untouched in this smallest code unit; no new gate or denominator.

Exact stack: #1293 94f9e0766af582ca488b969bf0f1944be4bd6f1c.
Preimages and semantic hunk ranges:
- extensions/pgfr_record/tests/smoke-test.ps1 public blob e1d6bb93139c95f08e8b49c39f75ad5dfd7e73d4, identical at #1294. Parameters around line 10; old release checksum table around line 21; old GET block lines 69–90. Replace that route with two explicit local provider inputs and retain the existing SHA comparison, extraction, dependency staging, SQL and teardown verbatim.
- scripts/invoke-central-build.ps1 #1293 blob ca941695e5673689b3d707637bc272d2cd86e463. Parameters around line 77 and existing smoke invocation around line 261. Forward the two explicit arguments only for pgfr_record; keep build-toolchain environment extras empty for smoke as before. For other extensions keep original smoke invocation semantics.

## Exact clean transfer

pgextwin/build-clean-candidate@aadcc623 actual smoke preimage could not be read (404); the previously observed clean runner blob differs from public. Muse must inspect the real current clean candidate file and its updated #1289 hunk. This is a conditional semantic transfer, not a full-file overwrite. In a reviewed checkout use:

    git diff 94f9e0766af582ca488b969bf0f1944be4bd6f1c 44e13b1a3d8d977294744e779835cc3c65ba4862 -- extensions/pgfr_record/tests/smoke-test.ps1 scripts/invoke-central-build.ps1 > record-local-provider.patch
    git apply --check record-local-provider.patch

Only apply matching clean hunks; if clean preimage differs, adapt these specific parameters and call/GET blocks after observing the actual source, preserving #1289, #1293 and all unrelated package/approval behavior. Do not change the frozen private candidate or dispatch in this step.

## Actual provider input (example first record PG16)

Use the existing approved bridge input review (#965, #1033, #1066) for actual same-major pg_cron producer material. In #965 scripts/final-private-prep/bridge-first-inputs.py (blob cd1bc260c2952332f8b2861ba7680af3432ddc02), provider_reference(..., record_slot="pgfr_record|16") binds same-major actual producer frame / genuine approval / independently rehashed approval SHA / successful Run artifact, outer/archive/readback SHA and the actual 10 member roster. Its returned field actual_final_inner_sha256 is the local ZIP hash and must equal the actual original unsigned inner raw bytes. The existing diagnostic repository-specific consumer acquisition code cannot be silently reused as authorizing a clean production GET. Muse must hand off a verified actual clean producer or otherwise already-authorized proven original in the current owned clean Run, with genuine scope and unchanged provider review.

Once that existing review returns a qualifying original, call the existing central runner with its unchanged selected normal-slot inputs plus:

    -PinnedPgCronArchivePath $actualVerifiedOwnedPgCronInnerZip -PinnedPgCronArchiveSha256 $actualReviewedProviderInnerSha256

The actual values must come from the reviewed same-major raw producer, not the historical release checksum, placeholder, other major, or a fabricated descriptor. Keep the selected SDK, owned PG root and confirmed existing dependency equality/cleanup evidence (existing #662/#965) in the enclosing review; this patch does not claim those guarantees on its own. The smoke makes only an owned copy, retains its original SHA check/install/SQL/cleanup, and never reads the old release URL. Original provider material and actual private path do not enter public staging.

Clean current candidate provider Run/artifact ID, true original frame/approval/receipt/inner ZIP and exact clean source preimage are not supplied here. In particular the historical #1194 cron16 Run 51957702269 / artifact 17916195161 is not assumed qualifying. No GET, Windows, dispatch, formal inclusion, merge, sign, publication or candidate write occurred. Analyze and timeseries retain their existing path until a separately reviewed code unit; no reinterpretation of Policy A.

## Actual offline checks

Ten static source comparisons executed against the exact public preimages (not a Windows/PowerShell run):

- PASS: one old direct GET
- PASS: no new GET
- PASS: local ZIP path supplied
- PASS: existing archive SHA exact check retained
- PASS: package SQL/cleanup byte-identical
- PASS: existing staging extraction identical
- PASS: runner only selected consumer
- PASS: same empty smoke extra env
- PASS: existing producer stage/finalize retained
- PASS: existing runner package plan retained

#1294 candidate progress is distinct from real implementation/run. No actual new bridge closure or formal count is claimed.
