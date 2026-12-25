# plpgsql_check: actual manifest correction and new-output metadata reader

**Implementation proposal only.** Real candidate code for five PG15–19 slots; no workflow or dispatch. Diagnosis 296/296, repair 0, formal 0/296. plpgsql_check final actual metadata binding stays 0/5. NOTICE 83 general final-closure verifier is expressly excluded (separate lane).

## Real change
Staging base `33e169ccceb5b2b73b289deba6874a5f6eaa44ab` still renders BSD 3-Clause in `extensions/plpgsql_check/extension.json` (blob `f745bc047e13eaf82949e3c4b2cd5ce150b9d5e0`). #593 reviewed the actual fixed LICENSE/README and #599/#596 rehearsed the one-line display correction in memory. This PR materializes that exact reviewed correction, at JSON pointer `/packaging/packageInfo/12`: **MIT (see LICENSE)**. Real new manifest SHA-256 `7fd30de7c192e622c4d68ee939c1a89c1f06a0ff0c69d07d6d8d8068e23da877`, Git blob `25d69afff3260d24c3b686c47808bbc33f3b1b13`, 2452 B (the #599/#596 in-memory result). Source pin, LICENSE, all install/ZIP declarations, adapter and SQL are unchanged. Use the new manifest blob **instead of**, not in addition to, the #596 reference transformation when assembling the final private candidate; recompute that actual tree's five effective recipe rows. Never relabel historical packages as new packages.

The new `scripts/verify-plpgsql-check-final-metadata.py` reads one actual future ZIP, exact existing #599 receipt and actual current output identity. This is not a second proof of the old artifacts, a new gate, or a replacement for ordinary K4/metadata/SBOM/recipe/dependency/runtime verification. No final package is written. No private ZIP, source bytes, raw receipts, private paths, or credentials in the PR. General NOTICE 83 work is not included.

## Actual future output usage
Use exact `docs/plpgsql-check-final-metadata-rehearsal-v1/receipt.json` from #599 HEAD `b1430ff1be458f826c48d3262234172568b57316`, whose measured SHA is locked in the script. This is the already-reviewed expected comparison, **not** current output identity. The next values must come from the actual standard private output receipt.

```sh
python scripts/verify-plpgsql-check-final-metadata.py \
  --pg <major> --review-receipt <exact-599-receipt.json> \
  --zip <actual-new-package.zip> --zip-bytes <actual-size> --zip-sha256 <actual-sha256> \
  --packaging-repository <actual-owner/name> --packaging-commit <actual-commit> \
  --build-repository <actual-owner/name> --build-commit <actual-commit> \
  --tested-version <pg-version> --run <actual-run-id> --attempt <actual-attempt>
```

Checks actual output ZIP size/digest, embedded source/PG/repository/commit/Run/attempt, unique member names and CRC, exact one corrected display label and original fixed upstream LICENSE/README. Retained install reference is the three approved old member descriptors; actual install comparison produces:
- `SAME_MEMBER_PATHS_AND_BYTES`: old install content matches. This is not proof of unchanged actual SDK/dependencies and does not replace the existing retest decision.
- `CHANGED_REVIEW_EXISTING_RETEST_RULE`: real member difference; route through existing changed-install scope review.
- `MISSING_REQUIRED_INSTALL_MEMBER_RETURN_TO_PACKAGE_VALIDATOR`: explicitly lists absent required install member(s); return to actual packaging validation.

A digest, identity, archive, fixed notice, or label mismatch fails this component read. Do not alter expected hashes or old receipts. A component match always has formalBindingCount=0, and does not certify the actual final recipe, Syft SPDX, checksum, or other normal validators. Generate fresh Syft SPDX for the actual final ZIP and retain NOASSERTION where observed, not manually rewritten license conclusions. Existing ordinary package metadata/SBOM/checksum validation and source/SDK/recipe/dependency/runtime admission remain unchanged.

## Executed offline checks
Python 3.12.16. Actual old and new manifest SHA matched reviewed #599 before/after; exactly one JSON pointer differs, all remaining fields equal. Five exact private retained historical outer and inner ZIP hashes and CRC reverified. Historic BSD display denied 5/5. Only one label member changed for five scratch in-memory test ZIPs (no file persisted); corrected metadata and fixed notices matched 5/5; install paths/bytes same 5/5. 30/30 negative denials (old label, changed/missing source notice, duplicate display label, wrong Run and ZIP SHA). 10/10 correctly produced different installed-content-change and missing-required-install routes. Unit suite 16/16 on generic in-memory fixtures, independently of private originals:
`python scripts/test-verify-plpgsql-check-final-metadata.py`.
No actual final output, runtime, build, new source acquisition, or CI run. No counts are new diagnostic slots or formal admissions.

## Exactly what remains for the five actual final bindings
1. Actual assembled private Build candidate with corrected manifest blob selected once; effective recipe digest for PG15.20/16.16/17.12/18.7/19.0 with real standard workflow. Do not reuse the scratch result as the current build.
2. For each PG, the actual new package produced by the authorized pipeline, real SDK/compiler/recipe/source/dependency provenance and actual output ZIP identifier, size/SHA/Run/attempt. Use the direct reader above, compare installed members, use the existing bounded runtime revalidation rule if actual changed install/dependencies require it.
3. Per-PG freshly generated Syft SPDX, package metadata/checksum validators and existing actual admission/owner authorization before final publication. Shared #615 host/private standard pipeline and authorization still pending. This narrow work requires no additional upstream permission or historical artifact retrieval, and dispatch is not needed for this PR.

All formal, publication, signing, merge, and CI operations prohibited here.


## Component boundary correction (stacked on #616)

The existing fixed #599 receipt, corrected MIT manifest, upstream source and expected member facts stay byte-identical. This is not a new final-admission gate and does not replace the ordinary K4, metadata, ZIP, SBOM or retest decisions. The earlier component reader accepted malformed identity types under Python numeric equality, ZIP members with unsafe/aliased/special paths, and conflicting case/indentation variants of the display license label. It also misclassified potential unmodeled Windows runtime members outside its lower-case prefix subset as `SAME_MEMBER_PATHS_AND_BYTES`. These are observed component-level defects, **not** previous formal admissions.

Using the actual already held exact historical ZIPs for PG15–19 and the exact #599 receipt, all five outer and inner ZIP sizes/SHA/CRC were reverified, all 35 inner member byte facts matched the locked old evidence, and originals remained unchanged. Repacked label-corrected scratch ZIPs, all metadata variants and ZIP negative examples were in-memory fixtures only.

- **25/25** distinct old component-match counterexamples now rejected: four embedded PG/Run/attempt numeric type cases, seven direct-API identity type/empty/value cases, two nonfinite JSON cases, three conflicting display label variants and nine unsafe/special ZIP member boundary cases (including NUL-truncated name, file-directory collision and symlink-mode NOTICE). Enforce the existing typed PG/Run/attempt/current ZIP identity and exact one license label; canonical regular ZIP member checks use the same boundary already applied by the ordinary NOTICE/package comparators. No additional required member declarations.
- **3/3** old same-install misclassifications now route to the existing `CHANGED_REVIEW_EXISTING_RETEST_RULE`: an undeclared file in `LIB/`, `share/Extension/` or `bin/`. They are not silently ignored; output records the additional runtime member path. A component match with changed install bytes still requires its existing separate retest/ordinary package outcome. Valid explicit directory member remains allowed.
- Actual CLI reached through its entrypoint with fixture I/O: four overlapping type defects rejected exit1/no output (not four extra defects), one overlapping extra path changed-route, positive fixture exit0, missing review or package inputs both denied with no output. Existing normal label-corrected cases **5/5**, earlier negative fixtures **30/30**, changed/missing required install routes **5+5**, original synthetic unit suite **16/16**, all PASS. No raw/ZIP/path/approval content committed.

Reproduction using exact old/review/test inputs and the actual local private originals:
```sh
python -B scripts/test-verify-plpgsql-check-component-boundaries.py \
  --old-script <exact-616-reader.py> \
  --fixed-script scripts/verify-plpgsql-check-final-metadata.py \
  --parent-unit <exact-616-test.py> \
  --review-receipt <exact-599-receipt.json> \
  --historical-map <private-local-map.json>
```
The map contains exactly five string PG major keys ("15" through "19") pointing to the corresponding already retained outer ZIP local absolute paths. No fetching, extraction, filesystem writes, actual build or formal action. See component-boundary-results.json.

The actual production metadata bindings are **0/5**; none of these historical or synthetic observations supplies a current ordinary package identity, actual final recipe/SDK producer claim, fresh SBOM or final output. All five actual new outputs remain pending. Keep diagnosis296/296, repair0, formal0/296 unchanged. No new workflow or dispatch.
