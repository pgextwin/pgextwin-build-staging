# 旧feedの最新中央ZIP原本：index_advisor 5枠

**DRAFT ONLY — NO MERGE / NO DISPATCH / NO FORMAL / NO SIGN / NO PUBLISH / NO REPOSITORY OPERATIONS / NO OUTREACH / NO #930 RESTART.** 固定候補 `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` 不変。

## 次の限定対象
#1110で旧feedの旧中央最新255 ZIP参照を #597 と全件照合済み。先行実原本は #1106 の5 ZIP、#1110 pgfaceting 5、#1113 timeseries 4＝14/255、未確認241。未確認releaseごとの期待bytes合計を昇順に計算し、最小の全版release **index_advisor v0.2.1-windows.1 PG15–19、5 ZIP・73,367 B**に限定した（次候補74,141 B）。これは旧latest中央feed全体を原本bytesで保全する場合の条件付き必要範囲であり、正式採否・公開・実復旧の判断ではない。全資産や別assetへの無差別取得なし。

## 実測
旧Build repo ID 1405931353／release ID 477631975／tag `index_advisor/v0.2.1-windows.1`／immutable=false。既保全の旧feed原bytes（asset937688164、264,834 B、SHA-256 `caed94ac25ab44abe89495a4ab360eb14c659edfeda7e3f69d01da9cdedd8863`）を再hashし、今回の5参照と #597 のID/版/name/SHA/URL一致を確認。公式release metadata、固定HTTPS asset GET、完全byte size/SHA、ZIP CRCを確認した。

| PG | asset ID | 期待/実B | SHA-256一致 | CRC |
|---:|---:|---:|---|---|
| 15 | 863523791 | 14675 | MATCH | PASS |
| 16 | 863523827 | 14673 | MATCH | PASS |
| 17 | 863523850 | 14675 | MATCH | PASS |
| 18 | 863523880 | 14672 | MATCH | PASS |
| 19 | 863523910 | 14672 | MATCH | PASS |

**新規5/5 MATCH、0 mismatch、0 unavailable、合計73,367 B。全5件初回成功、再試行0。** ZIP CRC5/5、非公開保全後再hash5/5、保全ZIP CRC6/6（受領票含む）と原本再読戻し5/5。公開は期待/実hash・size・公式locators・statusなど受領票のみ。原本・私的保全先・秘密情報なし。

## 分子と境界

- 旧最新中央ZIP実原本 **14/255 → 19/255**、#1110時点の未取得250の内訳 **9/250 → 14/250**（残236）。
- 旧全1,080件の実原本 **37/1,080 → 42/1,080**（残1,038、重複0）。
- #1109 rollback manifest28件、#1112署名観測、#1110/#1113原物を再投入しない。新5件の暗号署名検証0/5、復旧実操作なし。別証跡802 companion assets未取得。
- HOLD-OWN-01保留、技術5/6（増分0）、正式0/296、NOTICE正式0/83。追加GET停止。
