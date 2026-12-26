# NOTICE remaining 68 native-standard PACKAGE-INFO builds, one slot at a time

Diagnostic preparation only. Exact #840 input cohort (68 missing / 15 already ready;
83 private diagnostic member pairs, actual sidecar/final/formal closure separate).
**NO DISPATCH / DO NOT MERGE / NO FORMAL / NO PUBLISH / NO SIGN.**

The real #829 producer-wired candidate already emitted all fifteen native standard
PACKAGE-INFO pairs on the post-#827/#829 wave. Do **not** reapply #828's old complete
driver file over that working producer; #829 is already materially adopted. The
remaining 68 are earlier immutable pairs lacking standard `package`/`upstream`.
No sidecar generation against those old bytes can fix the missing embedded object.
Do not rewrite them. Use the existing reviewed private single-slot producer to
create a **new** genuine unsigned pair and only then create sidecars on those
unchanged bytes. No source, SDK, license, build, or acceptance rule is modified
by this local helper.

This tool is run **outside** the private candidate checkout (e.g. from this
staging source bundle) with `--candidate /private/current-candidate`. It uses
the candidate's already-adopted exact `prepare-seq1-dispatch.py` and its real
route/recipe/preflight/approval checker. It adds no workflow or candidate file,
so no need to change an active runtime batch HEAD or recompute merely for this
local helper. Use actual current unchanged HEAD only when the chosen slot has
a fresh live preflight with no active/queued Run. All previous genuine tickets
are historical; every BUILD_COMPARE requires a fresh separate true ticket for
the actual scope and repeated exact GETs, no widened acquisition.

## Exact 68-slot direct supply

`inventory` reads the exact #840 missing-input JSON by its existing immutable
bytes, returning one row per missing slot: old Run/artifact/HEAD/hash, unchanged
new route/source/SDK pins and literal receipt filenames. It leaves new Run and
new target SHA null. It does not count the other 15 slots again.

| Scope | Slots | Additional actual local input beyond SDK + PGPORT + fresh true ticket |
|---|---:|---|
| `pg_tle` PG15–19 | 5 | Existing actual retained-source-reference.json, WinFlex host receipt |
| `pg_hint_plan` PG17–19 | 3 | WinFlex host receipt; existing current selected source descriptor generated locally |
| `http` PG15–19 | 5 | curl host receipt; current fixed selected source descriptor generated locally (build only, no HTTP external runtime) |
| `roaringbitmap` PG15–19, `pg_cron` PG15–18 | 9 | Current reviewed fixed Git source descriptor generated locally |
| `pg_cron` PG19 and `pgmq`, `hypopg`, `odbc_fdw`, `pg_show_plans`, `pg_squeeze`, `pgq`, `pldebugger`, `set_user`, `pglogical` all PG15–19 | 46 | Current #817 clean route source descriptor generated locally; no H3/Meson/Ninja external originals |
| **Total** | **68** | No extra provider/artifact acquisition in these BUILD_COMPARE slots |

Existing host static originals: SDK15–19 / WinFlex / curl receipts, Run
51808551945 artifact 17857825772. PGPORT actual prior isolation readback:
Run 51810712634 artifact 17858506165. Each frame needs Muse's fresh
`live-preflight.json`; new genuine owner ticket is issued only after the
actual frame SHA exists. The first low-cost canary is `pgmq|15` (prior clean
SQL-only, not runtime). The prior actual source/SDK acquisition scope is
unchanged; the worksheet never grants it or reuses an old approval.

## Prepare and pack one actual build

```sh
P=/staging-inputs/scripts/notice-sidecar/prepare-notice68-single-slot.py
C=/private/current-candidate
I=/staging-inputs/docs/notice-83-sidecar-direct-inputs-15-ready-v1/notice-83-sidecar-direct-inputs.json
python "$P" inventory --candidate "$C" --index "$I"
python "$P" prepare --candidate "$C" --index "$I" --slot 'pgmq|15' \
  --expected-commit "$ACTUAL_PRIVATE_HEAD" --sdk-receipt /private/sdk-15.json \
  --isolation-receipt /private/pgport-readback.json --live-preflight /private/fresh-live.json \
  --out /private/notice-pgmq15-prepared
# Use optional retained-source-reference / winflex-receipt / curl-receipt only
# for the inventory's exact corresponding slot. No fabricated reference.
# Muse separately issues actual approved=true + recorded_epoch on frame SHA.
python "$P" pack --candidate "$C" --index "$I" --slot 'pgmq|15' \
  --expected-commit "$ACTUAL_PRIVATE_HEAD" --prepared /private/notice-pgmq15-prepared \
  --approval /private/new-genuine-approval.json --output /private/dispatch-pgmq15.json
# Muse only, after previous Run completes; never executed by this draft:
gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < /private/dispatch-pgmq15.json
```

The wrapper delegates to the existing frame/pack commands; approval-request.json
is not a genuine approval (no approved/recorded_epoch). These are fresh attempt 1
Runs, never reruns of a historical attempt. Neither this staging HEAD nor old
private producer HEAD is the new expected_commit.

## New actual pair → ready proof → optional sidecar generation and validation

Muse obtains the new, original unchanged artifact outer ZIP and records its actual
locator: `repository`, `ref`, `slot`, `head`, `run`, `artifactId`, `attempt`,
`status`, `conclusion`, `outerBytes`, `outerSha256`, `readbackSha256`.
The immutable old #840 producer pair is not a replacement. Outer must contain
actual `readback.json` + `unsigned-inner.zip`; readback identifies the actual
new producer success, package SHA/bytes, cleanup, formal0. Use the copied exact
#829 sidecar tool and input manifest from HEAD
`f103556e856044868f860c309b90e5a1e474b8e0`.

```sh
python "$P" sidecars --candidate "$C" --index "$I" --slot 'pgmq|15' \
  --expected-commit "$ACTUAL_PRODUCER_HEAD" --outer /private/new-outer.zip \
  --locator /private/new-locator.json --out /private/notice-pgmq15-sidecars \
  --sidecar-tool /reviewed-829/scripts/notice-sidecar/notice_sidecar.py \
  --sidecar-manifest /reviewed-829/scripts/notice-sidecar/notice-83-standard-package-info-inputs.json \
  --syft /trusted/pinned/syft-1.54.1 --verifier /reviewed-664/verify-notice-final-closure.py
```

When actual Syft is absent, omit `--syft` to produce only the actual ready
receipt and the unchanged native inner ZIP/readback. Do not label that as
sidecar generation. With the supplied pinned local executable, the wrapper calls
#829's existing `generate_one_sidecar` and unchanged `validate_slots` for one
slot, using actual selected candidate manifest bytes and unchanged
`validate-sbom.py` and #664. No repack/simulate-producer, no fabricated SPDX.
Output is an exclusive private directory; original raw outer and inner bytes
remain unchanged. Standard native PACKAGE-INFO success can increment ready count
by one; both existing sidecar validators must pass to increment sidecar linkage.
No full final NOTICE/unchanged-byte/formal closure is inferred from sidecars.

**Independent producer boundaries:** current runtime14 and bridge28 evidence
remains tied to the actual older locked producer artifact IDs. A new sidecar
build does not rewrite or repin those producer descriptors, nor turn historical
same-package runtime or bridge evidence into proof of a new package. Any
new-final package/DLL/provenance join is separate and must be evidence-bound.

## Existing same-HEAD single-slot history guard and runtime14 order

The existing preflight counts prior Runs of the same HEAD/workflow/slot, not
separate BUILD versus runtime modes. This rebuild cohort and runtime14 intersect
in exactly nine slots: roaringbitmap PG15–19 and http PG15/17/18/19. Leave the
current runtime14 candidate batch and its actual guard unchanged. Do not
prepare another Run for an already-executed same-HEAD slot. The other 59 missing
NOTICE rows do not intersect runtime14. If all runtime14 are completed first on
that HEAD, the nine overlapping rebuilds require a subsequent legitimate,
reviewed candidate HEAD with the existing 296 effective recipe recomputation
and true fresh per-slot preflight. Do not create a no-op commit or weaken the
prior-run check. HTTP16 BUILD_COMPARE is separate (not in runtime14).
