# Trusted local WinFlex input connection and remaining source handoff (NO-GO)

This is a **stacked rehearsal draft** on #585 (actual final-ten adapter transplant), to combine with #584 (NOTICE/recipe overlay) and #586 (actual retained output comparator). It adds a local-only intake for the accepted WinFlexBison original and a single explicit pg_tle toolchain declaration. The declaration starts from #584's selected manifest; only one `build.toolchain` value is added over it, not a different packaging/license/source scope. Do not merge or dispatch this branch. Central original source paths and actual proof status are in the lock.

## WinFlex supply exact contract

Muse must supply the original `win_flex_bison-2.5.24.zip`, official upstream `https://github.com/lexxmark/winflexbison/releases/download/v2.5.24/win_flex_bison-2.5.24.zip`, 1,042,625 bytes, SHA-256 `39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505`. Archive contains exactly one executable named `win_flex.exe` at the root, 569,344 bytes, SHA-256 `d370f1880fd7606325aefdf1bc10a0023187d63eb70455630550b609ff06cc46`, PE I386. Provide private origin/retrieval UTC/full SHA-size record; final host must receive that exact unmodified file in an explicitly designated regular local absolute path. No upload into public staging. A user desktop/private vault path is not accessible to a GitHub-hosted runner unless an authorized transport to the trusted build host is established. Alternatively request a separately approved bounded exact upstream-original fetch on the trusted host, not in the adapter; that route is not added here and no GET is made.

**Muse original report received (subsequent to draft creation):** private archive and inner EXE were actually rehashed by Muse and both expected byte lengths and full SHA-256 matched. This closes the private-origin possession/hash confirmation only, not trusted runner delivery or this verifier's positive execution. The archive must not be uploaded publicly or transferred through PATH/network fallback.

Example approved trusted Windows host destination (replace root with the genuinely connected host's private durable input directory):
```text
C:\pgextwin-private-inputs\winflex\2.5.24\win_flex_bison-2.5.24.zip
```
An absolute, existing, regular non-reparse file under the exact basename is required. Use read-only ACL at the source; the trusted host makes its own fresh verified copy for the adapter. Optional local, no-build/no-network positive intake verification on the supplying host:
```powershell
python scripts/verify-winflex-local-original.py --original 'C:\pgextwin-private-inputs\winflex\2.5.24\win_flex_bison-2.5.24.zip'
```
Expected status `LOCAL_ORIGINAL_STATIC_IDENTITY_ONLY`, exact archive/file SHA, CRC true, I386, executed=false, formalBindingCount=0. Only the future trusted caller (not an ambient environment variable, not a public workflow input containing a personal path) binds the same path as `-PinnedWinFlexArchivePath 'C:\pgextwin-private-inputs\winflex\2.5.24\win_flex_bison-2.5.24.zip'` when all existing approvals and isolation conditions are met. Actual hosted transport is still not recorded; no build invocation in this step. Missing file, wrong basename/size/SHA, unsafe or duplicate entries, CRC failure, wrong/multiple executable, wrong PE, absent/wrong declared toolchain or inability to stage/clean the owned copy all remain fail-closed HOLD.

The new local verifier is read-only, exact raw archive + actual root EXE size/SHA/PE + unique relative paths/CRC. Trusted host accepts only explicit `-PinnedWinFlexArchivePath` for the declared pg_tle local toolchain, validates original then a fresh owned staged copy. The sole explicitly constructed adapter extra value is `PGEXTWIN_PINNED_WINFLEX_ARCHIVE`; no ambient parent value accepted, no PATH or secret/credential override. After use parent re-verifies and removes only the owned stage file and empty directory, regardless of adapter outcome; cleanup failure prevents continuation. No smoke test gets the extra. The read-only attribute protects against accidental writes, not a process security boundary.

Actual current central runner source implements credential stripping and per-run clean home; it is not itself evidence of LocalService, token or network firewall isolation. Retain approved isolated diagnostic launcher, read-only ACL and egress denial where needed; do not weaken isolation or claim it from this draft. The private candidate’s existing DEPENDENCY_RUNTIME_HOLD was preserved in the in-memory five-anchor rebase check; the public shared-runner files are not wholesale substituted into the private candidate. No private files were written. Hosted transport/caller input wiring, genuine original positive verification, actual Windows PowerShell/isolated adapter/SDK build/cleanup remain **unexecuted**. Current workspace search found no identical-named WinFlex archive; do not imply private owner copy absent. If supply not connected, do not dispatch any Windows build.

### Supply-independent checks (actual source)

* Actual pinned central environment builder: 12/12; explicit safe key passes, ambient path/token/home excluded, base PATH preserved, smoke has no extra and prohibited names/type rejected. Private candidate env and runner function AST are equal to public base. All five exact integration anchors match private source, reverse exact and dependency HOLD unchanged.
* Offline verifier negative tests 3/3: absent named original, wrong real retained archive bytes, wrong name. No synthetic archive was created; positive archive verification is pending genuine original.
* Roaringbitmap fixed upstream suite source fixture Git blobs 40/40 across five PGs; same 8-member roster and exact REGRESS case order (roaringbitmap, roaringbitmap64, roaringbitmap_upgrade). This is static source identity, not runtime or final-package proof.

## Remaining private deliveries

* **roaringbitmap**: exact retained old provider artifacts and expected module hashes for five PGs in handoff JSON. New actual final per-PG inner ZIP and full install roster/producer receipt after controlled build, actual SDK/recipe/provider identities, and bounded same-package loaded DLL witness as described. If final package materially differs, retest only affected scope; prior 3/3 is not full suite or formal binding. PG15 prior raw-held receipt must remain unqueried in this review. No runtime workflow created or dispatched.
* **HTTP**: historical PG15/17/18/19 receipts were exact API 404; locate exact raw ZIP in Muse private preservation by IDs and digest table (the records carry ZIP/readback size/SHA; verify CRC and single readback.json). For PG15/17/18, rehash genuine approval JSON to exact pointers, PG19 prior true approval confirmed. Report result or hand actual bytes through authorized private Library/workspace; no public raw, no reconstructed evidence, no external TLS scope.

Diagnostic 296/296 and failed repair 0 unchanged. Formal0/296. Source-only draft, no runtime, output production, publication, signing, merge or workflow_dispatch.
