# Standalone private worksheet wire identity (existing priority45)

## Select and bound the work

#654 P2 priority45 input preparation; 45 primary rows, 37 conditional runtime witness worksheets = 82 worksheet modes, not 82 slots or Runs. Actual priority decisions 0/45, actual prepared dispatch inputs 0. The P1 next scheduled signer observation, actual host originals (#656 SDK correction excluded), and actual private route remain dependent on real external inputs. No new gate, real data acquisition or owner authorization.

Exact #647 parent `7cea5111da24882fb9d149227538f5a112039a29`, unchanged reviewed plan blob `829a4e2331f26d4f00a71cef145713c5495e11e5`. The existing root lock fixes which rows are reviewed. The later local worksheet parser and comparisons still accepted numeric equivalence where the existing typed contract requires integer values, non-unique/non-list workflow input names, and ambiguous or nonfinite JSON.

28 wrong local **PREPARED_FOR_MUSE_FINAL_LIVE_PREFLIGHT_ONLY_NOT_DISPATCHED** results reproduced through the exact prior local CLI with in-memory **synthetic only** worksheets:
- 22 noncanonical wire cases (boolean/float counters and attempts; float SDK/member/WinFlex counts or repository ID; duplicate or non-list workflow input names).
- 6 ambiguous/nonfinite JSON cases (duplicate key including nested, nonfinite constants, overflowing float).

No genuine approval or real private worksheet is created, observed, output or retained. These did not perform a dispatch; the flaw is incorrect local worksheet validation.

## Minimal implementation

- Parse the existing private JSON files strictly: duplicate keys and nonfinite numbers fail closed. Unchanged raw-byte SHA, exact reviewed root and current scope restrictions. Valid finite auxiliary metadata remains permitted.
- Compare the existing integer-only receipt/count/attempt/repository fields with exact integer types. No change to expected values, expiry, scope, identity, approval, output permissions, SDK/source pin or allowed operations.
- Require the existing declared workflow input-name roster to be a list of unique strings with exactly the expected names. Order remains immaterial; no new input names or obligations.

Only `read_private_json` and `validate_future` plus two small helper functions change. No workflow code, transport policy, standard execution route or old branch changed. This is the standalone #647 preparation path; #622 and its integrated readers remain pinned to their existing #592 helper and are not silently repinned. Their independent actual receipt validation is separate and this PR does not claim its entire integrated execution path repaired.

## Reproduced and checked

| Test | Result |
|---|---:|
| Old wrong wire acceptance / corrected HOLD | 22/22 + 22/22 |
| Old ambiguous JSON acceptance / corrected HOLD | 6/6 + 6/6 |
| All 45 primary and 37 conditional worksheet modes (synthetic) | 82/82 unchanged |
| Existing denial cases | 7/7 unchanged |
| Reordered exact names / valid finite metadata | 1/1 unchanged |
| Existing root and code-boundary checks | 2/2 |
| New assertions | **148/148** |
| Previous #647 root regression rerun | **62/62** |
| Within #647: missing actual inputs | 45/45 HOLD |

Run the read-only regression with already retained reviewed inputs, not new external fetches:

```sh
python docs/final-candidate-dispatch-preparation-v1/test-private-worksheet-wire.py \
  --prior /local/exact-647-preparer.py \
  --corrected scripts/prepare-final-candidate-frame.py \
  --root docs/final-candidate-dispatch-preparation-v1/slot-plan.json \
  --prior-harness docs/final-candidate-dispatch-preparation-v1/test-reviewed-plan-root.py
```

The test verifies the exact prior script, root and prior harness blobs. The prior regression also ran with the exact original #592 preparer and same new code. [private-worksheet-wire-results.json](private-worksheet-wire-results.json) records the actual offline assertion results. Synthetic modes are not real approvals, runs, slots or runtime evidence.

Actual private inputs/approvals and reviewed standard workflow remain unavailable, so actual priority 0/45, actual SDK 0/5 and host 0/9, dependencies 0/28, diagnostic 296/296, repair 0 and formal 0/296 unchanged. No #651 follow-on, #652/#653/#655 or #656 modifications, no external data retrieval, formal operation, publication, signing, merge, repo changes other than this draft, workflow_dispatch or other CI. No dispatch target.
