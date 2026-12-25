# Q3C: finish the source/compile/finalized-ZIP byte comparison; route still HOLD

Diagnostic/rehearsal only. **No dispatch, merge, publication, formal collection, signing or visibility changes.** Builds and actual Windows evidence remain unrun. Diagnosis 296/296, repair pending 0, formal 0/296.

## Evidence and exact scope

- #582 `a81b84509223457155d0a6876a13a7b033c52af2`: owner-approved GPL-compliant inclusion, bundle corresponding source directly in each binary ZIP (owner decision 2026-12-25 16:08 JST as reported by Muse). This is not an approval to distribute the actual binary.
- #600 `ac892c756b8157aa775f3ab55d88ac9d42d98e30`: private five-layout rehearsal passed. 20 SQL + 1 control + 1 DLL = 22 install entries, not 18 SQL; nested source and NOTICE are ZIP-only. Controls 5/6 in static/pure preparation, actual standard route control 0/1; final same-build source/output closure 0/5.
- #592 `89260da2c252a10462057d470e818f8e49f64816`: existing candidate private-frame, explicit source/SDK/approval/recipe and host contract. The historical Q3C owner-decision note in its slot-plan is superseded by the owner approval above, not by any supposed actual recipe/build receipt.
- #600 `inspect-final` through its CLI presently reads the generated C/H from the nested source ZIP itself and checks that a DLL entry exists. Its source-layout comparison is useful, but does **not** independently bind that DLL or the retained actual compiler inputs. An in-memory one-byte change to the historical DLL while rebuilding the ZIP CRCs still passed the v3 **pure source-only** checker. This is an expected limitation of that source-only check, not evidence of corruption of a real build.

This PR supplies a small read-only comparison to close the missing input/output **byte-join** in the intended route, after existing private preflight. It emits no package, workflow, approval, or formal binding. It reads actual generated files separately from the source pack. It compares the checkpoint with the three retained generated C/H files and all 69 upstream file bytes; confirms v3 nested/source/NOTICE/SQL/control rules; and compares the built DLL and owned installed DLL byte-for-byte with `lib/q3c.dll` inside the finalized outer ZIP. The actual trusted caller must establish compilation and runtime facts separately: comparison itself cannot prove invocation, ownership, toolchain or successful cleanup. Old DLL fixture data is never treated as a new build.

## Actual route check

Read-only actual private candidate and archived build-control inspection found:

| required standard control path | actual file present in candidate |
|---|---|
| `.github/workflows/build-extension.yml` | no |
| `.github/workflows/central-extension-attested.yml` | no |

The only actual workflow in that private tree is `fleet-rehearsal.yml`: the guard is vector-only and its five-slot matrix is not an authorized Q3C entrance. It cannot be substituted. The common runner has one exact finalization anchor and invokes the license-verifying adapter, installs the approved package-map members, runs smoke, stages and finalizes; its current `DEPENDENCY_RUNTIME_HOLD` is unrelated and must remain. The existing adapter cleans its temporary C/H immediately in finally, so supplying the source ZIP alone to the final verifier is not enough.

Do not activate or invent either missing standard workflow in public staging. The legitimate private execution entry and its exact reviewed call closure must be supplied or prepared on the authorized private host. The two standard routes are one unresolved control, not two completed controls. The final source profile must cover the actual scripts controlling compilation and installation, including this helper and whichever real route is used. Do not make dummy route files solely to satisfy a roster check. The private diagnostic workflow identifier may differ from future standard formal routes; both remain separately reviewable in the final recipe/source closure.

## Minimal private integration order (not installed)

1. Existing trusted #592 frame/approval verifies actual final candidate HEAD, effective recipe, SDK, original source/NOTICE/toolchain and host isolation. Reuse that frame's raw SHA, do not mint a second approval. Materialize the actual reviewed #600 manifest/control lock and include the new helper path and literal `-text` rule. The control lock's candidate HEAD equals the frame's selected HEAD; its raw digest must come from the same existing trusted frame. Actual reviewed route/control bytes must be individually present. Historical `metadata/q3c-rehearsal.json` is never accepted as production profile.
2. After existing license and source/checkout guards (before generator compilation), run the helper's `before-generator` with actual upstream checkout. The exact 69-file upstream map must match; scope `q3c|15` through `q3c|19`; no source fetch here. Invoke native generator using pinned original input and unchanged MSVC flags.
3. After v3's generator normalization and explicit export preparation, **before native compilation**, run `checkpoint` on actual native temp directory holding `q3c.c`, `dump.c`, `q3c-version.h`. Use an owned private output location for checkpoint (exclusive creation; never overwrite). Existing route records compiler commands, flags, SDK/compiler identity, input and exit status. Keep generated bytes in the owned per-slot private witness directory through finalization; copy the actual files before native work cleanup, not bytes extracted from source ZIP. Bound write access to the existing approved worker; independent trusted runner verifies the comparison after the worker. Keep witness files outside payload map.
4. Existing native link and COFF export checks remain unchanged (22 functions/45 required exports); source helper builds the source ZIP from the exact three compiler inputs. Existing package-map/install/smoke and finalizer steps remain. Preserve actual built DLL path and owned PG installation until post-finalize comparison. The final ZIP path, generated copies, checkpoint and build DLL/source ZIP must lie within the already-owned run workspace. Do not widen filesystem ACL, credentials or firewall; clean up afterward by the same existing runner. In production the real caller must make paths, ownership, copy timing and reparse/ACL verification explicit; a path spelling check is not an ACL proof.
5. At the existing `& (Join-Path $infraScripts "finalize-package.ps1") @finalizer -StageDir $stage -AssetName $asset -VerifiedLicenseList $licenseList` anchor, before any candidate admission, call `post-finalize` with the **independent** checkpoint/copies plus outer ZIP, original source sub-ZIP, built DLL and actual owned installed DLL. Verify source root COPYING, packaging NOTICE, all 20 SQL and one control bytes, exact nested archive, and DLL byte equality. Record only bounded metadata privately in the existing build receipt. Nonzero exit = candidate HOLD; do not promote either ZIP. Actual signing/final/registry/website work is outside this scope.
6. Re-run normal metadata/ZIP integrity and runtime checks under the existing pinned actual route; compare actual before/after control/recipe and runtime outputs; final joins 0/5 until independently verified actual Windows evidence. Do not alter feed/CLI schemas. The source pack is an existing ZIP member and not a new install target or asset. Source closure and licensing must be reviewed for the same final build before formal actions.

The helper's common CLI arguments and placement are in `route-binding.json`. No actual private host path, new repository ID, workflow ref, approved frame, control lock SHA or formal asset is supplied by this PR. A route-aware integration will use these actual values, not examples. The five positive tests use genuine retained source/DLL/layout observations with a **TEST_ONLY** memory context, never an approved frame or a successful compiler invocation; their intended scope is only byte equality. The one-byte DLL counterexample and negative tests guard against turning a source-layout pass into a same-build claim.

## Remaining HOLD

- Q3C control 2 / standard route: still 1 control missing (both actual path files absent).
- Actual final same-build Q3C source packages 0/5; no real compile, invocation, runtime, host ACL, cleanup or signed feed execution.
- Host nine shared originals, final candidate tree/route, 28 dependency edges, 45 priority action rows, roaring loaded DLL evidence 5 slots, old HTTP receipt recovery 4: unchanged. NOTICE work is outside this PR. No fresh owner decision on GPL inclusion is requested; already decided. Formal approval remains separate.

## Reproduce the read-only private fixture check

With the already-retained private fixture layout and exact #600 files, use:

```
python3 -B docs/q3c-same-build-source-byte-join-v1/test-retained-layout.py \
  --candidate-root <private-candidate-root> \
  --retained-root <private-retained-fixture-root> \
  --pr600-scripts <reviewed-pr600-checkout>/scripts \
  --pr600-lock <reviewed-pr600-checkout>/docs/q3c-source-delivery-layout-rehearsal-v1/rehearsal-lock.json \
  --pr600-notice <reviewed-pr600-checkout>/docs/q3c-source-delivery-layout-rehearsal-v1/NOTICE.proposed.txt \
  --join-helper scripts/q3c-source-byte-join.py
```

The verification body was exercised twice in memory using the same exact #600 helper, retained original locks and five old artifacts, with identical 5/5 layout comparisons, 11/11 expected rejections and one reproduced source-only-check limitation. The published CLI argument wrapper and both Python files passed AST parsing (2/2). No actual production control lock or Windows compiler was used.
