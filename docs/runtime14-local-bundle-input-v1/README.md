# Fourteen exact same-package witnesses: private local bundle → frame → genuine approval → dispatch input

Draft stacked over #834 `dafb6aa1e8f2b92d3866962c517e8e64322c75ea` only.
No formal admission, no GET, no upload, no workflow run, no auto-approval.
This small local transport assembler removes manual envelope/locator extraction;
the fixed #820/#826 original artifact verifiers, frame, grant and pack implementation
remain unchanged. No additional witness or acceptance requirement. Actual witnesses
0/14 until Muse supplies original inputs and observes the actual new Runs.

## Exact producer inventory (attempt 1, completed/success only)

All artifact names `single-slot-final-<Run>-a1` in `pgextwin/private-prep`.
The nine #826 slots have locked exact real package/readback bytes and SHA-256;
`inventory` displays them directly from the unchanged lock. Actual outer ZIP
bytes/SHA and original frame/approval/NOTICE joins must come from Muse's own
preserved original material. The five roaring slots retain #820's actual
readback/DLL/selected-recipe checks. Old diagnostic ZIP is never a replacement.
 
| Slot | Producer Run | Artifact ID | Exact producer HEAD | Input anchor |
|---|---:|---:|---|---|
| roaringbitmap\|16 | 51840268739 | 17869554212 | `078457158cbfb89ba5840632d6ee1dba8caf6d4d` | actual inner/readback hashes from raw producer artifact |
| roaringbitmap\|15 | 51840450218 | 17869403363 | `078457158cbfb89ba5840632d6ee1dba8caf6d4d` | actual inner/readback hashes from raw producer artifact |
| roaringbitmap\|17 | 51840623925 | 17870405834 | `078457158cbfb89ba5840632d6ee1dba8caf6d4d` | actual inner/readback hashes from raw producer artifact |
| roaringbitmap\|18 | 51840795676 | 17869901334 | `078457158cbfb89ba5840632d6ee1dba8caf6d4d` | actual inner/readback hashes from raw producer artifact |
| roaringbitmap\|19 | 51840979332 | 17869384217 | `078457158cbfb89ba5840632d6ee1dba8caf6d4d` | actual inner/readback hashes from raw producer artifact |
| plpgsql_check\|15 | 51870398348 | 17881871120 | `07f7a08036f0f6c2cbf5147c8069577a228eadae` | #826 exact inner/readback bytes & SHA lock |
| plpgsql_check\|16 | 51871139497 | 17882345425 | `07f7a08036f0f6c2cbf5147c8069577a228eadae` | #826 exact inner/readback bytes & SHA lock |
| plpgsql_check\|17 | 51871400251 | 17881736644 | `07f7a08036f0f6c2cbf5147c8069577a228eadae` | #826 exact inner/readback bytes & SHA lock |
| plpgsql_check\|18 | 51871626430 | 17881797936 | `07f7a08036f0f6c2cbf5147c8069577a228eadae` | #826 exact inner/readback bytes & SHA lock |
| plpgsql_check\|19 | 51871845553 | 17881724414 | `07f7a08036f0f6c2cbf5147c8069577a228eadae` | #826 exact inner/readback bytes & SHA lock |
| http\|15 | 51852560551 | 17874467221 | `1e463549701e7383b897917df7cb06de1bf41673` | #826 exact inner/readback bytes & SHA lock |
| http\|17 | 51852925980 | 17874991019 | `1e463549701e7383b897917df7cb06de1bf41673` | #826 exact inner/readback bytes & SHA lock |
| http\|18 | 51853190675 | 17875135910 | `1e463549701e7383b897917df7cb06de1bf41673` | #826 exact inner/readback bytes & SHA lock |
| http\|19 | 51853437762 | 17875430660 | `1e463549701e7383b897917df7cb06de1bf41673` | #826 exact inner/readback bytes & SHA lock |

## Supply only the actual originals for one slot

Private local directory, not part of a repo commit:
- `producer-outer.zip`: the original downloaded Actions artifact archive (not a
  regenerated ZIP), containing exactly `unsigned-inner.zip` and `readback.json`.
- `producer-dispatch.json`: the actual original build_compare dispatch input
  file saved when Muse dispatched that producer; preserve its base64 envelope.
  That envelope carries the original `private-frame.json`, `approval.json`,
  `receipts/notice.json`, and the other prior input receipts. Never reconstruct
  an approval or substitute a later dispatch.
- `producer-approval.sha256`: the SHA-256 independently re-measured by Muse
  from the genuine original approval JSON bytes (a hash-only line or normal
  sha256sum line). The assembler compares the raw decoded original ticket
  against this independently recorded value.
- Either `locator.json` already measured by Muse for this exact artifact, or
  the preserved real REST `producer-run.json` and `producer-artifact.json`
  for that pair. The assembler measures the outer ZIP and readback SHA itself
  using the actual raw file; it checks saved REST identity, size/digest
  where provided, then delegates all inner identity and true-ticket joins to
  the existing exact verifier. To supply the REST JSON if needed, Muse alone
  may retrieve `repos/pgextwin/private-prep/actions/runs/<Run>` and
  `repos/pgextwin/private-prep/actions/artifacts/<Artifact ID>` through its
  existing authorized access, and check the exact artifact is still available
  for the permitted same-Run read. This helper never retrieves it.

Common originals (re-use already preserved):
- `sdk-<major>.json` from host intake Run 51808551945 artifact 17857825772,
  same-major SDK receipt (15,16,17,18,19).
- `pgport-readback.json` from Run 51810712634 artifact 17858506165,
  positive actual prior isolation observation.
- `fresh-live.json` for *this* selected runtime slot and actual new candidate HEAD,
  queue/active=0, exact branch/ref, same HEAD/workflow/slot prior runs=0, attempt1,
  guards, repo identity, fresh epoch per existing 900-second requirement.
- A *separately issued* new genuine per-slot runtime approval after the frame SHA
  exists. No real approval is made by this assembler. Require only the authorized
  same-major SDK and that one fixed producer artifact in the new private Run,
  never source/wheel/WinFlex/curl/other artifact/old ZIP or public output.
  `roaring_artifact_grant` (5 slots), `package_artifact_grant` (9 slots) are
  built from the actual descriptor. Do not assume acquisition consent from
  approval of a previous BUILD_COMPARE. The nine HTTP/plpgsql slots need their
  own explicit fixed-artifact acquisition authorization; HTTP remains bounded
  local loopback witness, not external TLS/full-suite certification.

## Muse local preparation

After all 15 #827 slots complete and e2e receipts are reviewed, apply #834 then
this local transport delta only; verify actual private HEAD and applicable
shared-file/296 recipe recomputation before fresh input creation. Do not
alter a running wave HEAD or substitute a projected/private prior HEAD.
Execute in the actual current private candidate tree (not the public staging
branch), with output directory outside tracked files.

```sh
P=scripts/final-private-prep/prepare-runtime14-bundle.py
python "$P" inventory
# Produce one frame using real preserved bundle. NEW is actual final private HEAD.
python "$P" prepare --slot 'roaringbitmap|16' --expected-commit "$NEW" \
  --bundle /private/originals/51840268739 \
  --sdk /private/receipts/sdk-16.json --isolation /private/receipts/pgport-readback.json \
  --live-preflight /private/fresh-live.json --out /private/runtime-16-prepared
# approval-request.json contains binding values only; Muse issues a genuine
# runtime approval independently, including approved and actual recorded_epoch.
python "$P" pack --slot 'roaringbitmap|16' --expected-commit "$NEW" \
  --prepared /private/runtime-16-prepared --approval /private/new-genuine-runtime-approval.json \
  --output /private/dispatch-runtime16.json
# Muse only; this PR never dispatches:
gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < /private/dispatch-runtime16.json
```

The first helper creates the derived private producer descriptor and the
existing runtime frame; no dispatch file until the separate genuine approval
passes the original pack checker. Any missing source file/invalid producer
evidence/old candidate context fails before actual dispatch.
Sequence remains roaring PG16→15→17→18→19, plpgsql_check PG15→16→17→18→19,
http PG15→17→18→19; HTTP16 excluded. One slot at a time with fresh inputs on
the one unchanged batch HEAD; actual observations and normal cleanup required.
Any successful fixture or descriptor preparation is not counted as runtime.
