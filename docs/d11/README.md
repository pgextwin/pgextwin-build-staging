# Keep the existing English and Japanese links

Muse completed both D11 language reports. All six surfaces were checked and none is ready to switch. Both languages have the same gaps. This recount uses the December 26 #1224 captures under #1231 and #1232. It does not establish current live behavior.

| Check | English | Japanese |
|---|---:|---:|
| HTML exclusion notices | 8/29 | 8/29 |
| README exclusion notices | 8/29 | 8/29 |
| Search records for intended central entries | 52/63 | 52/63 |
| Central PostgreSQL pairs | 250/296 | 250/296 |
| Links to separate exclusion pages from HTML and README | 0/2 | 0/2 |

Each language covers 92 target rows. The 11 missing central entries account for 46 missing pairs. Search records describe available extensions. Of 29 excluded IDs, 28 are absent from search and sslutils is still offered for five majors despite conflicting license notices. Those five pairs do not count toward the target. Search presence gives no credit for an exclusion notice.

Both HTML and README omit these 21 notices in each language.

    semver pg_uuidv7 hll pg_jsonschema periods sqlite_fdw icu_ext
    pg_hashids sslutils file_textarray_fdw pldotnet timescaledb_toolkit
    plpgsql_sec pg_statsinfo documentdb citus pg_similarity pg_mooncake
    pgsodium vectors pg_net

Keep HOLD pending complete bilingual pages, linked exclusions, corrected search and passing public checks for all five Windows versions. Windows results remain unknown. The owner must separately authorize any link switch after verification. Frozen 095ebfc6, owner approval 1/1 and production 5/296 remain unchanged.

Run `python3 test_offline.py` here to recount manifest.json. Each row records seed and observed majors plus per-language HTML notice, README notice and central search membership.
