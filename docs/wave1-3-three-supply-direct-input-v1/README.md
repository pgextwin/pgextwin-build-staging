# Wave1–3 WinFlex / PG core / curl direct candidate caller

Follow-up to #1293, which supplied the generic same-Run fixed original callback. This adds concrete per-slot producer input values and the actual existing normal producer argv connection for all three previously defined supply categories, without copying or replacing the original downloader, verifier, #1293 code or production runner. #1294's bridge candidate and #1295 code unit are unrelated and not recounted.

The public source preimage at #1293 94f9e0766af582ca488b969bf0f1944be4bd6f1c has actual extension manifests and adapters for pg_tle, pg_hint_plan and http. Four original specs are from reviewed #920 host-original-lock (blob 780f28400f4ae306792a58fb8d53039edc85aeb8); matching actual receipt pins and observed archive values come from #821 evidence (blob 118d0e5ab2efbd98658ff6af7c4735d2f04d0395, Run 51808551945 / artifact 17857825772). All original bytes from that old Run were deleted.

| Existing supply | First direct input example | Local runner argument |
| --- | --- | --- |
| WinFlex 2.5.24 | pg_tle PG15, or pg_hint_plan PG17 | -PinnedWinFlexArchivePath |
| PostgreSQL core source 15.20 / 16.16 | pg_hint_plan PG15 / PG16 | -PinnedPgCoreSourceArchivePath |
| curl 8.24.0 | http PG15 | -PinnedCurlSourceArchivePath |

The exact fixed URL/size/SHA, source commit, prior receipt file size/SHA, required grant values and local argument are included in supply-inputs.json for the existing affected slots (15 total). They are **unsigned required input values**, not a genuine approval, and do not change any formal scope or denominator.

## Direct input and actual same-Run call

Print one existing slot's immutable inputs:

    python3 clean-supply-input.py --slot 'pg_hint_plan|15'
    python3 clean-supply-input.py --slot 'pg_tle|15'
    python3 clean-supply-input.py --slot 'http|15'

After Muse verifies the actual clean runner and existing source/SDK/Run/approval, use the module's run() from the enclosing same admitted Run. Pass the original verified approval mapping and original #821 raw host receipt bytes, the existing reviewed host-intake-9 module (#920), #1293 clean-pinned-supply module, actual owned run root, actual candidate HEAD, actual clean runner path, and unchanged existing central normal argv (including ExtensionName, MatrixJson, UpstreamRepository, BuildCommit, BuildMode). The helper constructs the actual PowerShell producer call, preserving all existing arguments and adding only the one selected local source parameter through #1293. The existing host receipt rehash and selected normal source/major/HEAD remain explicit; no approval is created by this module. No separate run acquires or retains the original.

Example call inside the existing authorized producer:

    result, receipt = clean_supply_input.run(
        slot=actual_slot, document=loaded_supply_inputs,
        actual_head=verified_actual_clean_head,
        original_verified_approval=original_verified_approval,
        original_host_receipt_raw=original_verified_host_receipt_bytes,
        host=reviewed_host_intake_module, owned_run_root=actual_owned_run_root,
        supply=reviewed_pr1293_supply_module,
        actual_clean_runner=actual_clean_runner,
        actual_central_args=unchanged_normal_producer_args)

The candidate actual source preimage is still unobserved here; Muse must inspect and use only the matching #587/#594/#675/#1293 local semantic hunks and preserve #1289, not overwrite the clean runner with a stale public version. Genuine current per-slot approval and real same-Run receipt remain with Muse. No GET, original output, CI, dispatch, merge, publication, signing or formal inclusion here.

## Executed offline

Python compile PASS; actual source manifest/adapter Git-blob and exact source-pin checks 15/15 over the three actual public manifests and three adapters; actual #920 lock/#821 evidence/runner argv mapping checks 15/15; virtual executable caller checks 15/15 (receipt mismatch and extra source argument rejected) with synthetic fixtures only. No Windows source execution, real original bytes or genuine approval used in offline tests.

To repeat with reviewed sources:

    python3 test_clean_supply_inputs.py --host-lock <exact-reviewed-host-original-lock.json> --host-evidence <exact-reviewed-hold-data-01-closure-evidence.json> --staging-root <exact-1293-checkout>

Three supply categories now have concrete operator inputs and caller integration as candidate preparation. This supports Muse's Wave1–3 candidate progression from the accepted 3/6 toward 6/6, but **actual supply execution/clean application is not claimed**. No new gate or denominator and no recounted bridge or packageInfo.
