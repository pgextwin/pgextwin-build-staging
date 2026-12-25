# Static PGPORT scanner findings versus actual guard readiness — NO-GO

Independent corrective draft on exact #619 `c09e6bda29de03dcca1fa9097d99eac225f87319`. The original Gemini-authored branch and its historical results are unchanged, as are #609/#641/#622. Priority #654 PGPORT-APPLY is still 0/1 and PGPORT-LIVE still 0/3. This is offline source-scanner accuracy only; the existing owner-approved sequence (formal publication confirmed first, then SEO and actual PGPORT work, then individually approved upstream contact) is unchanged. No actual guard/port metadata or PowerShell script is applied, and the scanner is **not** a new prepublication gate.

## Reproduced

The actual #619 scanner returned repositoryGuardReadiness PASS for 11 virtual repository cases that did not prove actual readiness: empty or incomplete metadata, duplicate or float central major, missing schema, comment or string-only range markers, unrelated range constants, comment-only smoke port reference, missing scan scripts, reversed lexical fallback condition. Several were already identified as unsafe lexical evidence in #641; until now the standalone #619 output itself was uncorrected. Two lexical false-absence cases (multiline range marker and lowercase PGPORT reference) also reproduced. These are in-memory source-text fixtures; no Windows, PowerShell, network, host or runtime behavior is simulated as real.

## Existing meaning, not extra gate

- Preserve the pure candidate-port numeric screen. A candidate outside the default dynamic range is **static only**. Record exact central PG15–19 metadata coverage and invalid/duplicate major shape; archived PG14 is reported separately, not counted as an active central blocker.
- The text scanner reports **lexical findings only**. TestPort entry range markers distinguish absent text from present-but-unverified text. Neither is proof of actual guard control flow, and a clean lexical scan cannot set repository guard readiness to PASS. Preserve validator-executed status and historical schema, but keep repository readiness HOLD with the existing #641 actual-route boundary; report static finding classification separately.
- Case-insensitive references, whole-line comment exclusion for references, and reversed lexical range-condition order improve the relevant findings. A multiline pair of markers is text-only, not a verified guard. This is not a PowerShell AST/control-flow implementation. Inline comments, here-strings and arbitrary script semantics can still make lexical hints incomplete or noisy and require the existing actual-route review.
- Existing legacy counts `smokeFilesCleanPassed` and `entryScriptsMissingDynamicGuard` now explicitly mean no matched lexical findings and no observed range-boundary markers, respectively; the explicit fields and unverified-marker category avoid presenting these as execution evidence. No new formal criterion, no changed #641/#622 trusted inputs.

## Executed

    python3 -B docs/pgport-smoke-guard-validator-v1/test-static-boundary.py

Optional `--prior-script <EXACT_619_SCRIPT>`, `--retained-root <AUTHORIZED_EXISTING_PRIVATE_SOURCE_TREE>`, `--reviewed-622 <EXACT_EXISTING_622_SCRIPT>` reproduce prior output and extend the read-only regression.

Fixed 26/26: 11 readiness false positives now HOLD, two lexical false-absence corrections, two archive/clean static boundary cases, eight original #619 self-test groups, one actual retained read-only scanner comparison, and two new output schemas refused as actual isolation receipts by the exact existing #622 boundary. On the selected actual retained candidate, 75 files were read and unchanged (metadata file1, smoke63, scripts11) with old/new numeric/candidate/legacy finding counts equal: metadata6 failures including central5, exact55432 lexical matches3, fallback3, entry missing markers2; the old public53 / earlier private64 smoke records are separate snapshots, not silently merged. Historical #619 PR results remain unchanged. No private source lines are published. Actual Windows netsh/bind/start0, guard apply0, formal0/296, diagnosis296/296 and repair0. All six true blockers remain HOLD; no dispatch, merge, signing, publication or external operation.
