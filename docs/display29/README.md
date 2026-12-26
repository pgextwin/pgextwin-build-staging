# Non-included display review

All 29 entries are ready for cutover review. Eight appear today and 21 still need to be added. The two live pages and both catalog README tables agree. No site or catalog change was made.

| Surface | Current | Private #1186 preview | Remaining presentation work |
|---|---:|---:|---|
| English page | 8 | 29 | Show dates and make URLs clickable |
| Japanese page | 8 | 29 | Show dates and make URLs clickable |
| README.md | 8 | 29 | Show dates |
| README_ja.md | 8 | 29 | Show dates |

All 29 seed records have Japanese and English reasons, a last review date and an official HTTPS URL. Zero have missing fields. Dates come from lastReviewedOn. The old tier has no such field, so legacy dates are null. URL presence was checked without visiting upstream sites.

## Keep these eight IDs and refresh their text

pgroonga, pg_lockout, pg_prohibit_commands, pgagent, edb_language_pack, asp_bluefin, postgresql_minor_updates, edb_commercial_tools.

## Add these 21 in the same change

semver, pg_uuidv7, hll, pg_jsonschema, periods, sqlite_fdw, icu_ext, pg_hashids, sslutils, file_textarray_fdw, pldotnet, timescaledb_toolkit, plpgsql_sec, pg_statsinfo, documentdb, citus, pg_similarity, pg_mooncake, pgsodium, vectors, pg_net.

## Review as one set

Muse is proposed for technical integration. Use the ordered seed objects in manifest.json as the items array of site/data/not-included.json. Keep the five watch notes separate. Replace the first tier in both localized panels and regenerate both not-included-section README blocks together. Preserve the surrounding pages. Check each ID once per surface, with the localized name and reason, date and working link markup. Hold the whole set on drift. The private previews still require a production renderer and a separate cutover decision.

## Evidence and replay

On 2026-12-26 UTC both catalog URLs in the manifest returned HTTP 200. The cli-unsupported table row IDs matched the first tier on pgextwin/catalog main at 69cebbe3. Both tracked README first tables matched its ordered names and URLs. Full file hashes accompany the observations. Counts exclude the second tier.

This joins #1067 preparation, #928 and #1073 review work and the #1100 additions to the complete #1186 seed. Run `python3 test_offline.py` here to check the captured split, four surface records and reconstructed seed hash. Pass the generated #1186 directory as the first argument to verify actual preview hashes and localized lines too. Neither mode refreshes live data.
