# Independent cross-review of #638, no signer implementation changes

**Exact base:** #638 HEAD c043ce119ef6428c1b39aa5efd63c5d53c5d942c; original patch blob b0bdf80f788918d87784181aa28daa43ad2b95aa; original test blob 30220dbd52fd160753f806a753c445461584776a. The exact original six source/workflow/declaration Git blobs from the prior review were held and rechecked, not fetched anew from upstream. The exact patch was again applied only in memory; resulting auth blob f170c16351e817449d6781621be9f69c7a414f92, patch unchanged. No implementation defect reproduced in this scope. Keep the original proposal unmodified and add executable regression coverage only.

## Offline result

Python 3.12.16, existing **19/19** rerun PASS and **34/34 additional** cases PASS, combined **53/53**. All streams, events, intents, outputs, and directory objects used for altered cases are explicit in-memory fixtures. No actual GET, owner command, intent creation, Run, or signature. The actual `main()` entry executes the unchanged authorization and source-binding logic with fixture I/O, not a separate approximation.

| Boundary | Additional cases | Result |
|---|---:|---|
| Failure on second request: HTTP403/404/429/503 with timeout-like text, TLS error, incomplete stream; non-typed timeout/reset; repeated timeout; short EOF SHA mismatch; discarded Request mutation; exact GitLab commit URL | 12 | PASS: no third request. Non-timeout errors cannot become timeout success. Valid complete response still requires unchanged SHA binding. |
| Malformed commit/host, changed protected extension commit/reusable pin, substituted signer/URI/artifact/Run/attempt/event/publishing/upstream SHA guard at actual CLI | 14 | PASS: denied before URL request, binding outputs zero. |
| Exact existing owner-comment event fixture vs wrong owner numeric/payload identity, wrong issue, different extension, different comment ID | 6 | PASS: authorized-shaped fixture only; five mismatches denied before any URL request. |
| Intent emission across three majors with same immutable upstream commit; two timeout exhaustion | 2 | PASS: one complete digest after one retry total, or zero intent writes on failure. |

24 actual CLI denial cases had exit 1 and zero binding output. 19 of the 34 additional cases made zero fixture URL requests. Two valid, entirely synthetic CLI routes emitted one fixture binding record only after a full matching digest. All 13 two-request cases made at most two in-memory requests, with one 2s backoff observation (sleep intercepted).

The second HTTP status errors keep their original numeric status in the old `report_error` format; other existing non-timeout errors keep their generic/propagated failure. They are not newly mislabeled as `AUTH_UPSTREAM_ARCHIVE_TIMEOUT`; no additional retry. A typed timeout followed by short EOF still fails `AUTH_SHA_CONFLICT_4SHA`. The original invalid-source `Denied(BAD_TARGET)` correction remains enforced for malformed commit and unsupported host without URL acquisition. The local discarded Request mutation test is **not** a real redirect or transport interception test; it demonstrates the retry creates a fresh Request to exactly the same pinned URI, and does not add an alternative host/commit. Existing urllib redirect handling is unchanged; original full archive SHA binding still applies.

The full production CB70 suite, actual network availability and fresh signing run were not executed. All 26 other AST function/class definitions remain unchanged from #638. No new condition or authorization path, no extra retry. Exact #638 patch retained, no production rollout or dispatch requested or possible through this branch.

## Reproduction

Use the already held public source bytes listed in #638 and exact parent test/patch; tests verify their full Git blob identities:

```sh
python3 -B test-adversarial-cross-review.py \
 --auth <exact-original-central-signing-auth.py> \
 --upstream <exact-original-upstream_source.py> \
 --contents <exact-original-github_contents.py> \
 --package <exact-original-central-package.py> \
 --manifest <exact-pg_textsearch-extension.json> \
 --caller <exact-central-signed-main.yml> \
 --patch central-signing-auth.patch \
 --parent-test test-archive-timeout.py
```

See cross-review-results.json for per-case observed outcomes. Original #638 four files remain byte-identical. No actual network GET, existing failed Run reexecution, workflow dispatch, formal collection, publication, signing, or merge. Diagnostic296/296, repair0, formal0/296 unchanged.
