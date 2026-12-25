# SDK core observation — exact whole archive identity

## Scope and observed defect

This is one independent real correction selected from #654 (P2 host9, exact existing original intake). The independent scheduled signer check (P1) requires a fresh external Run and is not attempted. Actual host receipt 0/9, SDK originals 0/5, final bridge 0/28. No new host admission or formal outcome.

Exact parent #644 `045e20f56f72dfdb462ed9e315cb9a78ebdc48f4`, composer blob `50f72606281511521e3443d81a12a399dac69100`. The pinned SDK comparator verifies the whole archive and selected members. The composer then reads the two core members from a separate local observation. Equal file size and modification time plus correct two core members did not establish that the second observation represented the same whole archive.

Reproduced nine wrong **static** acceptances in memory using actual parent/comparator code with fixture-only SDK specs: five unselected-member differences (PG15–19) and four selected-member differences (PG15–18) between observations. Same pathname and local metadata; whole byte identities differed. No reviewed root was changed, no original or Windows host used, and no runtime or formal success was asserted.

## Minimal fix

Only the existing `host_intake` SDK branch is modified. Open the core-member stream explicitly, preserve the exact core-member checks, then use the already loaded, exactly pinned source helper's bounded streaming SHA/size reader on **that same opened stream**. Require that observed archive identity to equal the identity already verified by the pinned SDK comparator. Report the observed identity, not the first observation relabeled as the second. No new pin or gate; no helper/root/approval/recipe/runtime change. One additional streaming scan for each supplied SDK original, 1 MiB chunks, no extraction or write. This is a static bytes-only receipt, not proof that a mutable pathname will retain those bytes after the read; existing independent host trust, owned local runtime, approval and producer checks remain.

## Offline evidence

| Check | Result |
|---|---:|
| Reproduce parent incorrect static acceptance | 9/9 |
| Corrected rejection (`SDK_CORE_ARCHIVE_IDENTITY`) | 9/9 |
| Stable coherent synthetic SDKs | 5/5 |
| Existing core-member rejection | 5/5 |
| Existing first-pass archive rejection | 5/5 |
| Unchanged function/root/graph contract | 2/2 |
| New regression assertions | 35/35 |
| Previous #644 regression, reexecuted | 60/60 |
| Within previous regression: retained historical original readbacks / cross-slot refusal | 12/12 + 12/12 |
| Within previous regression: unsupplied originals / wrong bytes | 9/9 + 9/9 |

The 35 includes old reproductions as well as corrected results; it is not 35 independent failed originals. The 60 prior assertions are rerun, not new actual admissions. The historical readbacks are existing retained local bytes, never new final evidence. See [sdk-core-archive-observation-results.json](sdk-core-archive-observation-results.json).

Test entry (read-only; paths refer to locally retained, already reviewed source bytes; no retrieval requested):

```sh
python docs/host-and-bridge-receipt-composition-v1/test-sdk-core-archive-observation.py \
  --prior-composer /local/exact-644-composer.py \
  --corrected-composer scripts/compose-host-and-bridge-receipts.py \
  --reviewed-inputs /local/reviewed-inputs
```

The existing reviewed-inputs directory contains the unchanged receipt-composition-lock.json (#598/#644), provider-sdk-lock.json and compare-final-dependency-inputs.py (#590), verify-final-local-tar-original.py (#594), verify-winflex-local-original.py (#587). Root/helper whole-byte verification runs before fixture checks. The existing root-lock test from #644 was also run against this new composer and the retained historical originals; optional historical directory input supplies the same prior readbacks.

No #651 follow-on review, #652/#653 owner-decision packet, #655 aggregation, NOTICE/non-included other lane, or prior PR edited. The actual five SDKs are part of nine host originals and remain 0/5 within 0/9 until genuinely supplied and accepted by the authorized host. Actual final dependency 0/28, diagnostic 296/296, repair 0, formal 0/296. No external acquisition, dispatch, merge, signing, publication, formal collection, actual host or runtime operation. No dispatch target.
