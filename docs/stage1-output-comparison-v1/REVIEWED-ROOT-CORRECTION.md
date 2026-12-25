# Standalone generation/install comparison: reviewed-root correction

NO-GO / offline static verification only. Exact parent #586 `7d9a818f2bfaf4a9be47b66656069d2820dede88`.
The integrated #622/#636 reviewed input loaders already pin the exact public lock;
#647 and #644 fixed other independent standalone entry points. The issue here
is limited to the standalone CLI: it accepted a caller-provided comparison
baseline as its own authority, allowing a byte comparison against the wrong
historical identity. None of these local comparator outputs alone establish
a real current final package, runtime or formal binding.

The prior code was executed using only benign in-memory fixtures and already
retained original ZIPs (verified exact outer and inner bytes). Reproduced three old false SAME results using unrelated, additional or absent installation members and one real separate historical slot whose bytes were compared against an altered target map.
This is a local integrity-check regression, not a real substituted artifact or
external security operation.

Minimal change: before comparing a candidate or opening an SDK/provider file,
the direct CLI reads only the exact previously reviewed `retained-install-lock.json`.
The independent pre-existing #622 pin is 162,098 bytes,
SHA-256 `a5ef5122bc7d4f71a1b2894a0b7ebb17c198b80f8a501821dc1229f893a846ab`, Git blob `3d3fbd527fae6b44f0fc2dfac21379ef918795a0`.
A missing/altered/other/re-serialized root returns exit 2,
HOLD_NOT_RUN / EXACT_REVIEWED_ROOT_REQUIRED. The existing comparison functions,
member layout, exact retained IDs, old pin/recipe content, actual review
boundary and non-network handling remain unchanged. The integrated consumers
may continue importing their existing reviewed helper byte copies: this change
targets only the direct standalone CLI, and does not rebind or replace
the integrated validator. A deliberately revised root needs the existing
independent review and pin revision, not caller-selected baseline expectations.

## Executed local regression

**72/72 assertions**. 
- Actual historical positive regression: 29/29 retained inner outputs, each
  exact retained outer byte identity and independently extracted/hashed inner
  identity, same old and new comparator result.
- Prior false same results 4/4 (three synthetic, one different real retained
  slot under a changed target map).
- Corrected root denial 6/6 (all four preceding cases plus whitespace and
  duplicate-key root cases). Real other-slot under the correct root 1/1
  denied; exact-root synthetic material differences 3/3 denied.
- The 29/29 candidate-file absent cases remain nonzero by the existing missing
  file requirement, i.e. no candidate comparison/readback or admission.

The test uses the genuine source scripts with a memory-only filesystem for
explicit synthetic files. The historical ZIP options read only named retained
artifacts matched against expected size/SHA and verify inner SHA. No new
retrieval, extracted private package, private member content, raw bytes or
private filesystem path are included. Expected refusal due to an absent file
retains the previous nonzero validation semantics; root identity denial is
explicit HOLD exit 2.

```sh
python3 -B docs/stage1-output-comparison-v1/test-reviewed-root-boundary.py \
  --prior PRIOR_586_SCRIPT \
  --corrected scripts/compare-final-install-roster.py \
  --root docs/stage1-output-comparison-v1/retained-install-lock.json \
  --retained-dir REVIEWED_LOCAL_RETAINED_DIRECTORY
```

Historical options are optional and may be repeated using `--retained-dir`
or `--retained-file` for already retained ZIPs with a different local transport
basename; no actual originals are fabricated or retrieved. This command
writes nothing and performs no external operations.

Standalone use is conditionally reviewable for the **local static comparator**
with the exact pinned root and actual local file: it does not certify private
host/ACL, actual final recipe, ABI/SDK use, dependency runtime, actual loaded
module, NOTICE, or formal binding. Actual final output comparison 0/29,
actual final dependency edges 0/28, actual SDK originals here 0/4, host 0/9,
formal 0/296. Diagnostics 296/296 and repair pending 0 unchanged.
No actual build, dispatch, merge, signing, formal collection or publication.
