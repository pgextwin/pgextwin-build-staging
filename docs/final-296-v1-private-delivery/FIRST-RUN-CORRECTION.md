# First actual private Run corrective overlay

Stacked on #680 `3662a4af803b123688d6f912ff0ecb05a8547584`. Apply **only these changed public-safe files** to the already materialized private candidate HEAD
`0d7c00e30ea775ff4748f370f00f06661a2479e4`. Do not dispatch this public staging branch, reconstruct the private tree from it, or use its HEAD as the private expected_commit.

## Actual failed Runs and bounded correction

- Run 51805497444 (host-intake-9): real `HOLD_NOT_RUN: HOST_PRECONTEXT`; no nine-original GET or artifact. The exact #680 six raw pinned inputs pass the existing verifier as LF. Changing any one to CRLF reproduces the same old precontext failure boundary (6/6). The exact owner-delivered private source archive (620 files; known SHA f10e78d6587855741e6e6eec3240c614200d052bf6162bceabe334014a0a5477) lacks a root .gitattributes. A local synthetic Git checkout with `core.autocrlf=true` changes both representative LF Python/JSON files; the exact-path `-text` rules preserve both (2/2). This is a concrete setup defect and plausible root cause; actual Windows checkout eol and first internal error code were not returned, so do not claim the actual root cause is independently confirmed. Do not alter a single raw SHA, helper pin or original.
- Run 51805514720 (PGPORT): Muse subsequently supplied actual retained artifact
  17855049736 (525 bytes; sole readback.json 903 bytes). Context and preserve step
  succeeded. Readback HOLD_NOT_RUN, netshObserved=true, actualBindObserved=true, cleanupSafe=true,
  actualPgStarted=false, actualPgStopped=false, ownedLoopbackObserved=false.
  Actual metadata port 15432 was outside 49152--65535 and reported excluded
  ranges. Two of the three observations exist; no successful owned pg_ctl
  start/stop is established. The failure is after bind and before a proven
  SDK/PG worker result. The supplied 903-byte observation shape is consistent
  with absence of SDK stage success fields (exact raw field roster still needs
  owner confirmation); it is not proof of a particular internal failure.
  The #680 same-run SDK stage independently reuses the very same reviewed raw
  host inputs and collapsed any exception into a single HOLD status.
  The direct corrective overlay preserves all guard/probe/cleanup logic, and
  captures the failing invocation/phase/type/line, now also the existing
  SDK stage's bounded subphase and rejection code. No raw error text,
  local path, token, command argument or response body; no widened GET.
  The same six synthetic CRLF conversions reproduce the old opaque SDK stage
  HOLD 6/6; the revised stage preserves the refusal and returns the actual
  bounded EXACT_HOST_CONTRACT reason and zero GET in every case. This is
  directly scoped to the observed early PGPORT failure; no new validator.
- The two workflow steps map the explicitly approved boolean input to the literal `true` or `false` before passing it to their unchanged exact-input authorization guard. No default true, no broadened GET permission. Only a successful, owned diagnostic retains its prior PASS contract; the failure path remains nonzero.

## Executed local regression

- Git CRLF checkout 2/2 reproduction and 2/2 literal restoration; real immutable-input lock contract exact LF 9 keys verified. All six individually converted inputs were refused, as required.
- `scripts/final-private-prep/test-first-run-correction.py` : 16/16 memory-only tests. Old six silent precontext outcomes reproduced; all six revised outcomes emit a bounded HOLD receipt with zero downloads/admissions; unchanged exact-pin inventory, explicit false refusal, private-context rejection without writes, and pre-existing receipt-directory refusal.
- Same-run PGPORT SDK subphase regression: 7/7 (six old opaque root-pin HOLD and six matching bounded reasons, plus explicit false no-GET); combined with host regression 23/23.
- Python/YAML parse/compile 5/5. No PowerShell runtime exists in the Linux test environment; Windows PowerShell syntax/runtime remains unobserved and is **not** claimed as passing. The next actual PGPORT dispatch must return a bounded step/readback or invocation-phase ErrorRecord; failure remains HOLD.

```sh
python3 -B scripts/final-private-prep/test-first-run-correction.py --prior-host EXACT_PRIOR_680_HOST_SCRIPT --prior-sdk-stage EXACT_PRIOR_680_SDK_STAGE_SCRIPT --source-root .
```

Neither test performs any GET, CI, Windows bind or server launch. Actual host intake 0/9, PGPORT observations 2/3, diagnostic296/296 repair0 formal0/296 unchanged.

## Muse-only handoff

Add the root .gitattributes overlay to the complete private candidate; preserve existing file content and exact raw bytes rather than changing approved digest values. Apply the two workflow and three support-script changes. The test and this note are public-safe source only; may accompany the private overlay. Independently read back the private HEAD, actual pinned helpers/locks and exact candidate source/recipe table; recalculate affected static recipe identities before preparing a new genuine frame, because the shared candidate files changed. The old private HEAD and prior failed Runs are not re-used.

Dispatch each workflow once at the **new actual private HEAD**, `allow_pinned_get=true`, under the original private repo/ref/attempt guards. Confirm that root attributes are present at the actual private branch; exact helper/root hashes remain the #680 pins. Report actual nine bounded receipts (or one precontext HOLD receipt when the setup itself fails), and PGPORT actual readback/phase/error identifier. No formal collection, publication, signing, merge, repository operation or dispatch is performed by this patch.
