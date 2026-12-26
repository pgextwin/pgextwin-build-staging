# Audit of 18 staging drafts

All 18 drafts were open against main at the commits in their RESULT reports. All 18 coverage claims stand. No corrections. Production stays at 5/296 and formal binding at 0/296. Hold remains in place.

Muse compared the reports with staging PR metadata, ran each pinned pack's offline test and compared manifest IDs. The frozen candidate/final-296-v1 ref matched 095ebfc6f48b97d6163b190e1e4e95f8feb2608f. This is one shared ref check at audit time. Historical observations were reviewed as records without repeating live operations.

The five slot groups partition 296 without duplicates. The seed, simulation, parity, recovery and site reviews cover that same matrix. Repeated reviews add no production slots. Each fraction below measures only its named activity.

|Draft|Coverage sustained|Overlap and limits|
|---|---|---|
|#1186|Private repositories 2/2|2 verified and 1/1 local seed. #1198 and #1224 reuse the seed. Catalog commits 0/1.|
|#1188|Wave0 inputs 5/5|Five plpgsql_check majors already in #1202 production. CLI and judgments each 0/5.|
|#1191|Ordinary reviews 180/180|Standard, core and Lua hold form one #1202 blocked group. Selection and adoption each 0/180.|
|#1194|Priority searches 12/12|Mismatched and absent in #1202 priority. Real producers 0/12.|
|#1195|NOTICE searches 83/83|Diagnostic and missing in #1202 NOTICE. Six individual records give zero formal receipts.|
|#1198|Display inputs 29/29|Displayed and pending from #1186. Same 29 in #1224. Five watch notes separate.|
|#1200|Build packets 4/4|Four candidates held again in #1219. Decisions and merges each 0/4.|
|#1202|Simulation slots 296/296|#1188 and #1207 supply 21 simulated passes. #1194, #1195 and #1191 supply 275 blocked. Formal bindings 0.|
|#1205|Post-publication records 85/85|Six channels and 79 outreach entries recur in #1227. 24 drafts + 44 receipts + 10 missing + one deferred. No submissions or sends.|
|#1207|Next inputs 16/16|q3c, rum, pg_partman and one pg_bigm in #1202. No dispatch. Last slot lacks safe isolation.|
|#1209|Static checks 33/33|Ports (4+2+18+1+1) and CLI (1+4+1+1) inform #1221. No runtime pass.|
|#1211|GET attempts 62/62|Readable and forbidden responses include both #1186 candidates. App assignments known 0/80.|
|#1213|Inventory categories 7/7|189+5+5+5+1+2+5 = 212 distinct receipts of 1080 through #1210. 868 missing. #1221 extends this baseline. No acquisition.|
|#1216|Parity slots 296/296|Same #1202 slots. Reported 161+66+29+35+5 also totals 296. Class drift unresolved. No license closure.|
|#1219|Readiness checks 8/8|Includes #1200 holds. Historical names 254/255, claims absent. Signing and publication zero.|
|#1221|Recovery and canary inputs 15/15|Recovery surfaces, workflow records and majors reuse #1202 keys. Ten distinct later IDs imply 222/1080 versus #1213 and 194/250 conditional. No custody or execution credit.|
|#1224|Site rows 92/92|#1186 central and #1198 exclusion IDs counted once across languages. Live target 52/63 and 250/296 pairs. Exclusions 8/29.|
|#1227|Handoff steps 32/32|Integrates all 17 predecessors. Thirteen owner questions listed, none decided. #1222 title adds no custody credit.|

Run `python3 test_offline.py` here to check the saved snapshot. The test does not refresh GitHub status.
