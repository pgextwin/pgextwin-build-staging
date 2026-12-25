# Dependency28: same Windows path identity across actual combined install maps

## Selected work and exact root

#654 P2 dependency bridge28 (central20 + selected SDK8); actual final closure 0/28. The higher host and actual private candidate require genuine inputs, priority45 worksheet and generated29 package integrity were handled in separate #658/#660. Here, the only code under review is exact #636 `11ba5110a153829f080a928658b2900d0e234f3a`, blob `9876c7e2dab7fc1ae62ec8050a33d4cde05b073a`. Existing #590/#598/#622 helper bytes, reviewed graph and true approval checks unchanged.

Each producer install ZIP already has a Windows-relative casefold-unique namespace. However, the old final review's combined expected before/after installed-member map used a set union of exact spellings. Two separately valid packages could claim different spellings of one Windows path. A purported runtime map could then list both spellings as if they were different files, and exact set/byte matching could report both edges reviewable. This is distinct from #660's **within**-ZIP namespace check.

Four full connected #622 producer-review + #636 runtime synthetic cases reproduced the incorrect 2/2 reviewable edge result: central provider DLL alias in the own package, provider control alias in the own package, own control alias in the provider package, and two changed packages with different spellings of a shared synthetic basename. A separate multi-provider component fixture reproduced acceptance at the combined-map helper. All generated runtime records/approval-shaped bytes and amended candidate ZIPs are fixtures in memory. The actual held originals are read-only historical baseline; no genuine producer approval, Run, new raw input, actual Windows host or final evidence is created.

## Minimal correction

After composing the exact expected installed path set from the owned package and the actual same-PG provider packages (each already byte-verified), apply the **existing Windows casefold uniqueness** to that combined set. Different exact spellings that refer to one casefold key cannot be two observed Windows paths. Emit the existing consumer HOLD path with reason `RUNTIME_INSTALLED_WINDOWS_PATH_ALIAS`; do not emit reviewable edges. Only `require_exact_runtime_installed_paths` changes.

No new owner policy, helper, gate, path rewriting or digest; no change to the independent SDK maps. Identical exact member spelling retains the existing shared-byte checks, including normal shared provider reuse across consumers; this proposal deliberately does not invent a ban on all identical-path sharing. Distinct legitimate changed paths remain reviewable under the existing nonformal review and retest rules. No new input field.

## Actual offline results

| Test | Result |
|---|---:|
| Old full connected false-reviewable cases | 4/4 (2 edges each) |
| Corrected full connected refusals | 4/4 (2 → 0) |
| Old two-provider combined-map component acceptance / corrected HOLD | 1/1 + 1/1 |
| Coherent connected maps (retained/disjoint new) | 2/2 |
| Identical exact spelling compatibility | 1/1 |
| Existing incomplete-map HOLD | 1/1 |
| Prior #636 Run/artifact identity and undeclared-path denials | 6/6 + 3/3 |
| Actual historical combined path uniqueness | 12/12 |
| Actual historical regression and narrow contract check | 1/1 + 1/1 |
| Total assertions | **37/37** |
| Exact #632 runtime frame/ordinary producer-pointer regression additionally rerun | **20/20 + 3/3** |

The 37 contains old reproductions, new refusal, and previous-case checks. It is not 37 independent edge failures. The old four fully connected cases use a two-edge **synthetic** observation; no actual edge accepted. The fifth is a two-provider helper test, not a full ordinary-producer acceptance. The exact historical regression reread 12 provider originals (464 installed members) and 12 runtime readbacks, with 12 central historical joins, 8 selected SDK runtime observations and 0 selected whole-SDK/archive joins. Actual final closure stays 0/28. Existing old timeseries and SDK missing-proof conditions unchanged.

Read-only reproducer, using exactly the already retained reviewed input bytes, prior fixture scripts and held historical file manifest, no fetch:

```sh
python docs/dependency-bridge-batch-v1/test-combined-windows-install-paths.py \
  --prior /local/exact-636-review.py \
  --corrected scripts/review-dependency-bridge-batch.py \
  --prior629 /local/exact-629-review.py \
  --reviewed-inputs /local/reviewed-inputs \
  --fixture-618-script /local/exact-618-test-offline.py \
  --fixture-632-script docs/dependency-bridge-batch-v1/test-runtime-frame-boundaries.py \
  --historical-files /local/already-retained-historical-files.json
```

The test verifies parent/prior/fixture blob identities and existing helper pins. [combined-windows-install-path-results.json](combined-windows-install-path-results.json) records aggregate and fixture-label evidence only. No private original or materialized package or credential is included.

Actual host0/9, actual priority0/45, dependency final0/28, diagnosis296/296, repair0, formal0/296 unchanged. No #651 follow-on, #652/#653/#655/#656/#657/#658/#660, existing draft, or other task lane changes. No new external acquisition, actual runtime, Windows host, workflow_dispatch, repository cutover, merge, signing, publication or formal collection. No dispatch target.
