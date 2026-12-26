# 旧署名feedの最新中央ZIP原本：pgfaceting 5枠

**DRAFT ONLY — NO MERGE / NO DISPATCH / NO FORMAL / NO SIGN / NO PUBLISH / NO REPOSITORY OPERATIONS / NO OUTREACH / NO #930 RESTART.** 固定候補 `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` 不変。

## 実前提からの限定対象
#597 の1,080件（旧Build1,073＋feed2＋CLI5）と #1106 の実照合28件を数え直した。旧保存feedの実bytes（asset 937688164、264,834 B、SHA-256 `caed94ac25ab44abe89495a4ab360eb14c659edfeda7e3f69d01da9cdedd8863`）を再hashし、旧最新中央配布の255件を #597 内のasset ID・repo ID・release ID/tag・PG版・name・SHA-256・公式download URLで照合。**最新255/255一致・重複0**。feed本体の暗号署名verifyは未実施で、payload自身も署名claimのみ・install/publication=falseと記録している。旧中央の過去版15件は1,080台帳の対象外、legacy33・external23・standalone3も今回の中央最新復旧範囲では取得しない。

旧最新中央feed全体を原本bytesで復旧できるよう保全する場合、未照合の直接参照ZIPは250件。これは条件付きで必要な最小のbyte部分集合であり、HOLD-OWN-01を自動で閉じる個別承認ではない。残1,052件を無差別取得せず、まず正本で一致した旧pgfaceting v0.2.0-windows.1 PG15–19、1 releaseの5 ZIPのみに限定した。他802件（SBOM250・provenance bundle250・SBOM bundle250・checksums52）は本回未取得、暗号署名や復旧方法に応じた別証跡であり不要と断定しない。

## 新規実測
旧repo ID 1405931353、release ID 479279584、tag `pgfaceting/v0.2.0-windows.1`、immutable=false。公式release metadata と元feedの固定5件が全て一致。公式asset URLのHTTPS GETと許可済みGitHub配布先のみ使用し、各原bytesの全長・SHA-256・ZIP内部CRCを確認した。初回4/5、PG18通信例外1件を同じIDで一度のみ再試行して一致。

| PG | asset ID | 期待/実B | SHA-256一致 | CRC |
|---:|---:|---:|---|---|
| 15 | 869211965 | 11386 | MATCH | PASS |
| 16 | 869212017 | 11385 | MATCH | PASS |
| 17 | 869212053 | 11385 | MATCH | PASS |
| 18 | 869212099 | 11385 | MATCH | PASS |
| 19 | 869212120 | 11381 | MATCH | PASS |

**新規5/5 MATCH、0 mismatch、0 unavailable、合計56,922 B。** 再読戻し5/5、非公開保全ZIPのCRC6/6（受領票含む）、原本再hash5/5。公開受領票はID・公開locator・期待/実size/sha・実測状態のみ。原本、私的保全先、資格情報、署名本体なし。

## 分子と境界

- 旧最新中央ZIP実原本 **5/255 → 10/255**、残250件を分母とする今回の実照合 **0/250 → 5/250**（残245、追加取得停止）。
- 旧1,080台帳の合計実原本 **28/1,080 → 33/1,080**（重複0、残1,047）。#1106の重要28件は再取得していない。
- #1109の既28 rollback manifest／署名実行入力に非重複。新5件の暗号署名・実復旧は未実施、別途SBOM・署名bundle・信頼根・旧route/権限・採用範囲の検証が要る。完全復旧範囲の決定や操作の許可を代行しない。
- 技術5/6、HOLD-OWN-01保留、限定正式結合開始承認のみのまま、正式0/296・NOTICE正式0/83。実操作なし。
