# Same-Run fixed source supply for the clean producer (transfer candidate only)

This is the missing caller connection between the reviewed exact same-Run host downloader and the existing local intake producer. It is not a new admission gate, formal selection, dispatch workflow, or reimplementation of the existing downloader. Base: #594 `a530099fd144d133b09f3eb1837563aea13867c6`; the single #675 WinFlex verifier is transferred byte-for-byte (blob `10163f31ae01608e0dda782af88ecea81f7937c0`). The existing #587/#594 local runner/adapter wiring is unchanged. Reuse the reviewed #920 checkout `6c6c3ea94235a44782d85455a388f695ff9ce494` for `scripts/final-private-prep/host-intake-9.py`, whose `contract()`, `download()` and reviewed composer are unchanged. The actual original host receipt source is Run 51808551945 / artifact 17857825772 (#821). Its historical raw originals were deleted.

## Exact scope
- pg_tle PG15–19 and pg_hint_plan PG17–19: WinFlexBison 2.5.24 ZIP.
- pg_hint_plan PG15.20 and PG16.16: the matching PostgreSQL core source archive.
- http PG15–19: curl 8.24.0 tar.gz.

All fixed versions, origins, whole byte lengths, hashes, member and license checks come from the existing host-original lock. Per-slot true approval flags/URL/SHA (and PG core length), original host receipt, actual candidate HEAD, actual Run/attempt and existing source/SDK/isolation checks remain the enclosing caller's real admission. This function does not produce or attest a genuine ticket.

## Direct producer wiring

The clean production runner at `aadcc6230ae7fe091911a60e540c5bc1b0620034` is not accessible in this staging lane. Muse measured its actual blob `e5cb0e415f3b705e3c99c65c094273fcadbefbd8` (13,691B); it is **different** from the public original runner `01ddc14d89b9f075e4a063b18c46998d6cf6bab9`. Do not overwrite the clean runner or the #1289 hunk. First locally inspect and apply only the semantic #587/#594 local-supply hunks, and preserve existing #675 source path checking. For pg_tle the selected #585 exact adapter route must already be used; do not transplant unrelated version/packaging/adapter changes. Compare actual manifest, source version, local-source mode and the exact relevant runner/adapter anchors. If already present, leave them unchanged.

In the existing **same approved Run**, after the existing original-ticket verification and immediately around the actual one-slot central producer call, import the new module and the reviewed host module from the pinned read-only review checkout. Adapt the existing synchronous producer invocation as follows (variables are actual private objects already verified by the caller, not constructed tickets; `central_args` is the unchanged actual normal producer argv):

```python
from importlib.util import spec_from_file_location, module_from_spec
import subprocess

def load(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

supply = load("clean_supply", reviewed_supply_module_path)
host = load("host_intake", reviewed_host_intake_module_path)
result, receipt = supply.invoke_with_supply(
    slot=actual_slot, approval=original_verified_approval,
    prior_host_receipt=original_verified_host_receipt,
    host=host, owned_run_root=actual_owned_run_root,
    invoke=lambda name, path: subprocess.run(
        ["pwsh", "-NoProfile", "-File", str(actual_clean_central_runner),
         *central_args, name, path], check=True).returncode,
)
```

The function performs only the selected fixed-origin download using the existing reviewed function, checks the original against the prior actual static receipt using the existing composer, passes exactly the selected local argument, and rehashes before deleting its owned source. It returns the bounded observation only after successful cleanup. Other unapproved gets, ambient tool PATH/Chocolatey fallbacks, arbitrary URLs and external HTTP/TLS runtime are not introduced. Normal producer logs/receipt handling remain with the actual caller. Do not place the original, private ticket, raw local path or private originals in public staging or published artifacts. No new workflow is built or dispatched here.

The isolated synthetic offline caller test exercises all 15 existing routes and rejects out-of-scope slots, three incompatible original grants and missing prior receipt before download. It verifies normal call order, bounded output and cleanup on producer failure; compile and virtual fixture passed locally (no actual network, Windows or original archives). Actual clean preimage application and actual same-Run receipt are unobserved. No completed Wave1–3 supply/production count is claimed until Muse's actual applicable checks. Existing 2/6 remains as confirmed.
