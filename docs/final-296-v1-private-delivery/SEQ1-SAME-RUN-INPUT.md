# Seq1 same-Run fixed source/tool route — private dispatch only

This implementation is limited to #592 seq1 `pg_tle|17`, `build_compare`. It implements the owner's explicit approval to replace the obsolete branch-wide no-run condition with the truthful HEAD/workflow/slot combination and to obtain exact Git source + WinFlex within the same Run. It does not execute any workflow, change repository settings, archive an original in public, create an approval or perform formal operations. Staging is a delivery draft; only the verified private branch can execute.

## Combine with PGPORT corrective first
Transfer these exact changed files to the **private** candidate after #683 and the independent PGPORT repair, then recompute the existing 296 static effective-recipe table including changed common source/workflows and root .gitattributes as before. Commit/read back the actual private HEAD and actual seq1 recipe. Update only the manual `single-slot-final.yml` registration on private main if required for the added input schema, keeping existing private-candidate/ref/attempt guards; do not execute on main. No candidate HEAD self-embeds the approval.

## Genuine receipts
Use the supplied actual retained source reference from the previous private preparation package (104/104 source bytes, pinned GitHub tar 161369B, SHA 186bbc0c513450b15477bcafc0eee747c89b8c6dc50e11ce1abb06890938ee8a). This is not a Git checkout. From actual successful host-intake Run 51808551945 artifact 17857825772 preserve unmodified sdk-17.json and winflex.json. Require each exact receipt's schema/status/key/actual/archive and Windows provenance/deletion/non-upload/formal0; no raw originals. Use the positive actual PGPORT observation receipt after the separate corrective Run (netsh/bind/start/stop/owned loopback/cleanup). A failed or synthetic receipt is not positive isolation. This is previous observed environment evidence, not proof of a same-Run runtime canary; seq1 performs no server runtime.

Muse's real fresh live preflight input is JSON with repository=pgextwin/private-prep, repository_visibility=private, repository_id (actual), windows_x64 and guards_independently_reviewed from real checks, and live_preflight_record:
- actual branch_head/new private HEAD, branch_ref refs/heads/candidate/final-296-v1; branch_prior_runs actual non-negative total (the previous Runs remain counted); same_head_workflow_slot_prior_runs=0 only after actual inspection; same_head_workflow_slot={head: actual new HEAD, workflow: ".github/workflows/single-slot-final.yml", slot: "pg_tle|17"}.
- active_or_queued_runs, secrets, variables, environments actual zero; candidate_not_merged_to_main from actual private branch check, attempt=1, guard_expected actual, observed_epoch actual. Do not make up results or use an old public draft head.

On the actual committed private checkout run:

```shell
python scripts/final-private-prep/prepare-seq1-dispatch.py frame --expected-commit <actual-new-private-HEAD> --live-preflight <actual-live.json> --source-reference <retained-source-reference.json> --sdk-receipt <sdk-17.json> --winflex-receipt <winflex.json> --isolation-receipt <positive-PGPORT-readback.json> --out <fresh-private-input-dir>
```

It generates a real frame from those supplied actual facts, a six-member actual NOTICE input roster, raw preserved receipt copies, and reports the frame SHA. The future actual toolchain and event receipt transport SHA are explicitly null in the pre-run frame. They are observed only in the current Run. The frame binds exact source/SDK/tool pins and prior receipts. It does **not** produce an approval.

Muse independently issues the genuine original approval with the existing scope, slot, mode, head/ref, repo ID, actual raw frame hash, approved=true, attempt=1, actual recorded_epoch, private_diagnostic_output_only=true, no_formal_actions=true and no_other_external_get_or_public_output=true. Explicit new fields:
- source_intake_mode = SAME_RUN_PINNED_PG_TLE17_SOURCE_AND_WINFLEX
- private_dispatch_inputs_only = true
- allow_pinned_get = true, sdk_url = https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip, sdk_sha256 = a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08
- allow_pinned_source_get = true, source_git_url = https://github.com/aws/pg_tle.git, source_commit = 6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b
- allow_pinned_winflex_get = true, winflex_url = https://github.com/lexxmark/winflexbison/releases/download/v2.5.24/win_flex_bison-2.5.24.zip, winflex_sha256 = 39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505
- no other original GET or public output.

The raw genuine JSON must be independently preserved and its SHA computed; do not use a synthesized approval. Within the existing 900s lifetime:

```shell
python scripts/final-private-prep/prepare-seq1-dispatch.py pack --expected-commit <same actual private HEAD> --inputs <fresh-private-input-dir> --approval <actual-genuine-approval.json> --output <fresh-private-dispatch-input.json>
```

This validates the current slot, actual frame/approval binding, prior raw receipts and capsule, produces the exact workflow input JSON, and prints the capsule only (not raw private data). The additional input `private_input_envelope` is an ASCII JSON map of base64 exact frame/approval and five non-secret receipt files. Actual hosted private-run event input can be inspected by authorized repository Actions readers; it is not a secret store. No raw originals/secrets/credentials; event file read directly, not a shell argument/env/log/artifact. GitHub official [workflow_dispatch limits](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onworkflow_dispatchinputs) are 25 inputs and 65,535 characters (checked 2026-12-26); this route uses six fields and a conservative 48,000-character envelope with full payload check, HOLD if oversized. No arbitrary private-ref fetch fallback.

Muse alone dispatches, after new real HEAD and positive preflight:
- workflow `.github/workflows/single-slot-final.yml`
- ref candidate/final-296-v1
- slot pg_tle|17, mode build_compare
- expected_commit = actual new private HEAD
- allow_pinned_get = true (specific approval above only)
- sdk_preflight = v1:build-final-pg-tle-pg17-12-private-compare-v1:<actualHEAD>:<actualEpoch>:<actualApprovalSHA>:a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08
- private_input_envelope from private output JSON. Use existing operator-controlled `gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < <private-dispatch-input.json>` only when the operator is authorized and ready; dot does not run it.

## Same-Run outputs
The wrapper reads the genuine event bytes; before any GET it validates the actual private context, identical workflow/head/slot/recipe, actual frame/approval/capsule, true prior receipts and exact owner-approved URL/commit/SHA. It then verifies SDK exact raw+member receipt (archive removed), obtains genuine pinned Git commit into disposable owned workspace and independently verifies all 104 raw source files against the reviewed fixed lock and Git blob, and obtains WinFlex only at the fixed URL with archive/member SHA and prior observed receipt identity. No source tar re-GET, no alternate source/WinFlex, no credentials, no other automatic GET. The build-only driver verifies actual source tree/patch/license/SDK and captures the actual bounded adapter report (patch, scanner, 7 translation units, 37 exports, actual compiler file hashes, source/ABI facts) before removal. It returns unsigned inner ZIP plus readback only, with actual input receipt digests and verified successful owned cleanup. No raw originals/approval/frame or compiler logs in artifacts. Failure/HOLD does not admit an output. Runtime/bridge modes remain separate and unchanged. No formal package/sign/release/merge. Source inspection/tests here are local-only, not a Windows or network result.
