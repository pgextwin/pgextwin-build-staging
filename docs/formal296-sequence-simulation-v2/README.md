# Formal integration rehearsal v2

Muse rechecked 296/296 slots from zero for this revision. **21 pass on paper and 275 remain blocked**, unchanged from #1095. Only five plpgsql_check slots have production output. No slot has a complete formal binding. The new records let reviewers start work. Owner confirmation 1/1 supplies no individual execution grants.

| Group | Slots | Paper pass | Blocked | Production | Measured progress |
|---|---:|---:|---:|---:|---|
| plpgsql_check | 5 | 5 | 0 | 5 | #1188 inputs 5/5, CLI and judgments each 0/5 |
| q3c | 5 | 5 | 0 | 0 | No new judgment measurement, formal binding 0/5 |
| Priority evidence gaps | 12 | 0 | 12 | 0 | #1194 searched 12/12, real evidence 0/12 |
| NOTICE | 83 | 0 | 83 | 0 | #1195 searched 83/83, individual 6/83, real and formal closure each 0/83 |
| Ordinary | 180 | 0 | 180 | 0 | #1191 inputs 180/180, frozen selector and adoption each 0/180 |
| Remaining | 11 | 11 | 0 | 0 | rum 5, pg_partman 5, pg_bigm PG15. No new judgment measurement, formal binding 0/11 |
| Total | 296 | 21 | 275 | 5 | Direct blocker overlap 0 |

## Review order and restart points

Roles below are proposed. Only offline review proceeds now. Steps 2–6 can advance independently where prerequisites allow. For actual slot order use the manifest array from #1095, including provider before consumer. A missing dependency stops that consumer without adding another direct blocker.

1. Muse checks freeze 095ebfc6 and the #1186 private pair (2/2 verified). Catalog seed ready 1/1, first commit 0/1. If pins or identities differ, stop and rebuild the affected comparison. Owner reviews #1200 separately (packets 4/4, decisions and merges each 0/4). Hold #1053 for license review, retain orafce 4.17.3 and pg_textsearch 1.6.1 pending #1052/#1051 review, keep #1040 outside the plan pending both fixes.
2. Muse checks the five #1188 packages against #651. The component reviewer still needs CLI reports, exits, install comparisons, testedVersion metadata, same-output runtime evidence and retest decisions. Recover exact bytes from run 51971960730 attempt 1 before considering retest. Withhold judgment on any gap.
3. Muse checks q3c PG15–19 and the remaining eleven against their frozen keys. Both groups lack fresh formal evidence, slot approval and execution envelopes. Recover matching originals first. For the eleven, reassess the bounded witness only where material changed or evidence is missing. Keep unmatched rows on hold.
4. Muse coordinates priority recovery with an unconfirmed producer custodian. Eleven mismatches and one absence remain. Recover record PG16 original frame and approval for cron 51957702269 and independently hash the approval. Reconcile other record majors against same-PG providers. Escalate incompatible analyze and timeseries IDs to the owner for a pin decision. Recheck provider and SDK prerequisites before consumers. Preserve prior runtime checks.
5. Muse asks the producer custodian (unconfirmed) to bind the six diagnostic records to genuine formal producers and recover same-run originals for the other 77. Require matching final ZIP, recipe, corrected SPDX, NOTICE text and license verification. On mismatch retain FINAL_PRODUCER_HOLD and resume at the missing original. Old release bytes and diagnostic approvals cannot close it.
6. Muse reviews 177 standard routes and two pg_hint_plan PG15/16 core routes. Return failed selectors to the route reviewer. Re-pin the pllua PG16 adapter before reassessment. Owner adoption requires a matching frozen selector and explicit decision per slot. Prototype replay grants nothing.
7. Future gate only. Owner supplies slot grants and the integration reviewer verifies genuine evidence, execution envelope and all requirements before formal binding. On interruption retain confirmed keys, reconcile uncertain history against originals and resume only unresolved gates. Never retry from key presence alone.
8. Muse checks #1198 display previews separately (29/29 prepared, 8/29 live, 21 pending, five watch notes excluded). Restore missing dates and link behavior before cutover review. Catalog owner holds migration pending initial content, identity and asset bindings, registry approval and separate signed feed readiness. Keep current display on failure.

## Offline verification

Run `python3 test_offline.py` here with assertions enabled. The manifest pins staging inputs and projects #1095 keys and requirements in order. Ordinary pairs mean frozen match and adoption. NOTICE triples mean verdict, individual judgment and formal closure. The test rebuilds the direct union from the three evidence maps and compares every outcome with v1. It checks 20 provider, eight SDK and 83 NOTICE edges. External nodes describe requirements only. This snapshot does not fetch originals, run builds or change formal state.
