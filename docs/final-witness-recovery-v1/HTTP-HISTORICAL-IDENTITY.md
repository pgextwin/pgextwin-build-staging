# HTTP historical locator identity correction — NO-GO

Stacked on exact #589 `32413a48f18a4c0bd7bf1d138eaae4e383f24c92`; separate from the #668 roaring owned-module hook. Priority #654 HTTP4: PG15/17/18/19 old receipt recovery remains 0/4. Existing authorized private locator must match **those original identity rows**, not a caller-selected replacement history.

## Reproduced component defect

The previous CLI and `scan` accepted a caller-supplied historical receipt table without binding its original identities to #589. In an entirely in-memory fixture, an explicitly alternate table and fixture-only ZIP/readback/approval documents produced 16 false historical-recovery reports across four slots: four original ZIP, four standalone readback, four repacked-container readback-only, and four approval-file labels. Both old entry paths reproduced the **same** 16 reports; this is one root-trust defect, not 32 different recoveries. No actual historic ZIP or approval was reconstructed, matched, fetched or inspected.

## Minimal correction

The supported CLI and scan entry bind the existing #589 historical locator projection (13 fields per reviewed row: slot, PG, PR, exact HEAD, Run, artifact, repo, original ZIP size/SHA, readback size/SHA, approval pointer, required member). Canonical sorted four-row projection bytes 1,961; SHA-256 `320950629938822c347f8c93dc880f1b2159cf38c65014e488f6e8665f923a1f`. This projection is derived from the actual fixed #589 lock, not from a fixture. The caller cannot replace these facts; verify before resolving/walking/reading a selected vault. Duplicate or non-finite JSON in the supplied lock and incorrect types are rejected. Historical row ordering and unrelated future replacement planning fields may vary without changing the reviewed projection. No new recovery acceptance criterion is introduced: the existing whole original ZIP/sole readback/CRC/digest and detached-vs-original distinctions remain unchanged. The internal byte matcher has no authority to choose the historical rows.

## Executed self-test

`python3 -B docs/final-witness-recovery-v1/test-http-historical-identity.py`

Optional `--prior-script <EXACT_589_SCRIPT>` reproduces the old two entry-path false-recovery results. Fixed 29/29: two alternate-history entry-path denials before any vault access; 17 alternate typed identity denials; three malformed lock denials; four known fixed-identity normal cases (empty fixture vault; detached future-note/order permitted); one alternate same-size digest mismatch; two unchanged internal classification/path-privacy cases. All fixtures in memory; no real selected vault, network, existing protected receipt body, new original fetch, approval issuance, actual runtime or dispatch. Old HTTP4 remain unavailable in current historical records; artifact API is not queried again. The new same-package alternative route still waits for actual final package/SDK/recipe, true approval and observed bounded local API/load/cleanup. Formal 0/296; diagnosed 296/296; repair pending 0. All six true formal blockers remain open. No new formal gate or publish/sign/merge operations.
