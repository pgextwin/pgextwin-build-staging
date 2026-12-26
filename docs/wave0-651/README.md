# Wave0 plpgsql_check review inputs

All five Windows packages are available for review. Nobody can count a slot as judged from this packet. It supplies 5/5 commands for the actual packages, with 0/5 CLI runs and 0/5 formal judgments. Production remains 5/296. Earlier #1075 and #880/#883/#889/#891 cover preparation for builds. This review starts after the build.

| PG tested | Actions artifact | Capture prefix |
|---|---|---|
|15.20|17921975096|pg15-651|
|16.16|17920264755|pg16-651|
|17.12|17921128559|pg17-651|
|18.7|17920778288|pg18-651|
|19.0|17921427073|pg19-651|

## What was retrieved

[Run 51971960730](https://github.com/pgextwin/build-clean-candidate/actions/runs/51971960730) succeeded on attempt 1. Each manifest row identifies its job and artifact. All five downloads matched Actions SHA-256 and size. Outer and inner CRC checks passed. Each inner ZIP matched its named .zip.sha256. PACKAGE-INFO.json showed normal mode, tested version, both repository and commit pairs and run identity. Each SPDX-2.3 document matched the package basename. The job logs contain the row's smoke line, “Package metadata schema validation passed.” and “SBOM validation passed.” These are observed workflow results. No validators or smoke tests were rerun. None of these five evidence sets relies solely on the progress record. Owner approval is record-only here.

The actual build commit in manifest.json differs from the frozen preparation branch at 095ebfc6f48b97d6163b190e1e4e95f8feb2608f. Use the build identity for both CLI commit arguments.

## Pending review for each row

Use a fresh private directory. Retrieve these two staging files at the exact revisions below and check SHA-256. Both were retrievable at review time.

* [#651 reader](https://github.com/pgextwin/pgextwin-build-staging/blob/f5fdd6ea51d7fa6e341ee2dd1650fd791ae20728/scripts/verify-plpgsql-check-final-metadata.py) as `verify-plpgsql-check-final-metadata.py` — `fbba02af516d27955f0a556efd4e62aa829bf8f33eb2bfdde6ba6549f8204c1e`
* [#599 locked reference](https://github.com/pgextwin/pgextwin-build-staging/blob/b1430ff1be458f826c48d3262234172568b57316/docs/plpgsql-check-final-metadata-rehearsal-v1/receipt.json) as `receipt.json` — `2ceeae73a22a17051a79448658df2ce5c132ebbb25226897a04733b53c977751`

For each row obtain the outer archive via `GET /repos/pgextwin/build-clean-candidate/actions/artifacts/{artifact}/zip`. Match outerSha256, then take the named inner ZIP unchanged and match zipBytes and zipSha256. Stop on missing or mismatched inputs. Keep all raw material private.

Each row's complete command performs one component review. The reader checks the locked reference, ZIP size and digest before and after inspection, unique safe members and CRC, package/upstream and PG identity, repositories, commits, run and attempt. It requires the fixed LICENSE and UPSTREAM-README.md bytes and exactly one reviewed MIT display line in PACKAGE-INFO.txt. It compares runtime member paths and bytes with the historical reference. No catalog or installation command belongs to this reader.

For a later authorized review, set pg to the row number (15 through 19) and manifest to the absolute JSON path. Capture all three files even on failure in a shell with errexit disabled.

```bash
prefix="pg${pg}-651"
command_line=$(jq -er --argjson pg "$pg" '.slots[] | select(.pg==$pg) | .command' "$manifest") || exit 1
read -r -a argv <<< "$command_line"
rc=0
"${argv[@]}" >"$prefix.json" 2>"$prefix.stderr" || rc=$?
printf '%s\n' "$rc" >"$prefix.exit"
```

Require exit 0 and JSON schema `pgextwin.preformal.actual-package-component-review/v1`, correct slot `plpgsql_check|PG` (replace PG with the major), matching zip and currentIdentityCompared, status `MATCH_PLPGSQL_DISPLAY_AND_FIXED_NOTICE`, formalBindingCount 0 and formalAdmissionByThisTool false. Exit 1 with “Component review failed” or any invalid report leaves the component unresolved. Inspect installComparisonToHistoricalReference even on success.

* `SAME_MEMBER_PATHS_AND_BYTES` preserves the unchanged-install route. Check dependency and SDK changes separately.
* `CHANGED_REVIEW_EXISTING_RETEST_RULE` requires existing retest review, including additional runtime files.
* `MISSING_REQUIRED_INSTALL_MEMBER_RETURN_TO_PACKAGE_VALIDATOR` returns missing members to package validation.

Retain the routing decision separately. Ordinary K4, recipe, provenance, dependencies, runtime and formal admission remain separate. Nulls mean no result supplied. Run `python3 test_offline.py` to check the packet alone.
