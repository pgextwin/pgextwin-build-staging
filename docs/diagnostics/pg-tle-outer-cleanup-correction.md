# pg_tle #543 outer-cleanup correction candidate (inert; NO-GO)

## Bound observation, not target acceptance

Muse supplied the two original sanitized readback summaries; no failed-output ZIP or raw contents were needed. GitHub fixed #543 HEAD `03f5d18f0dc0215d2d17d3d2013f7f6ddf582dc8`, `ci/run.ps1` blob `8bfa4a9fd62386ef518c7b79fac22c554c8d19c9` is the sole patch target.

| Slot | Run / readback | Inner evidence | Outer evidence |
|---|---|---|---|
| PG17.12 | 51714171276 / artifact 17820496672, JSON 47,211 B SHA-256 1ddbc6152ce97c9efb2f95bc554c6a49764d7ce1002bc70b963362e7b68f455b | exact 10/10, exit 0, old #532 baseline, cleanupSafe=true; aggregate core/readiness/cleanup true | SUITE_INCOMPLETE; taskRemoved=true, egressRulesRemoved=false, workspaceRemoved=false |
| PG19.0 | 51714449174 / artifact 17820636541, JSON 45,817 B SHA-256 ce54520f2de1b61f5749b8b046add5ebe6524f3687b498e66a15d36284ff3899 | same scope and result | same outer flags |

Both observations retain formalBindingCount=0. They do not qualify the new #537 patch. The old receipt's reasonCode is absent. True approval file rehash is separate from the pointer. The PG17 and PG19 pointers are respectively 08c0e61a0560d3dc26b4ab8ad0ce43c8ee43a14bc7f65dac8cb1ccba38d2f2fa and 99d297cf1d4067cf5b92a48e4cc243b252ea64e7dc63e5002eb883c422055093.

## Concrete outer-harness defect candidate

At original lines 134–152 the task may already be unregistered before the PID-file check. The expression capturing an if statement's output assigns an empty collection through the output stream. The assigned value can become an absent or scalar value rather than an array. Its Count property is consequently not reliably safe under StrictMode 3. If it throws at the next line, the catch reports a failed combined cleanup before the owned firewall-group removal or workspace removal is attempted. That sequence is consistent with both observed flag triples; the actual failing statement in these past runs is **not proven**, because no exception class/phase was retained. A remaining owned process, a firewall operation failure, or another cleanup exception is also consistent. No retroactive PASS.

Primary PowerShell references: [language specification section 7.1.7, array subexpression](https://learn.microsoft.com/en-us/powershell/scripting/lang-spec/chapter-07?view=powershell-5.1), [arrays](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_arrays), [strict mode](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/set-strictmode).

## Minimal correction and evidence

The adjacent inert unified patch changes only the #543 cleanup script, after the worker receipt has been collected. It initializes an actual empty array and uses a separate conditional assignment to the array subexpression, with terminating PID-path/enumeration errors. It records fixed stage labels, exception type/category/line number only, owned process/PID-file counts, cleanup operation progress, path absence, the legacy ownership flags and combined cleanup gate. It records no exception messages, real credentials, raw logs or extra file contents. The existing exact owned-resource actions and live/ownership predicates are unchanged, and the existing failure downgrade/exit remain unchanged. No retry or broadened cleanup scope is added. It does not alter staging/original access, runtime SQL, egress policy, scheduled task identity, privilege, fixture or expected files. It is not applied by any workflow.

- Preimage: 10346 B, SHA-256 `d755e5e74b7db813d26c65f59faa199fb8bbfc51b0c9529e65ca58f19a526914`
- Proposed postimage: 12700 B, SHA-256 `d7e777a04a4439f8dc8f1c17db679bb1412e89335a9381bac5459debe19f5076`, Git blob `84cb3c2830333b4ad3a027251c730e89c6918e06`
- Inert patch: 6398 B, SHA-256 `9b634e491f15a531e19f28cfd734b586aee8142d088709aeedb948f10c3fc30d`
- Strict positional hunk application 3/3; static invariant checks 13/13. This is **not** a PowerShell compile/runtime result. The local evidence environment has no pwsh. The separate pure synthetic script must be run with StrictMode 3 on the selected Windows runner before integrating this patch. It neither accesses nor changes the actual OS resources.

The field legacyFirewallGroupQueryReturned means the original query command returned, **not** that its suppressed errors were independently classified or that both firewall stores are empty. Likewise the old taskRemoved/egressRulesRemoved are control flags, and the old workspaceRemoved is a combined gate. Before target acceptance, require trustworthy successful owned-resource absence verification in the actual Windows harness, not merely these booleans. If absence cannot be established, fail closed, preserve the evidence, and keep HOLD. No live-process termination or non-owned cleanup is authorized by this proposal. Treat the original pending restart and legitimate policy observations as separate from controlled runtime validity; follow #546 and #539, not just the legacy aggregate.

## Supply and integration gates

#544 PG17 static preflight Run 51715398600 completed success (exact HEAD 5e5d68ab2fafc66946af689b8fab6a01cb9aefa5, artifact 17820856898, true approval 524e1ff205caa09dc8bed3be0fba6f7d388ff3518dce01c312651363cf9daaf0 matched by Muse, epoch 1798168479). All 32 candidate headers were present, static syntax-only probe and dumpbin succeeded; no target build/link/runtime. This remains static partial evidence, not #537 closure. PG19 contracts are distinct. Use exact new patch-bound #537 supply and the independent #546 requirements. Keep fixed 10/10 and actual normal lifecycle outcomes independent from outer cleanup; neither old baseline nor this proposed cleanup correction qualifies #537.

No existing PR is updated. No active workflow, no dispatch. On new target-supply integration only, compare this patch against an exact fresh canary harness and independently verify it still preserves all original strict gates. Require actual PowerShell 0/1/N cardinality results and actual outer post-cleanup absence for owned resources, normal accepted/rejected policy outcomes as approved in the existing diagnostic scope, fixed regression, exact SDK/built-source binding, independent true approval, normal shutdown. The old two failed runs are not to be repeated or reclassified. Current diagnostic tally 286/296, 10 repair pending, formal 0/296 unchanged.
