# PL/Lua PG16 historical replay

[Route #923](https://github.com/pgextwin/pgextwin-build-staging/pull/923) requires a local Lua archive adapter splice before slot verification. The #1077 comparison used the unmodified candidate. Its adapter exactly matches the splice input. The route carries the transformation and pins, with no complete adapter in its tree. This is a missing preparation step in the replay. Neither a new validator pin nor a grant fixes that step.

| Adapter state | Bytes | SHA-256 |
| --- | ---: | --- |
| Frozen input | 7579 | e093c4af0b8e1e66fba50aeb25293a29d79a7f9aa2183b205537bd6023a65f17 |
| Required by #923 | 8194 | d3af9793b13d1026dcc0c7062ebae14112e1e8806ecaff485b248f53c67524a4 |

Run offline with trusted local checkouts of candidate 095ebfc6f48b97d6163b190e1e4e95f8feb2608f and staging 4198a81307a82361fcc017d3f7137afefa3e9edc.

    python3 -B docs/pllua-adapter-fix-v1/replay.py <candidate> <staging-923>

The test reproduces EXACT_PLLUA_RECIPE_BYTES, calls the existing splice on a temporary recipe copy, then checks BUILD_COMPARE and rejects a one-byte mutation. Only PG16 exists among PG15–19. The other four are inapplicable.

The historical helper comparison moves from 179/180 to 180/180 with that temporary substitution. The frozen metadata lookup covers the original recipe only. It does not bind the changed tree. Frozen results remain 179/180. No new frozen direct input can satisfy both hashes. Any future execution needs a separately reviewed candidate with regenerated bindings and genuine Lua grant and receipts. No execution or approval here.
