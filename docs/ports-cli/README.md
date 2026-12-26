# PGPORT and CLI 1.0 review

Muse checked 33/33 inputs. Production remains 5/296. This draft changes no runtime code. After publication, complete the six SEO channels, resolve PGPORT, then review the 79 upstream entries.

## Where ports come from

Count one shared build path per snapshot, two independent exceptions (canary and q3c record), 18 Catalog test scripts, one frozen diagnostic chain and one CLI port scan. These 26 reviews include the following nested checks. Rows, hooks and individual commands within a script do not add to that denominator.

| Build snapshot | Safe major defaults | Installers rejecting the range | Smoke hooks with their own check |
|---|---:|---:|---:|
| build main | 0/6 | 0/2 | 3/53 remap |
| build staging main | 0/6 | 0/2 | 3/53 remap |
| private-prep frozen build | 5/6 | 2/2 | 3/63 reject |
| clean build | 5/5 | 1/1 | 3/63 reject |

Trace metadata/postgresql.json testPort through the workflow matrix or fleet row to scripts/install-postgresql.ps1, GITHUB_ENV PGPORT and the smoke hook's PgPort. Count component-only separately where present. See scripts/invoke-central-build.ps1 and extensions/*/tests/smoke-test.ps1. Legacy PG14–19 use 55432. Frozen PG14 retains it and fails the installer check. Frozen and clean PG15–19 use 15432. Only pg_variables, pg_store_plans and pg_qualstats handle the range locally. Legacy versions substitute 15432. A hook without its own check can still inherit installer protection.

Build's EDB canary hardcodes 55432 for start and query. Frozen q3c-rehearsal metadata retains 55432 in 5/5 rows, a historical input with unknown execution status. Catalog scripts/issue112*.ps1 contain 19 fixed selections in 18 scripts, including two pglogical nodes. Only pg-show-plans uses a safe value (15449). No local exclusion checks found there. No PostgreSQL port selector found in the three CLI source trees below.

Frozen scripts/final-private-prep/{wave-build.py,single-slot-final.py} require one declared integer in 1024–49151. build/scripts/invoke-final-private-diagnostic.ps1 checks the major binding again. pgport-live-observe.ps1 also checks Windows dynamic and excluded ranges and loopback bind. pgport-worker.py enforces the static range. See #689 and docs/final-296-v1-private-delivery/PGPORT-WORKER-SECOND-RUN-CORRECTION.md for run 51808556068. Bind at 15432 succeeded, worker receipt and cleanup remained on hold in that record. Later live status unknown.

For integration, reject invalid declarations before export and startup. Replace hardcoded server, client and DSN values together. Require distinct declared ports for simultaneous nodes. Check host exclusions, exclusive bind, owned listener, stop and cleanup before claiming runtime coverage. The prototype only validates a declaration.

## CLI inputs

Seven checks cover discovery, four verbs, parity and clean adoption. Compare catalog main, pgextwin-catalog-staging main and frozen catalog (also the #1186 seed CLI source). Paths below start at dotnet/src.

PgExtWin.Releases/SignedPublicCatalogFeed.cs on catalog main resolves catalog-latest.json via releases/latest/download and pins the signature bundle to the resolved tag. CLI 1.0 must keep CLI binary release discovery independent of signed feed lookup. Both v1 sources specify https://pgextwin.github.io/catalog/feed/v1/current.json in PgExtWin.Cli/V1Feed.cs. Preserve the fixed endpoint, disabled redirects and identity verification. Fail closed without pins or trust roots. Never fall back to latest. Clean catalog is empty per #1186. Final deployed URLs and live behavior remain unknown.

| PgExtWin.Cli/Program.cs | Catalog main | Staging v1 and seed |
|---|---|---|
| list | Signed v4 by default, local directory option | Fixed v1 |
| download | Signed v4 | Fixed v1 |
| verify | report or external | Offline saved directory |
| install | absent | Absent on staging main. Seed InstallCommand.cs plans only with EnablePgExtWinInstallPlan=true, default false. Fixed v1 online or verified bundle/cache offline |

Default verbs present 3/4 in each snapshot. Verify semantics differ. Require offline verification without replacement downloads and separate evidence for actual installation. No --parity parser found in these three trees. #678 reports a separate C/N/D/R/P implementation and tests. Reconcile its filters and reject invalid values before adoption. No candidate integration assumed.

Run `python3 docs/ports-cli/test_offline.py` from the repository root. It checks the recorded snapshot and static policy only. No endpoint requests, CLI execution or Windows testing.
