# Website and catalog parity

Muse checked 92 of 92 entries, up from zero. Live exclusion coverage remains 8 of 29. The clean catalog has no branches. This is a review snapshot only. Production remains 5/296 and rollback and canary remain on hold (#1221).

The live catalog advertises 53 extensions. Only 52 belong to the seed's 63. The extra listing is sslutils, still offered for five PG majors despite the seed's exclusion over conflicting license notices. Keep it out of the proposed central list. Count it once among the 21 pending exclusions.

| Surface against #1186 | EN | JA |
|---|---:|---:|
| Seed index and README, each | 63 + 29 | 63 + 29 |
| Live cards, linked detail pages and name search, each | 52/63 | 52/63 |
| PG filter matching seed majors | 52/63 | 52/63 |
| Matching PG pairs | 250/296 | 250/296 |
| Detail license and searchable license text | 52/63 | 52/63 |
| Dedicated license filter | 0/63 | 0/63 |
| Diff class display and filter | 0/63 | 0/63 |
| Structured extension limits and filter | 0/63 | 0/63 |
| README catalog link | 1/1 | 1/1 |
| README individual extension links | 0/63 | 0/63 |
| Live inline exclusions and tracked README table, each | 8/29 | 8/29 |
| Index link to inline section | 1/1 | 1/1 |
| Separate exclusion page linked from index or README | 0/2 | 0/2 |

## Next review

Muse is the proposed owner for each row. Add ip4r, pg_background, pg_bulkload, pg_jobmon, pgsentinel, pgtt, pguint, plan_filter, pllua, q3c and safeupdate. Verify their missing default licenses. Reconcile versioned labels and class slot drift with #1216 before mapping #678 classes to website filters and CLI --parity. The reference covers C33 N15 D6 R8 P1. Seven rows carry limits review notes including the unresolved pg_bulkload conflict. The other 56 lack confirmed notes. General installation warnings and preload requirements do not establish per-extension limits.

Prepare a separate page per language with 29 reasons, linked official URLs and review dates. Link both indexes and READMEs. Keep five watch notes separate. The seed previews list IDs and PG majors plus localized exclusions in plain text. They lack interactive search, detail pages, linked HTML destinations and visible review dates. CLI landscape data mentions 53 target central IDs and 12 exclusion IDs across several statuses. Those mentions earn no website cutover credit.

## Evidence and test

On 2026-12-26 compare #1186 at 21ed25cd and #1198 at df413f95 with catalog READMEs at 69cebbe3 and the live https://pgextwin.github.io/catalog/ en/ and ja/ indexes. Follow each card permalink and compare language, canonical URL, PG rows and license against filters.e51813cc687a.json. Check site.js and toolbar controls separately. The filter payload identifies 5afd8cda. Both indexes matched #1198 captures. All 106 linked detail pages were retrieved. Static observations only, without browser interaction or probing unlinked routes.

Read manifest.json for individual actions, live URLs, capture SHA-256 values and #1216 reference fields. Null means absent, unconfirmed or inapplicable. Search means a central search record. Seed flags mean preview row presence. Run `python3 test_offline.py` here to recount the snapshot without fetching pages.
