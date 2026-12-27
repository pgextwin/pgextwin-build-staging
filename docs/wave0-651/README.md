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


## Producer fix after actual full CLI results

Muse has now executed the unchanged #651 CLI on all five verified Run
51971960730 / attempt 1 packages from clean-candidate commit
`aadcc6230ae7fe091911a60e540c5bc1b0620034`: **5/5 exit 1**, no JSON,
`fixed plpgsql_check source notice differs: UPSTREAM-README.md`.
The respective artifact IDs and package hashes remain the historical entries
in manifest.json. Do not edit or repackage those originals.

On all five: the README is 60,736 bytes, SHA-256
`a298a3ed112c3adb627a80fb1c908b035abc4a0b2fd0c28c4bbb2af0b11bd0f6`.
Its 1,257 CRLF sequences account for exactly the 1,257 additional bytes.
Muse confirmed conversion to LF gives the already reviewed #599 original
identity, 59,479 bytes, SHA-256
`8ac49e77a876e331da53be488942f29dfe4aae016094cb919ff6c56bd948e112`.
LICENSE independently matches its expected 1,333 bytes and SHA-256
`4a809aded5299bdab8903901a1a06bf1cafc6fec8bb4cd803b0389fc8333fe1f`.
The single MIT display line also already matches exactly. No license or
PACKAGE-INFO correction is made here.

### Narrow production change

The known production entry `scripts/invoke-central-build.ps1` resolves a
package map from the pinned checkout. `scripts/windows-package.ps1` then
binary-copies that selected worktree file into the ZIP stage. Thus the
worktree's CRLF bytes are faithfully copied, not introduced by ZIP compression.
The corresponding package map designates upstream README.md as the ZIP-only
UPSTREAM-README.md. Only for plpgsql_check at okbob/plpgsql_check commit
`12c9e748218eac6c04a5dd57b4a6974826fbbf6d`, the corrected producer
substitutes a scratch file from `git cat-file blob <verified commit>:README.md`
in the existing resolved README plan row **before** the ordinary staging
and finalizer. Python reads/writes binary bytes. The checked-out source,
other plan rows, LICENSE, package map, adapter, SBOM/signing and full
#651/#599 expectations are untouched. No text normalization of output or
old ZIP, no new verification rule, acquisition, or gate.

The production script preimage Git blob
`01ddc14d89b9f075e4a063b18c46998d6cf6bab9`
and copy helper blob `57f0b2a30e218a8c9f36986bb7a99455664497d8`
were read independently from the public build source at
`a58cd085a5cce82def87c232a51aadd900b5d687` and the exact #1188 staging base.
Muse measured clean aadcc623's invoke-central-build.ps1 as a different
blob, `e5cb0e415f3b705e3c99c65c094273fcadbefbd8` (13,691 bytes).
That private script is not accessible to this connector; **do not replace
the clean file with the staging file**. Transfer is a local semantic hunk,
not a claim that the entire clean producer matches.

1. On the clean candidate checkout at aadcc623, verify the actual local
   anchor: `$tokens = Get-PackageTokens ...` binds the upstream fixed Git
   commit, `$plan = Resolve-WindowsPackage ...` resolves the existing
   upstream README.zip map (upstream README.md → UPSTREAM-README.md, ZIP
   only), then `Copy-PackageFiles $plan ... install` and
   `Write-WindowsPackageStage $plan ...` use that same plan before ordinary
   finalization. Confirm the actual copy helper uses the plan's selected
   file path and the manifest retains the reviewed MIT display. Leave all
   unrelated clean-candidate logic intact. If these local contracts differ,
   stop and provide just the corresponding actual snippets for adjustment.
2. Transfer **only** the inserted production hunk for invoke-central-build.ps1
   from this draft into the equivalent point after plan resolution and
   before either copy; verify the candidate diff contains that one hunk
   without any removal of clean-specific code. Use an ordinary local
   `git apply --check` before `git apply` if the hunk context matches;
   otherwise adapt the insertion to the verified local counterpart, never
   replace the full file. No staging document/test needs to enter the clean
   candidate. No changes to the frozen private preparation HEAD 095ebfc6.
3. Muse alone chooses the single-slot rerun starting PG15 at the new real
   clean HEAD. Rebuild/finalize the new ZIP and ordinary metadata/checksum/
   SBOM normally, retain the actual original artifact, and record its new
   Run/attempt, artifact ID/SHA and identity. Do not use Run 51971960730's
   ZIP size/hash or build commit as the new identity.
4. Re-run the unchanged #651 CLI with the new genuine inner ZIP bytes/SHA,
   new actual build and packaging repository/commit, PostgreSQL version, 
   and new Run/attempt. Require the existing expected README and LICENSE
   byte identities, MIT display, and existing component/retest routing.
   A successful new PG15 run is not evidence for the other four majors.
   Review those four on their own actual new results.

Offline test `python3 docs/wave0-651/test_notice_producer.py` runs the
actual embedded blob-copy helper with synthetic Git objects, reproduces
CRLF checkout, verifies original blob/ZIP member bytes and unchanged
other member, and verifies missing object failure and worktree immutability.
The PowerShell orchestration and actual Windows production artifacts have
not been executed by Dot. The old and new fixture ZIPs are synthetic
and are never counted as formal packages. Actual rerun 0/5, formal 0/5
and formal 0/296 remain unchanged. No dispatch, merge, signing or publication.
