# NOTICE83: existing Windows target and unambiguous SPDX root identity

## Exact scope and observed issue

Selected #654 P2 NOTICE83, actual final ZIP closure 0/83. Upstream fixed references/source preparation remain unchanged. Exact #628 parent `921f0f5b23f4e76fa6c8a440873f705378e55872`, verifier blob `1b36e58218123a6e2a2ff12d59c21809813b4887`. Unlike #660's ZIP namespace check and #662's dependency-map check, this concerns only existing candidate checksum/SPDX linking and the embedded package target.

The previous component check matched required notices, ZIP digest, package name/PG/version/commit and a named SPDX root. It did not enforce the already required Windows/x64 fields or string upstream version in the existing `schema/package-info.schema.json` (fixed main blob `4037e41cb0fe660b1ba9b2d8bfdbdb7ddb9a1e06`). A correctly hashed ZIP and linked sidecar could then gain a NOTICE **component** match while describing another target or incomplete/noncanonical target identity. Additionally, the selected SPDX package name/ID check did not prevent another element from declaring the same root ID. That DESCRIBES link was ambiguous even with the correct ZIP checksum. Malformed optional files/snippets collections could hide the same ambiguity.

## Actual minimal correction

In the existing `verify_checksum_and_spdx`, require the already fixed package-info target (windows/x64, expected string upstream version), retain all existing PG/name/commit and checksum conditions, and verify the selected root SPDXID is declared exactly once across package/file/snippet elements and differs from the document's own ID. Validate the optional collections used for that identity check as lists. This does not validate unrelated package IDs or introduce a new acceptance gate, source, metadata field or final-producer condition. Preserve existing alternate DESCRIBES relation, renamed local transport, hash-only sidecar and independent NOTICE/same-final-byte distinction. The built-in self-test's valid target example now includes the existing schema fields.

## Measured offline results

Through complete `verify_all_slots` one-slot fixtures (explicit fixture-only mode), correct copied license/NOTICE bytes and matching checksum were maintained. 11 previous wrong component matches (component1) reproduced and corrected to component0, final0 throughout.

| Test | Result |
|---|---:|
| Existing PACKAGE-INFO target/version identity (wrong/missing platform/arch, numeric version) | 5/5 refused |
| SPDX root reused across package/file/snippet/document | 4/4 refused |
| Optional file/snippet identity collection malformed | 2/2 refused |
| Prior inappropriate component matches reproduced | 11/11 |
| Corrected component not matched | 11/11 |
| Coherent root, exact slice, relationship, renamed local transport, hash-only fixture | 5/5 unchanged |
| Previous wrong PG/commit/ZIP checksum/duplicated described root/delta HOLD | 5/5 unchanged |
| Actual retained old pg_cron PG15–18 ZIP and real original SBOM/SHA256SUMS member link | 4/4 unchanged |
| Exact fixed reference, contract and existing regression group checks | 4/4 |
| New assertion set | **40/40** |
| Prior #628 self-test cases rerun | **25 component + 7 negative** |
| Prior #617 fixture reproductions rerun | **11/11** |

The four actual old pg_cron originals are the exact already retained #590 byte-identities (outer/inner verified), not new final artifacts and not new #617 release-corpus downloads. The manifest is checked against the #601 original baseline SHA. Their actual old package-info, actual SPDX sidecar and actual original checksum record still agree. No actual final production count is increased. The fixed reference index still exactly covers 83 slots /17 extensions /33 sources; existing #617 historical 78/83 plus repo supplement is not re-fetched or promoted to new final closure.

Read-only reproducible entry using existing reviewed source bytes and retained originals:

```sh
python docs/notice-83-final-closure-verifier-v1/test-package-root-identity.py \
 --prior /local/exact-628-verifier.py \
 --corrected scripts/verify-notice-final-closure.py \
 --legacy617 /local/exact-617-verifier.py \
 --prior-harness docs/notice-83-final-closure-verifier-v1/test-cross-regression.py \
 --input-lock /local/exact-601-input-lock.json \
 --retained-reference-index docs/notice-83-final-closure-verifier-v1/slot-results-83.json \
 --package-info-schema schema/package-info.schema.json \
 --provider-lock /local/exact-590-provider-lock.json \
 --cron-baseline-manifest extensions/pg_cron/extension.json \
 --retained-dir /local/already-retained-originals
```

Fixture/test inputs are pinned, memory-only for altered ZIPs and sidecars, no new data acquisition. [package-root-identity-results.json](package-root-identity-results.json) contains just aggregate and fixture labels, no private original contents or paths.

Actual final NOTICE0/83, diagnosis296/296, repair0, formal0/296 unchanged. No #651 follow-on, #652/#653/#655/#656/#657/#658/#660/#662/#663 or other task-lane modifications. No external operation, trusted-host execution, workflow_dispatch, CI, merge, signing, publication or formal collection. No dispatch target.
