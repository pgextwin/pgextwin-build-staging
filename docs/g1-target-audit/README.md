# G1 target audit · Muse

Companion to #1308 and #1309. Audit 2/2, execution 0/2. No authority to execute.
The manifest lists initial names and visibility by ID, then ordered resulting states
[ID, name, visibility] under pgextwin. All 27 public archives are excluded by name
and ID. Neither -dev name appeared in the authenticated inventory and both returned
404. Recheck immediately before use. A 404 alone cannot establish availability.

Before confirmation, refresh exact names, IDs, visibility and main SHAs, record
Pages and protection settings, and reconcile administrator access per #1211.
Build candidate main was 01b8be6266b5054ec5f5f695828309f8c1e22beb,
ahead of or different from #1308's f285ef1c snapshot. Do not use that stale
snapshot or repeat the build publication request. Stop for drift or ongoing writes.

## Owner wording for future use only

> I authorize Muse at [JST window] with [rollback lead] against [reviewed snapshot]
> in pgextwin to rename build 1405931353 to build-dev, make it private, then
> rename public build-clean-candidate 1512723678 to build keeping it public.
> After verification, rename catalog 1405939279 to catalog-dev, make it private,
> rename private catalog-clean-candidate 1512723737 to catalog and then make it
> public. I authorize reversal of completed steps on failure. I accept possible
> Pages interruption, lost redirects and social metadata, and irreversible public
> exposure. No deletion, archive changes, staging or private-prep operations.

After each step read back full name, ID, visibility and unchanged main SHA.
Check each pair before proceeding and verify catalog Pages at
https://pgextwin.github.io/catalog/ plus protection and access against the
reviewed settings. On mismatch stop, resolve actual state by ID and reverse only
confirmed changes, catalog first. Re-private a published replacement catalog
before restoring its candidate name. Return replacement build to its candidate
name still public. Within each pair free the canonical name before restoring
the old repository to public and renaming it back. Recheck the initial mapping
and Pages. Escalate collisions or uncertain identity without overwriting anything.

Run python3 test_manifest.py offline. The archive checksum pins the sorted
name-to-ID JSON from the authenticated organization inventory.
