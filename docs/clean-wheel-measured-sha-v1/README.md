# Measured Meson/Ninja wheel receipt projection — clean-candidate transfer only

**DRAFT ONLY · NO MERGE · NO DISPATCH · NO FORMAL INCLUSION · NO SIGNING · NO PUBLICATION.**

## Observed gap and exact scope

- #878 documents actual legacy orafce/pg_stat_monitor successful readbacks with expected wheel pins and installed-version checks but no fetched-wheel SHA-256 observations. Its authorization timing correction is retained; old evidence is not backfilled. #1064/#1068 and the frozen NOTICE input work are not reopened.
- Public staging main `33e169ccceb5b2b73b289deba6874a5f6eaa44ab` and public old build `854efcd52d2b10c0478fd1290a7a6b87874f744a` have identical two adapter blobs below. Each executes version-only `pip install ... meson==1.8.3 ninja==1.11.1.4` followed by installed-version checks. No original wheel-file hash is recorded by that path. In contrast #827's private diagnostic path has exactly the fixed wheel original pins and local/no-index installation and cleanup; #1033 already carries the corresponding private diagnostic observation. Do not overwrite it.
- The actual clean candidate `pgextwin/build-clean-candidate@aadcc6230ae7fe091911a60e540c5bc1b0620034` was not accessible to dot; the two actual clean preimages must be read locally by Muse. This patch is made against the public originals, not guessed private bytes. It is a candidate-transfer input only. No actual wheel acquisition, Windows build or candidate modification has taken place.

## Transfer

`candidate.patch` SHA-256: `e1b6b1e9b20721a3bf81d66488efc3b8721b7678ddade69773eb2f4696efa3aa`.

| Public reference file | Before Git blob | After Git blob on exact public preimage |
|---|---|---|
| extensions/orafce/adapter.ps1 | 4014e1514c657e43eadd54ccf5a9b5e55e1e5b01 | 671a1e27e3098e319c2e627a9f01ca6f2fd05c0b |
| extensions/pg_stat_monitor/adapter.ps1 | 59e5e6cc8b7fb9337cdff684c444630281525764 | c176b915d7541a9ba2725731ab308972bcd0c1c6 |
| scripts/pinned-meson-ninja-wheels.py | absent | 244a027c4d2c17f34f040b763bb25f22070e87d0 |

Muse in the clean-candidate checkout: check actual HEAD, working tree, both adapter blobs and helper absence; if exact, compare the patch digest and run `git apply --check /path/to/candidate.patch` before applying only to the separately authorized derived candidate branch. If the actual adapter has newer source-specific content but the exact old pip hunk is present, preserve all source-specific code and only apply this narrow hunk after checking the actual diff. If the hunk/route differs or an already equivalent measured path is present, stop rather than replace the adapter wholesale or duplicate it. Record the actual resulting three blob hashes after application. Never modify frozen `095ebfc6` directly. No changes to plpgsql_check adapters, packageInfo/NOTICE component conditions, central-package, invoke-central-build, workflows, bridge, q3c, winflex, pg-core, curl, or other lanes. If an independently prepared change modifies either of these two adapter install blocks, reconcile locally with Muse before application.

The patch replaces the previous floating-by-version pip acquisition with the two previously authorized fixed #827 wheel URLs, exact bytes and SHA-256. It measures actual downloaded bytes while writing a new temporary file, re-reads those bytes, installs exactly those two files with the existing local no-index/no-deps/no-cache conditions, re-reads their bytes after installation and removes the owned temporary directory. The installed module-version checks remain unchanged. There is no new formal gate or denominator. The helper's default command uses only those two existing fixed URLs without redirect/index/fallback or extra dependencies; do not execute it unless the individual's run authorization explicitly covers both exact wheel originals. It does not grant authorization or start a Run.

## Evidence readback (future existing authorized single slot, Muse only)

The existing public production `scripts/invoke-central-build.ps1` (blob `01ddc14d89b9f075e4a063b18c46998d6cf6bab9`) invokes the isolated adapter and forwards its stdout; `scripts/central-package.py` (blob `6c85c00d5ae879c0b7b33841d3126a5dd0839c31`) retains the existing environment boundary. Read back those same applicable behaviors on the actual candidate. The helper emits exactly one `PGEXTWIN_MESON_NINJA_WHEEL_RECEIPT ` JSON line **after** actual successful local installation and deletion. It contains the actual `extension`, `pgMajor`, `downloads[].filename`, `downloads[].download.origin/bytes/sha256/redirectCount`, `originalsDeleted`, and `rawOriginalsUploaded`, not the wheel originals/private paths. Do not count the expected pin, the installed-version line, a failed install, or a prior log as a new wheel observation. Muse retains the existing genuine same-Run log/receipt with the actual Run/attempt/head and scope. A future run's measured value does not repair an old missing observation retroactively. The output is evidence only, not a new formal acceptance condition or package member.

Previously reviewed pins:

- meson-1.8.3-py3-none-any.whl: 1014616 bytes, SHA-256 `ef02b806ce0c5b6becd5bb5dc9fa67662320b29b337e7ace73e4354500590233`, https://files.pythonhosted.org/packages/4b/bf/1a2f345a6e8908cd0b17c2f0a3c4f41667f724def84276ff1ce87d003594/meson-1.8.3-py3-none-any.whl
- ninja-1.11.1.4-py3-none-win_amd64.whl: 296461 bytes, SHA-256 `4617b3c12ff64b611a7d93fd9e378275512bb36eff8babff7c83f5116b4f8d66`, https://files.pythonhosted.org/packages/5b/10/9b8fe9ac004847490cc7b54896124c01ce2d87d95dc60aabd0b8591addff/ninja-1.11.1.4-py3-none-win_amd64.whl

## Offline reproduction

In a disposable checkout of the two exact public preimages with this patch applied:
```
python3 -B test-wheel-receipt.py /path/to/disposable/candidate
```
Actual local offline results: fixture checks **14/14 PASS**; two public original blobs/hash-object identities matched; git diff --check and apply/reverse/reapply byte identities passed. Test uses in-memory fixture bytes and mock offline installer/transport only. Real fetched wheel measurements remain unperformed here, and actual Windows/CI output remains unobserved. No extra Run requested. Wave 1–3 remains the existing **1/6** accepted accounting; wheel logging is the requested preparation on the established route, **not a seventh item or a closure claim**. Other simultaneous Wave 1–3 lanes are outside this patch.
