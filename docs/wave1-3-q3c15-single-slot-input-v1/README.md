# Wave1–3 first actual-resolution input: q3c PG15

This is the one existing normal candidate slot requested for Muse. No formal admission gate is changed or added. Existing candidate-progress and actual observations remain distinct.

## Existing six items: what an actual result means

These are observed-result criteria of the existing work, not new formal gates or denominators.

| Existing item | Prepared evidence | Existing unresolved actual operation |
|---|---|---|
| q3c roster | #1288 | Read back the intended updated clean roster/identity and PG15–19 mapping; #1297 confirms clean catalog initial commit but does not independently establish the #1288 roster adoption. Use the existing q3c normal producer evidence (including current corresponding-source and DLL join) for actual package evidence. |
| packageInfo wording | #1291 | Read back the adopted declarations; confirm the actual produced PACKAGE-INFO fields rather than historical staging text (existing plpgsql_check MIT and pg_partman nonofficial notice scope). #1289 component rerun is separate. |
| bridge runtime dependency | #1294 / #1295 | Apply the real same-major provider injection in actual clean source; verify real original provider receipt and consumer runtime/cleanup using the existing bridge procedure. #1295 is record-only; old analysis/timeseries direct GET replacements are not claimed, and prior technical 28/28 is not a clean production observation. |
| WinFlex supply | #1293 / #1296 | Use the existing fixed 2.5.24 SHA/size/member receipt and actual same-Run original GET, existing local producer argument, use and deletion; inspect the candidate result. |
| PG core supply | #1293 / #1296 | Same existing same-Run process with the exact 15.20 or 16.16 matching archive, required source members and producer output. |
| curl supply | #1293 / #1296 | Same existing same-Run process with exact curl 8.24.0, COPYING and required members, actual normal producer output and deletion. |

No actual closure is asserted merely because six candidate inputs were prepared. Existing #1296 direct argv is available for supply items and #1295 local record argv for the bridge item. This PR does not repeat them.

## Why the direct dispatcher needs the one-row selector

#1207's actual clean observation (HEAD aadcc6230ae7fe091911a60e540c5bc1b0620034) records its existing workflow input as **extension only**; submitting extension=q3c alone would select all five PG versions. Do not do that when requesting one slot. The publicly accessible scripts/resolve-matrix.ps1 byte identity c4aeb906e25daeff7c67898ab1806b4eb56e246f exactly matches #1207's observed actual clean resolver blob. This draft inserts an optional SelectedPostgreSqlMajor parameter and selects one already validated eligible row immediately before the existing matrix serialization. Zero/omitted retains all old behavior. Source, version, license resolution and lifecycle checks remain byte-identical; this is scope selection, not a new gate.

Real clean workflow .github/workflows/build-extension.yml observed blob at #1207: ca4707bd616cdf3c9f636c8a81c5f80250cdf943. Raw private workflow unavailable to Dot (404); Muse must inspect and apply the following existing manual-input connection directly to the actual clean workflow. Do not substitute the public reusable workflow (different blob) or overwrite #1289/#1293.

1. Transfer only scripts/resolve-matrix.ps1 delta from this PR (public preimage exact match; hunks at old line 10 and 386). If actual clean resolver has changed, retain its changes and transplant those two semantic hunks.
2. In the actual clean workflow's existing workflow_dispatch.inputs, retain extension as before and add the following optional scope selector:

       postgresql_major:
         description: Only the chosen supported PostgreSQL major (0 retains existing matrix)
         required: false
         type: number
         default: 0

3. At the actual workflow's existing resolver call, expose the new input as REQUESTED_PG_MAJOR (env: REQUESTED_PG_MAJOR = ${{ inputs.postgresql_major || 0 }}), append only the following argument to the existing call:

       -SelectedPostgreSqlMajor ([int]$env:REQUESTED_PG_MAJOR)

   Keep the existing matrix job consuming the resolver output. No changes to checkout, existing SDK, credentials, signing, output, auth or producer behavior. Inspect the real clean workflow's current input and invocation form after transfer and confirm exactly one normal Windows build row is selected before dispatch.

## Muse's first single-slot dispatch input

After the above actual clean readback and genuine per-slot scope, use the actual candidate ref and its independently confirmed current HEAD (not the historical frozen/private-prep HEAD and not the staging branch):

    gh workflow run .github/workflows/build-extension.yml --repo pgextwin/build-clean-candidate --ref "$ACTUAL_CLEAN_REF" -f extension=q3c -f postgresql_major=15

Exact existing source segasai/q3c v2.0.6, commit 36a237667878cb8e8ece5fe98cc0d703cb056a28, tested PG15.20, license GPL-2.0-or-later, normal unsigned candidate. Expected output q3c-pg15-windows-x64, q3c-v2.0.6-pg15-windows-x64.zip, same-name .sha256 and .spdx.json, smoke marker Q3C_SKY_INDEX_REGRESSION_OK assertions=8. Reuse #1207 existing checks for actual Run/attempt and artifact/ZIP digest, metadata, SPDX, license, genuine source/approval and exact corresponding source archive SOURCES/q3c-2.0.6-corresponding-source.zip / finalized DLL same-build join. Return actual Run number and existing receipts, privately; no formal inclusion, signing or published release.

The selected q3c slot does not require any of the new fixed-supply categories. Actual clean dispatch HEAD and original Run values are null in the input file, not invented. Until the actual workflow learns the selector, do not submit the existing five-job extension-only dispatch.

## Reproducibility

Offline Python exact reversal restores the original resolver Git blob. Existing #1207 q3c input pins matched, five-row fixture default unchanged, PG15 selects exactly one original row, noneligible and duplicate fixtures refuse an ambiguous request. This models the selector; PowerShell and real clean workflow were not run. New source selector and input are candidate only. No clean/private HEAD change, dispatch, merge, formal inclusion, publication or signing.
