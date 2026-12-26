# 旧主要28公開assetの実原本再hash照合

**28/28 一致、0/28 不一致、0/28 取得不可**（合計 11,011,370 B）。対象は #605 の `old-critical-metadata-readback.json` の28個固定のasset IDのみ。#597 の旧配布基準を参照し、実取得直前に同じ3 releaseの公式asset ID・名称・サイズ・digestを照合した。取得した実bytesと期待値の組を `receipt.json` に記録する。

| 対象 | 実バイトSHA-256一致 | |
|---|---:|---|
| 旧Build pg_statviz v1.3-windows.1 | 21/21 | release 488841215 |
| 旧Catalog signed feed | 2/2 | release 496783065 |
| 旧CLI v0.8.2 | 5/5 | release 488710635 |
| 合計 | **28/28** | 原本照合 0 → 28 |

## 実測と範囲

- #605 の exact HEAD `e8909a6a3afda64b44c11d3a3340e0ec1e47cffa` にある28行と現在の公式releaseメタデータ28/28が一致。
- 公式asset metadataから返る公開ダウンロードURLで取得し、完全なresponseの原bytesをSHA-256・長さと照合した。初回20/28一致、8/28取得不可（HTTP 503 2件・通信例外6件）。同じ8 IDのみ1回再試行、8/8一致。エラー応答やAPI metadataをassetとして数えない。
- 実原物は非公開保全。保全ファイルの独立再hash 28/28、非公開保存用ZIPから同じ原物の再読戻し 28/28、CRC29/29（receipt含む）。実bytesはこのPRに含めず、公開可能なID、期待/実size、期待/実SHA-256、公式locator、照合結果のみを記録。
- #597 の全体基準（旧Build 1,073 asset ＋ feed 2 ＋ CLI 5＝1,080件）には残る1,052件がある。元々のreleaseはいずれもimmutable=false。28原本の一致は暗号署名検証、全旧原本保全、正式rollback manifest/receipt、移行設定や復旧成功を意味しない。別の正式採否・署名・復旧確認を代替しない。

凍結HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` は不変。技術閉鎖5/6、HOLD-OWN-01保留、00:46の正式結合開始限定承認1/1、正式結合0/296、NOTICE正式閉包0/83を維持。A/B/C、採用/保留scope、timeseries Policy A正式採用、SPDX修正版採否、復旧原本全面検証、closeHoldOwn01の明示判断は代入しない。

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO SIGN / NO PUBLISH / NO REPOSITORY OPERATIONS / NO OUTREACH / NO #930 RESTART.**
