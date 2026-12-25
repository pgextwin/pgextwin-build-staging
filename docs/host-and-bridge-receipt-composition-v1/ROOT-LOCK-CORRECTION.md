# Standalone host9 original intake — reviewed root-lock trust correction

NO-GO / offline correction only. Stacked on #598
`a3faaea15c1f3f23712eda054bef3a9a62c7d0c6`. Existing diagnostic 296/296,
repair pending 0, formal 0/296; actual trusted-Windows-host admission 0/9,
actual final bridge binding 0/28. No workflow, network, new original acquisition,
dispatch, build, install, publication, signing, merge or repository operation.

## Selection and actual defect

The separate #598 CLI used the caller's root lock as the source of its own
subordinate pins, before verifying any independently reviewed root identity.
The root lock is the immutable inventory of the nine shared originals, not an
approval or an input supplied by an arbitrary archive. In particular, the
standalone PG19 SDK branch (ordinary SDK, no pgfr selected members) takes its
archive size/digest, entry count and both core-member facts from that lock. The
existing #590 archive comparator correctly compares to the supplied facts;
the problem is that those facts could be substituted at this CLI boundary.

The exact old #598 script and #590 verifier admitted four **synthetic** altered
root/SDK fixture cases as `EXACT_STATIC_LOCAL_BYTES_ONLY` (alternate archive,
extra member, missing reviewed core member with a substituted path, and
interchanged core member bytes). A separate harmless test-only subordinate module
was loaded when the same altered root supplied its new digest; this proves the
missing trust anchor without executing an external sender's code or an SDK.
These observations do not imply a real archive was substituted on the host.
The independent reviewed-input loader in #618/#622 already pins this public
root; later #629/#632/#636 actual bridge reviewers reuse that corrected path.
#634/#635 and #637/#639 are separate final-closure/supplementability validators;
they are not modified. NOTICE and Q3C validators are not modified.

## Minimal correction and existing boundary

The standalone CLI now checks the exact previously reviewed #598
`receipt-composition-lock.json` before interpreting any supplied fields, reading
the subordinate lock, or loading helper modules. Its three identities are:
14,122 bytes; SHA-256
`3257a3b3f8586535d71cb54878deba525f55d346427d0cc1f172f855e3b13bff`;
Git blob `780f28400f4ae306792a58fb8d53039edc85aeb8`. This is the same lock
already consumed by #618/#622, not a new admission item. Each known subordinate
helper/lock still undergoes its existing exact-input check. Original bytes,
version/SDK/source pins, archive/member checks, runtime and formal scope,
approved routes, cleanup and host admission conditions are unchanged.

A different root (including an otherwise equivalent JSON reserialization)
returns exit 2, `HOLD_NOT_RUN: EXACT_REVIEWED_ROOT_LOCK`; the current checked
root and matching original sources are required. A future deliberate root
revision is a reviewed code+pin revision, not an ad hoc input override. This
correction does not make a static receipt a genuine Windows execution or
authorization. Existing independent trusted-host transport, ACL, owned-copy
rehash, reviewed workflow, original genuine approval, actual Run/slot, supplier
identity and final package/runtime evidence remain required per the existing
route. #632/#636 remain the actual bridge post-build review path; the
standalone legacy comparison does not replace them.

## Executed offline regressions

`test-root-lock-boundary.py` runs the actual prior and corrected CLI using a
bounded in-memory filesystem for the synthetic lock/SDK cases, the exact
public helpers and graph, and optional retained historical readback ZIPs.
Observed 60/60 assertions:

- Exact reviewed root and inventory positive 2/2; actual helper pin/bridge pin
  negatives 2/2. No nine-original count change.
- Actual old false static acceptances 4/4 and one old unreviewed benign module
  load 1/1 reproduced. All five are refused before helper loading/host archive
  access by the corrected CLI. Four further malformed/changed root cases are
  refused: corrected root negative 9/9.
- Missing actual host originals 9/9 HOLD, wrong raw bytes at same basename
  9/9 HOLD. No real SDK/source/WinFlex positive is fabricated.
- Twelve existing actual retained historical successful readback ZIPs were
  independently hashed against the fixed prior lock, checked in both CLI
  versions (12/12 historical outcomes unchanged) and exercised as the wrong
  slot inputs (12/12 refused). These are prior historical bytes, not new
  final packages, not new accepted counts. For the four ordinary timeseries
  records where the prior lock has no separately pinned inner readback SHA,
  the exact outer ZIP identity and direct inner hash are used, as before.
  No raw receipt, archive bytes or private path is exposed.

To repeat, supply the exact public prior #598 script as PRIOR, and the reviewed
`receipt-composition-lock.json` (#598), `provider-sdk-lock.json` and
`compare-final-dependency-inputs.py` (#590), `verify-winflex-local-original.py`
(#587), `verify-final-local-tar-original.py` (#594) as named files in PUBLIC_INPUTS.

```sh
python3 -B docs/host-and-bridge-receipt-composition-v1/test-root-lock-boundary.py \
  --prior-composer PRIOR \
  --corrected-composer scripts/compose-host-and-bridge-receipts.py \
  --reviewed-inputs PUBLIC_INPUTS \
  --retained-historical-dir REVIEWED_RETAINED_ZIP_DIRECTORY
```

The historical directory option is optional and may result in fewer actual
historical checks if the original ZIPs are unavailable. This command does not
download anything and does not write any file. The checked-in result records
the observed counts only. No real host supply was present/onboarded in this
test. Windows host original intake remains 0/9, final edge binding 0/28, and
formal 0/296. Muse alone dispatches any eventual approved single-slot run.
