# wrappers 1B staged measurement (candidate only)

Owner decision 2027-01-01: expand wrappers beyond auth0_fdw in stages.

- stage1: auth0_fdw + Tier1 pure-Rust HTTP/REST 4 (stripe, logflare, airtable, firebase) = 5 FDWs
- stage2: stage1 + Tier2 cloud SDK / DB protocol 9 (bigquery, clickhouse, cognito, dynamodb, s3vectors, mssql, mysql, mongodb, redis) = 14 FDWs
- stage3: stage2 + Tier3 Arrow/C++/Wasm 4 (s3, iceberg, duckdb, wasm) = 18 FDWs (all except helloworld sample)

Each frame: PG15-18 Windows x64 MSVC build of supabase/wrappers v0.6.4
(1f5b3f69) with the stage feature set, cargo-about/cargo-deny license
check in-runner, CREATE EXTENSION + CREATE FOREIGN DATA WRAPPER for every
enabled FDW, candidate ZIP member check. Receipt JSON only is uploaded;
THIRD_PARTY_NOTICES original is generated in-runner only and the final
original is regenerated after the scope decision. No formal inclusion,
publication, or signing.

Stage2 license note: webpki-roots (0.26.11 / 1.0.3) is CDLA-Permissive-2.0,
added to the candidate accept list for measurement; final license
acceptance is part of the scope decision.
