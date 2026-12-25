# Standalone dependency-provider/SDK comparison: reviewed-root correction

NO-GO / offline static verification only. Exact parent #590 `f8628c8237863dceb09a3be853a0b950a2a1cda9`.
The integrated #622/#636 reviewed input loaders already pin the exact public lock;
#647 and #644 fixed other independent standalone entry points. The issue here
is limited to the standalone CLI: it accepted a caller-provided comparison
baseline as its own authority, allowing a byte comparison against the wrong
historical identity. None of these local comparator outputs alone establish
a real current final package, runtime or formal binding.

The prior code was executed using only benign in-memory fixtures and already
retained original ZIPs (verified exact outer and inner bytes). Reproduced three old false provider SAME results using unrelated, additional or absent installation members; one old false SDK archive/member match; and two false historical provider matches (outer/inner) using a different actual retained slot after changing the caller's lock.
This is a local integrity-check regression, not a real substituted artifact or
external security operation.

Minimal change: before comparing a candidate or opening an SDK/provider file,
the direct CLI reads only the exact previously reviewed `provider-sdk-lock.json`.
The independent pre-existing #622 pin is 130,166 bytes,
SHA-256 `4967273f64f43fc90bc87e3a76dfac2125b57de5ff7305318de03468d622f66b`, Git blob `554bb8a4c206d691081a7144232e9e1343536114`.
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
- Actual historical positive regression: 12/12 retained provider originals,
  24/24 outer and inner checks, old and corrected results unchanged; one
  exact reviewed graph inventory (20+8) also unchanged.
- Prior false matches 6/6 (three synthetic provider cases, one synthetic
  SDK archive/member case, two real wrong-slot outer/inner cases under a
  changed caller root).
- Corrected root denial 8/8 (all six preceding cases plus whitespace and
  duplicate-key root cases); actual distinct-slot outer/inner under correct
  root 2/2 denied; exact-root synthetic material differences 3/3 denied.
- Input absent: 12/12 retained-provider, 12/12 final-provider, 4/4 SDK
  requests remain nonzero by the existing required local-file condition
  (28/28 command cases), not actual provider/SDK acceptance.

The test uses the genuine source scripts with a memory-only filesystem for
explicit synthetic files. The historical ZIP options read only named retained
artifacts matched against expected size/SHA and verify inner SHA. No new
retrieval, extracted private package, private member content, raw bytes or
private filesystem path are included. Expected refusal due to an absent file
retains the previous nonzero validation semantics; root identity denial is
explicit HOLD exit 2.

```sh
python3 -B docs/final-dependency-bridge-check-v1/test-reviewed-root-boundary.py \
  --prior PRIOR_590_SCRIPT \
  --corrected scripts/compare-final-dependency-inputs.py \
  --root docs/final-dependency-bridge-check-v1/provider-sdk-lock.json \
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
