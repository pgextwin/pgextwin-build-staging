# What still needs a decision?

Keep the current release in place. The owner already confirmed the frozen version 095ebfc6 on 2026-12-27 at 00:46 JST (1/1). No repeat approval is needed.

**13/13 ready, 0/13 decided.** Production stays 5/296 and formal binding stays 0/296. Choosing a recommendation alone earns no build, review or delivery credit. All counts are snapshots from [handoff #1227](https://github.com/pgextwin/pgextwin-build-staging/pull/1227), audited in #1228.

Proposed routing counts each item once by who handles the next question. The owner has 10 choices. D1–D4 are independent of this release. The administrator has one readiness check and Muse has two. Those checks grant no permission to change versions, repositories or public links. dot continues ZIP recovery and Gemini continues Windows safety work.

Record the item ID, option and exact scope separately when decided. Keep private details out of staging. No action is authorized here.

Run `python3 test_offline.py` beside the manifest to verify this packet.

## Owner · 10

### D1 · Should we change the license shown on the package?

1. Keep the current label pending manual review
2. Accept the MIT label once the source terms confirm it

**Recommend 1.** The bundled MIT text is unchanged. That alone cannot settle the change from BSD 3-Clause in #1053.

**Counts.** One of 0/4 build decisions. No change to 5/296.

**If deferred.** The label change stays on hold.

**Follow-up.** Muse compares source terms and package text for owner review.

### D2 · Should orafce move to a newer version?

1. Keep 4.17.3 for this release
2. Consider 4.17.4 in a separate post-freeze review

**Recommend 1.** Changing versions would invalidate the frozen comparison for #1052.

**Counts.** One of 0/4 build decisions. Production stays 5/296.

**If deferred.** 4.17.3 remains the reference.

**Follow-up.** Muse checks #1052 separately after the freeze.

### D3 · Should pg_textsearch include another package?

1. Keep 1.6.1
2. Review 1.7.0 for a later release with the extra package

**Recommend 1.** The package count in #1051 rises from 24 to 25 and needs a contents check.

**Counts.** One of 0/4 build decisions. No extra credit toward 296.

**If deferred.** The new package stays outside the release.

**Follow-up.** Muse compares the two package lists and checks the added file set.

### D4 · Should the failed Windows build join the release?

1. Keep #1040 out
2. Reconsider for a future scope after both source fixes and fresh Windows results

**Recommend 1.** All five Windows jobs failed. The four patched checks were diagnostic.

**Counts.** One of 0/4 build decisions. Outside 296 even if reconsidered.

**If deferred.** No new build enters the plan.

**Follow-up.** Muse reviews both fixes and Windows evidence.

### D6 · Which packages may join the release, and what work may run on each?

1. Decide inclusion and permitted actions separately for each verified package
2. Exclude or hold any package with incomplete proof

**Recommend 1.** The baseline approval covers neither individual actions nor missing license evidence. Match repository ID, version, operation, mode and dependency hashes first.

**Counts.** Production 5/296 and formal binding 0/296. License notices have 6/83 individual reviews and 0/83 formal closures. Alternative build routes have 0/180 adoptions. Each requires its own record.

**If deferred.** No new action or adoption. Missing dependencies block consumers.

**Follow-up.** Muse checks #1202 in dependency order and reconciles evidence under each separate grant.

### D7 · What may go into the empty catalog, and which package registry may it use?

1. Wait for verified repository and file mappings
2. Authorize exact initial contents and registry use separately once verified

**Recommend 1.** The 58 prepared files could point to the wrong downloads until final identities match.

**Counts.** First catalog commit 0/1. Target 63 extensions and 296 pairs. Live coverage stays 52/63 and 250/296.

**If deferred.** The clean catalog stays empty.

**Follow-up.** Muse checks the #1186 seed against accepted files and registry identities.

### D8 · May the release carry our digital signature?

1. Withhold permission
2. Permit only the exact verified release and signing workflow after checks pass

**Recommend 1.** The build failed and proof of origin was skipped. Check trust renewal before 2027-01-05 15:00 UTC.

**Counts.** Signing 0/1. Historical file names at 254/255 do not prove readiness.

**If deferred.** Publication waits for verified signatures.

**Follow-up.** Muse checks #1219 evidence and trust dates. The owner designates a signing operator separately.

### D10 · May people download this release publicly?

1. Keep the current release available
2. Permit the exact release and update feed after signatures and origin checks pass

**Recommend 1.** The fixed update address returned 404. Verify the signed file list and approved addresses first.

**Counts.** Publication 0/1. Production stays 5/296.

**If deferred.** Public Windows checks and link promotion wait.

**Follow-up.** Owner names a release operator. Muse compares public downloads and hashes with #1219 after authorized release.

### D12 · Where should we submit the site, and should it use visitor analytics?

1. Keep analytics off in the proposal and review each channel after public checks
2. Specify a GA4 policy and select individual channels once final addresses and hashes are verified

**Recommend 1.** Six prepared submissions still lack final addresses. Analytics needs an explicit choice.

**Counts.** Submissions 0/6. Each receipt counts once. Outreach stays 0/79.

**If deferred.** Missing receipts delay the Windows port review and contact.

**Follow-up.** Owner handles each authorized submission. Muse checks six receipts before PGPORT review.

### D13 · Who may receive a message, and what may we say?

1. Review each destination, text and order after Windows port checks
2. Exclude selected contacts or postpone the whole list

**Recommend 1.** 55 destinations are blank and ten permission receipts are missing. Skip deferred, held and watch entries.

**Counts.** 68/79 traceable. Approvals 0/79 and sent 0/79 are independent.

**If deferred.** No contact while permission or port evidence is missing.

**Follow-up.** Muse reconciles #1205 privately. A separately authorized sender needs explicit send permission per entry.

## Administrator · 1

### D9 · Can both repositories change names and visibility safely and be restored together?

1. Keep both in place while access and recovery are uncertain
2. Report readiness once both identities, permissions and recovery records match

**Recommend 1.** Unknown access could interrupt delivery. A ZIP count alone cannot prove recovery.

**Counts.** 0/80 assignments confirmed. Completed transitions unknown out of 2. No recovery credit.

**If deferred.** Both transitions wait. Keep the existing service available.

**Follow-up.** Administrator checks #1211 and #1221 privately. Owner grants each transition separately and must separately authorize any incident restoration.

## Lane · 2

### D5 · Can both tools use the same versions of the software they depend on?

1. Hold affected builds and compare exact versions
2. Escalate an irreconcilable conflict for a future scope change

**Recommend 1.** The analyze and timeseries requirements disagree. Testing needs a documented scope.

**Counts.** 0/12 priority builds have matching production evidence. Dependent rows cannot advance toward 296.

**If deferred.** Both chains stay blocked.

**Follow-up.** Muse checks each PostgreSQL major against #1194 and sends any change of scope to the owner.

### D11 · Are the English and Japanese links ready to switch?

1. Keep existing links and check both languages
2. Recommend a switch once all pages and five Windows versions pass

**Recommend 1.** Readers would miss 21 exclusions on each surface. Windows results are still unknown.

**Counts.** Live exclusions 8/29 per language and format. Separate links 0/4. Recheck 92 rows and 250/296 live pairs against the full target.

**If deferred.** Existing links remain and the missing entries stay flagged.

**Follow-up.** Muse checks HTML, README and search under #1224. Switch only with separate owner authorization.
