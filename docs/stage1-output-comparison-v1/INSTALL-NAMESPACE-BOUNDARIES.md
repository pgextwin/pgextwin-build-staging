# Generated29: coherent ZIP member namespace before SAME install comparison

## Scope

Selected #654 P2 generated29, a subset of priority45. The actual host, private route, approvals and new final outputs remain unavailable. Do not duplicate #656 SDK intake or #658 worksheet wire changes. Exact parent #648 `bd4c776962ef0e30eeafb6c1c3d5e071aaaeabd2`, reviewed retained lock unchanged, comparator blob `97ebd091f97af294090d882cf6fbe6713d80b74c`.

Existing read-only comparator claims SAME_INSTALL_MEMBER_BYTES_ONLY only after the package member/path checks. It checked each member name, full-name casefold duplicate and regular-member CRC, but did not check a coherent file/directory namespace or all directory header fields. Matching install hashes could therefore yield SAME for malformed archives.

Using the exact locally retained RUM PG15 outer/inner (previously locked byte identity and six install members), construct benign in-memory ZIP fixtures retaining the actual installed member bytes. The exact parent accepted ten malformed variants: seven file/directory parent collisions (including casefolded paths and order), one original name truncated at NUL by ZipInfo, one empty directory with contradictory CRC, and one directory with different local/central header names. This is a false SAME comparison, not a formal release claim or a real Windows extraction.

## Actual minimal correction

Modify only `inspect_bytes` and add standard-library bisect. Require the original ZIP name and decoded filename to match before the existing safe-path checks; reject a regular file that is also an ancestor of another member, case-insensitively, irrespective of archive order. For explicit empty directories require zero CRC and read the entry with the same ZIP reader to validate local/central header agreement and empty payload. Directory prefix check is bounded and uses sorted lookup, not a quadratic all-member pairing. No extraction, no new gate, no changed baseline or install comparison identity. Proper explicit/implicit directories still pass; a valid independent NOTICE change is still a separate review dimension, not an install change. This corrects already expected ZIP/path/member integrity, not a newly introduced admission requirement.

The standalone #648 comparator only is changed. #618/#622/#636 integrated routes have independent exact old-helper pins and are not silently repinned. No actual final package, runtime, or whole integrated path validated by this proposal.

## Offline measured results

| Test | Result |
|---|---:|
| Reproduced old wrong SAME | 10/10 |
| Corrected refusal (no SAME result) | 10/10 |
| Actual retained fixture and six locked install member identities | 1/1 |
| Normal synthetic valid package/directory/independent NOTICE | 4/4 |
| Existing material/extra-runtime difference route | 2/2 unchanged |
| Existing unsafe/duplicate path refusals | 3/3 unchanged |
| Narrow function contract check | 1/1 |
| New assertions | **31/31** |
| Previous #648 regression rerun | **72/72** |
| Within existing suite: exact already retained actual originals | 29/29 |
| Within existing suite: new candidates not supplied | 29/29 HOLD |

Actual new final outputs compared **0/29**. The fixture uses one of the previous 29 originals, not an additional adopted slot. Results contain aggregate and public slot labels only, no original ZIP/member contents, private paths, account details or secrets.

Test entry, with fixed local source bytes and the previously retained originals (no fetch):

```sh
python docs/stage1-output-comparison-v1/test-install-namespace-boundaries.py \
  --prior /local/exact-648-comparator.py \
  --corrected scripts/compare-final-install-roster.py \
  --root docs/stage1-output-comparison-v1/retained-install-lock.json \
  --prior-harness docs/stage1-output-comparison-v1/test-reviewed-root-boundary.py \
  --retained-dir /local/already-retained-originals
```

It checks the exact parent, plan root and prior harness blobs and the retained outer/inner identity. Repeat the existing #648 regression with the same new comparator and exact #586 legacy input. [install-namespace-boundary-results.json](install-namespace-boundary-results.json) records the actual assertions.

Diagnosis296/296, repair0, formal0/296, actual priority0/45 and actual generation0/29 unchanged. No #651 extra review, #652/#653/#655/#656/#657/#658, or any existing branch changes. No new external acquisition, real Windows host or runtime operation, workflow_dispatch, signing, publication, merge or formal binding. No dispatch target.
