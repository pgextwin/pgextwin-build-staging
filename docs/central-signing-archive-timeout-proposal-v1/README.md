# Central signed main package archive timeout: bounded repair proposal (NO-GO for deployment)

## Observed incident, not a product/build failure

Public build Run [51773065058](https://github.com/pgextwin/build/actions/runs/51773065058), schedule attempt 1, 12/25 19:49:05–20:42:23 JST. The exact job [160069188870](https://github.com/pgextwin/build/actions/runs/51773065058/job/160069188870) failed in `Recheck the authorization and upstream bindings`. Direct GitHub job-log read (not the previously truncated CLI transfer) at 20:41:30 JST records only the bounded failure:

```
{"error_code":"AUTH_INTENT_MISSING_OR_INVALID","detail":"<urlopen error timed out>"}
```

The preceding step started at 20:40:28; module import warning at 20:40:30 and timeout at 20:41:30 match the 60-second socket timeout. This is not an observed content SHA mismatch or owner/intent rejection. The pinned signer calls `central-signing-auth.py::verify_runtime`, then `verify_build_source`, which checks the protected caller, extension source and signer pin and rehashes the pinned upstream archive via `upstream_digest→upstream_source.archive_sha256→urlopen(timeout=60)`. No other network operation occurs in that binding path. The ordinary `URLError` currently reaches `main`'s generic invalid-intent handler, explaining the misleading code. Exact point within transport beyond `urlopen` timeout (remote service, route, runner) is unknown; do not claim upstream server outage.

- Today: 512 jobs, 510 success / 1 failure / 1 skipped. PG17 package job 160055372906 success. PG18/PG19 package and attest success (attest 160067763934 / 160066307854). PG17 authentication and both signature steps skipped; aggregate `verify_central_claims` job 160075621134 skipped because its signer dependency failed. Exact artifact metadata confirms intended current intent artifact exists, PG17 signed and claims artifacts absent, PG18/19 signed artifacts present.
- Yesterday: [51567992083](https://github.com/pgextwin/build/actions/runs/51567992083), attempt1, all766 jobs success. PG17 attest 159399570482 and claims 159408729650 success. Previous authentic evidence is not erased by today’s failure.
- Direct job logs of yesterday PG17, today's PG17 package and PG18/19 attest all agree with failing PG17 on the four full pins: extension 02aa6a94177b3236e425bbe93c53f13dca8a5221, caller a58cd085a5cce82def87c232a51aadd900b5d687, signer 01c62a8f2c4ef29354641733c11bea5a4072a805, upstream archive SHA-256 085cea5bd4f7ceee0e02270b120519edfebd6dec5211c57bcb343e1be8a47a39. The exact declared source is timescale/pg_textsearch v1.6.1 commit 857aa8e74cee744a7893a19d67281517011c64f8. Candidate #1051 (1.7.0, draft) is not that protected declaration. Semver #1040 remains BEHIND, unrelated.
- Hourly [51775221316](https://github.com/pgextwin/build/actions/runs/51775221316) succeeded but is the nonpublishing original native PR ZIP/SPDX/Grype candidate audit route, not central signer or signed claims. It does not backfill this failed job.

The schedule is `23 3 * * *` (nominal 12:23 JST), with possible GitHub queue/schedule delay. A fresh next scheduled attempt1 can naturally recover if the same pinned archive becomes reachable and rehashes exactly, all existing signer and claim checks succeed, and authorization remains valid. Do not rerun this attempt (attempt2 is intentionally forbidden). No assurance of recovery until actual next run; persistent timeout is transport HOLD. Real SHA mismatch, bad authorization or other existing denial remains HOLD. Currently this day's new central signing/claims evidence is incomplete, not suitable for admission; the route itself is nonpublishing and prior published artifacts/releases are not changed. No fresh publication decision follows from the hourly recovery.

## Minimal patch, never applied to production

Staging main has no active `central-signing-auth.py` or central signing workflow. This draft includes a **patch proposal** against the exact production auth blob 35f7791e054ea46134abf32688eb2328b3b2621f (same bytes at protected main and reusable signer pin), not an executable signer or workflow. The existing exact `upstream_source.py` blob 147c2d67534e5ec417a1d758d36648531ca713d3 stays unchanged.

The proposal changes only `upstream_digest`: one retry for typed timeout (including `URLError.reason` TimeoutError), 2s delay, same host/repository/commit/URL, 60s existing per-request socket timeout unchanged. A new full stream and full SHA is required, never reuse partial bytes. After two timeout failures return precise fail-closed `AUTH_UPSTREAM_ARCHIVE_TIMEOUT`. Other HTTP/TLS failures do not retry. Existing `verify_build_source` digest comparison is unchanged: different SHA rejects immediately, including after a retry. Correct the adjacent pre-existing undefined `AuthError` to existing `Denied(BAD_TARGET)`: typed invalid-source input still fails without fetch. No intent/actor/event/attempt, source/4SHA, OIDC, signature, claims, license, permissions, publishing, or workflow changes. The single retry is within one authenticated attempt, not a GitHub rerun. This is a bounded retry count, not a promise that an entire slow streaming response is globally ≤122s.

## Local reproduction

```sh
python3 -B test-archive-timeout.py \
 --auth <exact-original-central-signing-auth.py> \
 --upstream <exact-original-upstream_source.py> \
 --contents <exact-original-github_contents.py> \
 --package <exact-original-central-package.py> \
 --manifest <exact-pg_textsearch-extension.json> \
 --caller <exact-central-signed-main.yml> \
 --patch central-signing-auth.patch
```

All six inputs are exact frozen Git blobs, verified by the test; the patch is applied in memory. Python 3.12.16 **19/19** offline fixture cases passed. Includes original timeout misclassification, direct success, wrapped timeout then success, partial stream timeout then fresh full response, retry exhaustion HOLD, 403/404/429/503 and TLS no retry, SHA mismatch even after retry, invalid source denied, exact GitLab URL retained, attempt2/incorrect SHA/publishing/protected caller still denied. All 26 other AST function/class definitions are unchanged; the source patch changes only the named function plus imports/diagnostic code. The entire production CB70 suite and real signing workflow were not executed; no network, tokens, signatures, rerun or dispatch. Actual GitHub logs and artifact **metadata only** were read. All modified streams/intents are synthetic; no actual approval emitted.

If the proposal is adopted later, the separate authorized production change must use the verified exact source and retain exact caller→reusable fixed commit binding through the established signer rollout, and separately review the full existing boundary suite before a fresh scheduled attempt. This draft does not change either production ref. For now monitor fresh schedule without dispatch; formal0/296, diagnostic296/296 repair0 unchanged.
