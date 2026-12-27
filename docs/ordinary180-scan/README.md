# Ordinary180 wave signature replay

Muse • read-only • Python 3.10+

Use extracted build-clean-candidate trees at f285ef1c57b9bc5035a545d015216cee22e2f301
(old) and 01b8be6266b5054ec5f5f695828309f8c1e22beb (current).
Use staging #1191 manifest.json at 6136259cda35cfd452121b4e4dd3629a41a5dca4
for the slot list. Supply unconverted lib/pgut/pgut-be.h from
ossc-db/pg_bulkload at 7e12cbee7afabf3a0fbdf12d62d6989e294d160e
(SHA-256 8bc2e567041508a80ecab7196552a8818a39a926b8c9ef7c320db40ae1a9f306).

    jq -r '.slots[].slot' manifest.json > slots
    python3 scan.py current slots pgut-be.h
    python3 test_scan.py old current slots pgut-be.h

| Signature | Old slots | Current slots |
|---|---:|---:|
| Windows checkout without prior LF protection and patch or hash sensitivity | 58 | 0 |
| Missing Python module | 5 | 0 |
| Patch file without adapter reference or visible apply | 9 | 0 |
| Pin mismatch or malformed commit | 0 | 0 |

Counts overlap. Old pgsentinel PG15 lacked support and is listed separately
before evaluating the signatures. PG15 intentionally skips the PG16+ patch
in the current adapter. Only six old slots had observed line-ending failures.
Nine old patch signals cover pg_background (5) and pgsentinel (4).

This is an offline text and AST scan. It checks direct imports in the
non-GitHub checkout helper and literal adapter Python helpers, patch names
and the presence of a non-check git apply in the adapter or delegated helper.
It checks major-specific commit syntax, literal HEAD comparisons and the
pg_bulkload original header hash. It does not resolve dynamic imports, prove
per-patch execution, fetch every upstream object or validate production ZIPs.
No workflow or adoption changes.
