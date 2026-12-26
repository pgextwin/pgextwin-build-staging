# NOTICE delta results for 61 staging packages and sidecar checks for 22 diagnostics

**Draft evidence only · NO DISPATCH · HOLD**
Measured 2026-12-26 UTC. Keep the two evidence sources separate.

| Scope | Result | What it establishes |
|---|---:|---|
| New staging ZIPs | 61/61 slots, 108/108 delta members MATCH | Every selected delta equals the pinned source bytes |
| Real ZIPs of either origin | 22/83 → 83/83, 163/163 delta members MATCH | Adds 61 distinct historical staging slots to #810 |
| Private single-slot BUILD_COMPARE ZIP and readback pairs | 22/83 → 22/83 | Zero new candidate pairs |
| Full NOTICE slice and #664 component | 5/83 | Only staging pldebugger PG15–19 |
| Production NOTICE closure | 0/83 | No final producer binding or admission |

The [supply list](supply-61.csv) gives the literal slot input, Run and artifact IDs, expiration, download command, archive and package digests, missing files and blocked workflow for every remaining slot. [Staging measurements](staging-61.json) include expected and observed lengths and SHA-256 per delta, full slice hashes, job IDs and sidecar checks. [Diagnostic measurements](diagnostic-22.json) cover the exact #810 packages, readback hashes, fetch commands and computed sidecars. The [difference list](non-delta-differences.csv) gives both hashes for each differing non-delta member.

## New comparisons

Counts in the two middle columns are per slot. Each listed major passed every delta check.

| Extension | PG majors | Delta MATCH | ZIP-only members present | Full slice |
|---|---|---:|---:|---|
| h3 | 15–19 | 1/1 | 5/5 | MISMATCH |
| hypopg | 15–19 | 4/4 | 7/7 | MISMATCH |
| odbc_fdw | 15–19 | 2/2 | 4/4 | MISMATCH |
| orafce | 15–19 | 2/2 | 4/4 | MISMATCH |
| pg_cron | 19 | 3/3 | 5/5 | MISMATCH |
| pg_show_plans | 15–19 | 2/2 | 4/4 | MISMATCH |
| pg_squeeze | 15–19 | 1/1 | 3/3 | MISMATCH |
| pg_stat_monitor | 15–19 | 1/1 | 3/3 | MISMATCH |
| pglogical | 15–19 | 1/1 | 5/5 | MISMATCH |
| pgmq | 15–19 | 1/1 | 3/3 | MISMATCH |
| pgq | 15–19 | 2/2 | 5/5 | MISMATCH |
| pldebugger | 15–19 | 1/1 | 4/4 | MATCH |
| set_user | 15–19 | 3/3 | 6/6 | MISMATCH |

All 270 declared ZIP-only members were present in the 61 packages. Of the 162 non-delta members, 76 differed from the retained reference. Converting CRLF to LF in memory on the retained side explained 51 upstream README or changelog differences. Another 25 differences in `PGEXTWIN-README.md` persisted. For the 22 diagnostics, the corresponding numbers are 22 upstream line-ending differences and 15 other README differences. The verdicts use unmodified bytes.

## Artifact provenance and retrieval

The #664 set minus #810 equals #713 exactly. The 12 #720 consumer slots are disjoint. The inventory included 379 staging and 77 private artifacts, plus preserved archives including 351 in artifact preservation and 23 in final dispatch. Of 75 private single-slot Runs, 73 had artifacts. The two startup failures had none. The 73 contained 42 BUILD_COMPARE pairs, 12 runtime or bridge receipts and 19 failed diagnostics. No pair covered any of these 61 slots. Historical regression readbacks do not establish a private package join.

Each selected staging artifact contained a named Windows ZIP, its SPDX and `SHA256SUMS.txt`. All 61 selected jobs succeeded. [Run 50776136761](https://github.com/pgextwin/pgextwin-build-staging/actions/runs/50776136761) failed overall on HTTP PG16, job 156690802510. Its ten selected h3 and odbc_fdw jobs succeeded. Those files are usable as historical observations only. All 61 archives were unexpired when downloaded. Expiry ranges from 2026-12-28T04:11:47Z to 2026-12-28T10:51:55Z. The 22 private artifacts expire from 2026-12-28T17:22:53Z to 2026-12-28T22:05:37Z.

For example, fetch h3 PG15 from Run 50776136761 in an empty local directory.

```sh
gh api repos/pgextwin/pgextwin-build-staging/actions/artifacts/17427705414/zip > 17427705414.zip
echo '4616703259f22557ccecd22975255d0f79365121a6d4dd1d031f62df73357ad3  17427705414.zip' | sha256sum -c -
unzip -q 17427705414.zip
sha256sum -c SHA256SUMS.txt
```

`artifactSha256` binds the Actions transport. `packageSha256` binds the exact ZIP inside it. The .zip.sha256 file contains the latter, two spaces, the local name `<extension>-pg<major>.zip` and LF. Only the local filenames change. For staging, use the producer SPDX unchanged. The repository SBOM validator uses the original package and SPDX basenames. For #664 use the local ZIP and sidecar names in the same directory.

## What Muse can supply

1. Fetch the listed staging evidence if needed. No listed staging ID provides a private readback. Every remaining slot lacks the private `unsigned-inner.zip` and same-Run `readback.json`. Every slot also lacks the final producer ZIP, its .zip.sha256 and linked .spdx.json with producer, recipe and license evidence.
2. **Do not dispatch at the observed HEAD.** At `pgextwin/private-prep` branch `candidate/final-296-v1`, commit `07f7a08036f0f6c2cbf5147c8069577a228eadae`, all 61 are in `otherSlots`. The driver `scripts/final-private-prep/single-slot-final.py` lines 362–374 accepts the reviewed actions, Q3C and plpgsql_check, then raises `EXACT_ONE_REVIEWED_PRIORITY_SLOT`. The workflow owner must wire each reviewed ordinary slot, intake and recipe before a private build is possible.
3. After support and separate approval, the target for the requested diagnostic pair is `.github/workflows/single-slot-final.yml` on that branch, one row at a time. Set `slot` to the literal CSV `slotInput` value, `mode=build_compare`, `expected_commit` equal to the then-current reviewed full HEAD, `allow_pinned_get=true` only on genuine approval, a fresh matching `sdk_preflight` (`v1:<scope>:<head>:<epoch>:<approval_sha256>:<sdk_sha256>`) and the approved slot-specific `private_input_envelope`. The observed blocked SHA is historical evidence. There is no supported NOTICE-only mode at this snapshot. A diagnostic run alone cannot supply production sidecars.

## Computed sidecars for #810

All 22 unmodified ZIP hashes and lengths matched #810 and the same-Run readbacks. For each ZIP the extension, PostgreSQL major, candidate commit and upstream commit matched the expected inputs. The selected manifest supplied the version for the pinned upstream commit. All 22 package checksums passed #664. The 22 offline Syft 1.54.1 Linux amd64 scans have SPDX 2.3 roots that describe the exact ZIP SHA-256. The tool archive SHA-256 is recorded in the diagnostic JSON. The local command used the equivalent of the staging producer flags.

```sh
SYFT_CHECK_FOR_APP_UPDATE=false syft scan "file:$zip" --output "spdx-json@2.3=$stem.spdx.json" \
  --source-name "$stem" --source-version "$version" --source-supplier pgextwin
```

The sidecar files are held separately from this public metadata. A fresh Syft scan can vary in timestamp and namespace. **0/22** diagnostic SPDX links pass #664. The existing `validate-sbom.py` also rejects each diagnostic ZIP because embedded `PACKAGE-INFO.json` uses `pgextwin.unsigned-diagnostic-package/v1` and lacks `package.name` and `upstream.version`. For closure the producer must supply the standard Windows x64 package identity, major, upstream version and commit in the ZIP and generate both sidecars over those final bytes. Repeating the same diagnostic or relabeling its SPDX cannot resolve the missing metadata.

## Reproduction inputs and boundaries

- Staging main `33e169ccceb5b2b73b289deba6874a5f6eaa44ab` supplied the 17 baseline manifests and SBOM validator.
- #601 `48dcb41d52e9e5bd862f6594ccba088ebb61fb6c` supplied `input-lock.json`. Selected manifests and 33 sources were read at the exact refs and checked against the lock. Delta destinations came from the ZIP-only manifest changes, including upstream README replacements.
- #664 `78309f856ce370e66b0a1954cd7e22b887f13122` supplied the unmodified verifier and `slot-results-83.json`. The retained ZIPs came from the indexed pgextwin/build release asset IDs, with size and hash checked before direct comparison. The pglogical supplement uses the pinned #664 descriptors.
- #713 `4818421d30a30cd2e5ebf128d16ea129d4c0e102`, #720 `97ca6e2188dac95c610c63093f795762c988634b` and #810 `25565eaa5ce4d1dea5972f8dfe6620b5c9c6669d` fix the population and existing 22.
- The offline #664 `--mode final-closure` run with the retained index, retained ZIP directory and both sets of measured packages returned exit 2, `HOLD_FINAL_NOTICE_COMPONENTS_INCOMPLETE`. All 83 ZIPs passed CRC. All 163 deltas matched. All 234 non-delta destinations were present. Five historical components passed. Actual final production closure remains 0/83 and formal binding remains 0/296.

No workflow dispatch, verifier change, raw regression diff, merge, signing, publication or formal admission.
