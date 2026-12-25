# Source-tar observation byte identity — static preparation, NO-GO

Exact base #594 `a530099fd144d133b09f3eb1837563aea13867c6`. Priority #654 HOST9: the three still-unsupplied local source tar originals (PG15.20, PG16.16 and curl8.24.0). This is independent of the #656 SDK/core-observation correction and #660 final installed ZIP comparison: the code under review is the actual source-tar intake verifier, before extraction. #594's exact real source pins, selected required members, local-only staging/ownership/cleanup wrappers, prior/after identity comparison, adapters and workflows remain unchanged.

## Actual reproduced issue, in offline fixture

The old source verifier hashed the opened archive before and after member observation, but never verified the exact intermediate compressed bytes parsed by `tarfile`. With harmless in-memory alternate observations of the same synthetic file, it returned the original archive hash alongside a different required-member observation or member count. Eight cases reproduced across three archive formats/versions: one PG15 core member, three PG16 generated core members, one curl CMake member, and three roster-count substitutions. One was an identical compressed-size substitution. The immutable synthetic fixtures and actual stdlib tar reader/hash implementation are used; only test identity selection and file observations are simulated, not the production pins. No actual filesystem modification or Windows behavior is claimed.

## Existing identity requirement accurately bound

Retain the initial fixed archive hash (before parsing anything). Re-read exactly the already-verified byte count plus one byte maximum and require its observed compressed size/digest to match the initial approved identity. Only that immutable byte snapshot is passed to the existing tar/required-member observer. The existing final original hash check remains. The snapshot is bounded by the size of the already verified exact source archive; no extraction, additional reads from another source, new gate, temp archive, write, or execution. A failed comparison uses the existing ORIGINAL_CHANGED_DURING_CHECK disposition. Windows member/notice/generation rules and local staging controls stay as before.

## Executed self-test

    python3 -B docs/hint-http-local-source-handoff-v1/test-source-tar-observation.py

Optional `--prior-script <EXACT_594_SCRIPT>` runs the original reproductions with the same benign fixture. New 42/42: 8 new denials, 19 unchanged rejection cases, 3 normal synthetic source receipt cases, 6 existing public source identity checks (five PG versions and curl), and 6 unreviewed version/kind denials. Old 42/42 reproduction/regression including 8 false static receipts. Actual three required source originals were not provided/obtained; no actual positive host admission, Windows execution or build. This changes neither the six true formal blockers nor diagnosis296/296 repair0 formal0/296, host0/9. No dispatch, merge, signing, publication or external contact.
