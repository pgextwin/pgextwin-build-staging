# S2 clean private creation → numeric ID → private ledger handoff

**Draft-only, no execution.** #841 already supplies the two operation
plans, creation/metadata, protections, Actions and Pages, and final
cutover commands. #844 S1–S3 explicitly says to acquire actual new IDs
in S2 and bind them before S3. However #841's explicit numeric-ID
`gh api ...` commands are in Phase 5 *after* public cutover. This minimal
handoff closes that procedural gap: retain original create response,
read the new temporary-private repository back, write the real ID fields
to a private ledger copy before S3. There is no additional formal gate,
no new approval authority, no live code to run an API, no automatic
candidate ID substitution, and no repository operation has occurred.

Exact reviewed #841 source HEAD
`e5f1a8072aaf1e6616fbb74c4b12e8bc2381f382`,
`clean-repos-2-executable-direct-inputs.json` Git blob
`ea0817cd1752e02d20327ed52db615bfb9a41be8`.
Existing #844 HEAD `b6a9ac9f03e5ca6d8d4c87f27d579ebdc36bd296` owns the
actual owner decision and S1 technical/old-rollback prerequisites.
#607/#605 role/name/authorization constraints unchanged.

| Role | Authorized future temporary candidate name | Old IDs excluded | Staging IDs excluded |
|---|---|---|---|
| Build | pgextwin/build-clean-candidate | 1405931353, 1405939279 | 1504524330, 1504524633 |
| Catalog | pgextwin/catalog-clean-candidate | same | same |

Both private empty, distinct new numeric and node IDs. Existing final
public names pgextwin/build and pgextwin/catalog are not the creation
targets. Existing name lookup 404 alone is not proof of availability;
authorized org administrator must verify exact private temporary names
and actual permission at execution time. Never overwrite/reuse an
existing repository or retry uncertain create blindly. No rename,
visibility change, old repo action, deletion, formal admission, signing
or publication in this handoff.

## A. Prepare local request bodies now (offline only)

Set `INDEX` to the exact #841 JSON file and `TOOL` to the helper in
this draft. `B`, `C` are new private local evidence directories outside
the public checkout. Use exclusive output paths; retain them privately.

```sh
python3 -B "$TOOL" --index "$INDEX" payload --role build --out "$B/create-payload.json"
python3 -B "$TOOL" --index "$INDEX" payload --role catalog --out "$C/create-payload.json"
```

The bodies contain exact #841 temporary names, private=true,
auto_init=false, existing description/homepage and initial features.
The remaining #841 Phase 2 Actions/Topics/repo settings commands are
unchanged. Payload alone is not owner approval or actual creation.

## B. Future S2 only: Muse executes after actual #844 S1 approval

**These commands are unexecuted.** Before either command, Muse verifies
existing S1 technical 5/6 actual closure and old rollback original
proof, actual owner A/B decision and explicit
`cleanReposApproval.createPrivateCandidates=true`, exact names and
access. Preserve genuine original `OWNER_FORM` and its independently
recorded `OWNER_SHA`. #841 original `gh repo create` Phase 1 and the
alternative below are **mutually exclusive**. To retain the actual
create response body for the local handoff, use the REST form instead of
also issuing `gh repo create`.

In the approved org with the approved authenticated account, serially:

```sh
# BUILD ONLY — first creation; never run until authorized
gh api --method POST orgs/pgextwin/repos --input "$B/create-payload.json" > "$B/create-response.json"
# Must be successful; stop on conflict/error/uncertain response.
gh api repos/pgextwin/build-clean-candidate > "$B/readback.json"
# Use exact original bytes, not --jq or edited/reserialized JSON.
python3 -B "$TOOL" --index "$INDEX" ledger --owner-form "$OWNER_FORM" \
  --independent-owner-sha256 "$OWNER_SHA" --build-originals "$B" \
  --out "$PRIVATE/build-actual-id-ledger.json"

# Only after the first response/readback identity is reconciled:
gh api --method POST orgs/pgextwin/repos --input "$C/create-payload.json" > "$C/create-response.json"
gh api repos/pgextwin/catalog-clean-candidate > "$C/readback.json"
python3 -B "$TOOL" --index "$INDEX" ledger --owner-form "$OWNER_FORM" \
  --independent-owner-sha256 "$OWNER_SHA" --build-originals "$B" --catalog-originals "$C" \
  --out "$PRIVATE/clean-repos-actual-id-ledger.json"
```

The GitHub request is a real external mutation, not automatically invoked
by the local helper. The helper compares same exact private name/owner,
actual positive numeric ID and node ID across original create/readback,
old+staging exclusion and separate Build/Catalog identities. For a failed
second creation, preserve the already measured first private identity
(1/2), stop, and keep old public services unchanged; never create another
repository blindly or infer the second ID. A create response alone,
a stale prior ID, API 404, or synthetic metadata is not an actual ID.

Use #841 Phase 2 immediately after each actual identity is captured,
including disable Actions before any source/workflow placement. With
the approved readback, preserve optional original `branches.json`,
`tags.json`, `actions-permissions.json`, and `topics.json` in each
directory (existing #841 empty/Actions-disabled/setting expectations).
Those raw pointers are retained if supplied; the helper does not certify
S3 cleanliness/permissions, authorize public cutover or create a clean
commit. If actual default branch is not main, retain the measured ID
and stop S3 until the existing plan is reconciled; no unapproved rename.

## C. Ledger reflection, before initial commit or final rename

The new file is a **private copy of the fixed #841 ledger**, not a change
to #841 public staging. It updates only actually evidenced roles' two
runtime fields:

- `repositories[0].runtimeAndOwnerPendingFields.actualNewRepoId` and
  `actualNewNodeId` (Build); analogous `repositories[1]` (Catalog).
- `counts.actualCleanRepoIds`, `counts.actualCreated`, and actual
  provenance-described `governance.repoCreationExecuted` reflect
  supplied actual responses; not operations executed by the helper.
- `actualIdentityHandoff` records original response/raw approval SHA,
  exact name/visibility/timestamp/role, action and settings pointers if
  available, exact machine ledger delta and two role ID bindings.
  Initial commit SHA stays null; #844 full owner-decision numerator,
  formal/visibility/rename/delete/sign/publication state are not
  inferred or modified by this identity-only handoff.

Read the actual role mapping from
`actualIdentityHandoff.nextRoleBindings.build` and `.catalog` in
Muse's actual private ledger. Only when both actual IDs, approved
clean source/history/settings and all existing S3 evidence are present
can Muse rebind the approved clean snapshot's actual ID-dependent
ReleasePins.cs / SignedPublicCatalogFeed.cs / registry/feed/workflows
under #844 S3. No search-and-replace of every old ID, no
old/staging-ID trust fallback, no snapshot mutation in this helper.
#841 Phase 3–5 cutover remains a **separate** expressly authorized scope.
Do not upload original create/readback JSON, genuine owner file or
private ledger into this public draft.

Current state at preparation: direct-input readiness 2/2 as before;
actual IDs 0/2, actual created 0, owner final decision 0/1, formal
0/296. No real request has been sent. Local testing uses only
the exact #841 public source and explicitly synthetic fixture IDs,
owner form and API responses.
