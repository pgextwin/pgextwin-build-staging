# [PRE-PUBLICATION DRAFT] EN/JA Confirmed-Facts Correction Pack

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Non-destructive drop-in correction pack auditing **23 staging draft PRs (`#1927`–`#1953`)** against confirmed release facts.
> Existing PRs were **NOT** modified. No formal inclusion, publication, signing, merging, upstream submission, catalog/build write, or public posting has occurred.

## Correction Pack Summary

- **Correction pack units**: **0 → 96** (`EN: 36` / `JA: 36` / `shared structured field: 24`)
- **`vectorscale` `windows.2` / `windows.3` initial-release contradictions**: **0** (already unified to `windows.1` or excluded across all 23 PRs)
- **PRs with confirmed-PG-major placeholder replacements (`{{CONFIRMED_PG_MAJORS}}`)**: **9 PRs**
- **Verified clean / no correction needed**: **14 PRs** (`#1927, #1928, #1929, #1931, #1932, #1933, #1934, #1935, #1939, #1940, #1941, #1942, #1952, #1953`)

## Per-PR Breakdown

| PR | Total Units | EN | JA | Shared |
| --- | ---: | ---: | ---: | ---: |
| `#1937` | 8 | 4 | 4 | 0 |
| `#1938` | 4 | 2 | 2 | 0 |
| `#1943` | 12 | 4 | 4 | 4 |
| `#1944` | 6 | 2 | 2 | 2 |
| `#1946` | 6 | 0 | 0 | 6 |
| `#1947` | 12 | 6 | 6 | 0 |
| `#1948` | 18 | 6 | 6 | 6 |
| `#1949` | 18 | 6 | 6 | 6 |
| `#1951` | 12 | 6 | 6 | 0 |

## Verified Clean (No Correction Needed — 14 PRs)

`#1927`, `#1928`, `#1929`, `#1931`, `#1932`, `#1933`, `#1934`, `#1935`, `#1939`, `#1940`, `#1941`, `#1942`, `#1952`, `#1953`

> Full `before` → `after` EN/JA replacement table (96 entries with exact `pr`, `headSha`, `sourcePath`, `extension`, and `fieldPath`) is defined in `en-ja-confirmed-facts-correction-pack.json` and validated by `test_en_ja_confirmed_facts_correction_pack.py`.
