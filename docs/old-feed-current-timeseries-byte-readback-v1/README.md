# 旧feedの最新中央ZIP原本：timeseries 4枠

**DRAFT ONLY — NO MERGE / NO DISPATCH / NO FORMAL / NO SIGN / NO PUBLISH / NO REPOSITORY OPERATIONS / NO OUTREACH / NO #930 RESTART.** 固定候補 `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` 不変。

## 次の限定対象
#1110で旧feedの旧中央最新255 ZIP参照を #597 と全件照合済み。先行実原本は #1106 の5 ZIP＋#1110 pgfaceting PG15–19の5 ZIP＝10/255、未確認245。未確認releaseごとの期待bytes合計を昇順に計算し、最小の全版release **timeseries v0.2.1-windows.1 PG15–18、4 ZIP・65,039 B**に限定した（次候補は73,367 B）。この確認は旧latest中央feed全体を原本bytesで保全する場合の条件付き必要範囲; 新候補のPolicy A、bridge、正式採用・公開の判断ではない。全1,052件や別assetへの無差別取得はしない。

## 実測
旧Build repo ID 1405931353／release ID 479052487／tag `timeseries/v0.2.1-windows.1`／immutable=false。既保全の旧feed原bytes（asset937688164、264,834 B、SHA-256 `caed94ac25ab44abe89495a4ab360eb14c659edfeda7e3f69d01da9cdedd8863`）を再hashし、今回の4参照と #597 のID/版/name/SHA/URL一致を確認した。公式release metadata、固定HTTPS asset GET、完全byte size/SHA、ZIP CRCを確認。初回2/4・PG17/18のHTTP 503を各同じasset IDで一度だけ再試行し一致。

| PG | asset ID | 期待/実B | SHA-256一致 | CRC |
|---:|---:|---:|---|---|
| 15 | 868066326 | 16261 | MATCH | PASS |
| 16 | 868066376 | 16259 | MATCH | PASS |
| 17 | 868066418 | 16261 | MATCH | PASS |
| 18 | 868066456 | 16258 | MATCH | PASS |

**新規4/4 MATCH、0 mismatch、0 unavailable、合計65,039 B。** 原本ZIP CRC4/4、保全後再hash4/4、非公開保全ZIP CRC5/5（受領票含む）・原本再読戻し4/4。公開は期待/実hash・size・公開locators・status等の受領票のみ。原本・私的保全先・秘密情報なし。

## 分子と境界

- 旧最新中央ZIP実原本 **10/255 → 14/255**、#1110時点の未取得250の内訳 **5/250 → 9/250**（残241）。
- 旧全1,080件の実原本 **33/1,080 → 37/1,080**（残1,043、重複0）。
- 既 #1109 rollback manifest28件の分母を変更しない。別レーンの署名実測に新4件は加えない。新4件の暗号署名検証0/4、復旧実操作なし。残802 companion assetsの必要性は署名・復旧証明方法別のため未取得。
- HOLD-OWN-01保留、技術5/6、正式0/296、NOTICE正式0/83。追加GET停止。
