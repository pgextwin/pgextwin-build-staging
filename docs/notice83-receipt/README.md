# NOTICE producer receipt proposal

Offline input for #1099 and #1195. One receipt per successful final matrix job.
No workflow change, dispatch, adoption or formal closure. Synthetic success
measures schema applicability only. Requires Python 3 and jsonschema 4.18+.

## Capture in build-extension.yml

1. In the existing normal job record run.version = notice-receipt-v1,
   repository, workflow path, workflowSha (github.workflow_sha), runId and
   attempt (integer github.run_id and github.run_attempt), job (github.job),
   slot (extension|major), head (actual git rev-parse HEAD), mode and purpose.
   Only an independently identified final build can set purpose=final.
   A diagnostic run cannot be relabelled. Compare checkout with approved
   target separately. Workflow revision and checkout are distinct.
2. At resolution inside invoke-central-build.ps1 record recipe.recipeSha256
   from the effective per-major recipe actually consumed, using the same
   effectiveRecipeSha256 computation as the #1099 plan. Never substitute the
   expected pin. Capture context at each observation as the five run fields
   slot, runId, attempt, job, head. Store as recipe.context,
   verification.context and package.context.
3. Retain the actual Invoke-PackageLicenseVerification upstream result.
   Set verification.upstreamResult=pass only on explicit success for all
   selected inputs. A VerifyLicense flag or ZIP presence is insufficient.
   After finalization match verified bytes to packaged files and compute
   verification.licenseSetSha256 per #1099 binding.py, SHA-256 over
   json.dumps(roster, sort_keys=True, separators=(',', ':')).encode()
   with roster mapping selected zip_only_notices member paths to lowercase
   SHA-256 of member bytes. Record verification.zipSha256 over that ZIP.
4. Require exactly one inner ZIP. Record package.zipSha256 from the sidecar
   step and package.artifactName from the upload name. Give the existing
   package upload id package. Collect package.artifactId (integer artifact-id)
   and package.artifactSha256 (artifact-digest, lowercase hex without prefix)
   from that step. Keep observations.json in runner temp with exactly the
   run, recipe, verification and package objects above. See sample() in
   test_receipt.py for the complete input shape.

Proposed steps immediately after package upload, once capture is implemented
and the validator and dependency are available on the runner.

```yaml
- name: Emit NOTICE producer receipt
  shell: pwsh
  env:
    PACKAGE_ID: ${{ steps.package.outputs.artifact-id }}
    PACKAGE_DIGEST: ${{ steps.package.outputs.artifact-digest }}
  run: |
    $obs = Get-Content "$env:RUNNER_TEMP/observations.json" -Raw | ConvertFrom-Json -AsHashtable
    $obs.package.artifactId = [long]$env:PACKAGE_ID
    $obs.package.artifactSha256 = $env:PACKAGE_DIGEST -replace '^sha256:', ''
    $obs | ConvertTo-Json -Depth 8 | Set-Content "$env:RUNNER_TEMP/input.json" -Encoding utf8NoBOM
    python docs/notice83-receipt/receipt.py emit "$env:RUNNER_TEMP/input.json" > receipt.json
    if ($LASTEXITCODE) { throw 'Receipt emission failed' }
- name: Retain receipt separately
  uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9
  with:
    name: notice-${{ needs.matrix.outputs.extension_name }}-pg${{ matrix.major }}-${{ github.run_attempt }}
    path: receipt.json
    if-no-files-found: error
```

## Offline replay

Run `python3 test_receipt.py` here. For one slot use
`python3 receipt.py check receipt.json expected.json inner.zip`.
Build expected.json independently in the observations shape from trusted
run/attempt and artifact metadata, selected target, build traces and #1099
slot pins. Verify the downloaded outer digest before extracting the inner ZIP.
Do not reuse producer input as independent evidence. The checker compares
fields and hashes inner bytes only. It cannot authenticate records, determine
final authorization or verify upstream sources. Missing traces remain HOLD.
A new HEAD or changed ZIP cannot repair historical provenance.
