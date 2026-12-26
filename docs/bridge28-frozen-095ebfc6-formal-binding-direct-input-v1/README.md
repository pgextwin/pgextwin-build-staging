# Bridge 28辺 凍結候補 095ebfc6 正式依存元・SDK結合 ready直接入力（0/28 → 28/28 ready・formal 0/28維持）

**ドラフト専用 · 正式収録・公開・署名・マージ・dispatch・上流送信・#930 NOTICE束縛ready再開なし（`formalBridgeBindingCount = 0`, `formalBindingCount = 0`）。**

## この作業が終わると増える分子

- **対象分子:** **bridge 28辺 凍結 `095ebfc6` 正式依存元・SDK結合 ready直接入力 `0/28 → 28/28`（+28辺）**（内訳: `centralProviderEdges` 20辺 + `selectedSdkEdges` 8辺 = 28辺、12利用枠。`ordinaryTimeseriesSdkSlots` 4枠は `slot-plan.json` 通り別枠記録）
- **正式結合は未主張:** `formalBridgeBindingCount = 0`、`formalBindingCount = 0`。承認・接続レビュー読み戻し・プロバイダ成果物/SDK受領記録・`timeseries` の Policy A 承認は未捏造（`null`, `fabricated = false`）のまま維持。

## 優先順位と非重複確認

1. **① 真ブロッカー技術閉鎖（5/6 → 6/6）:** 残る1件 `HOLD-OWN-01` はオーナー決裁事項（`#844`/`#1069`）であり、無理に閉じず維持。
2. **② NOTICE SPDX実生成 / 最終閉包判定:** `#1078` で集約受領 `6/83 → 83/83` が記録済みかつ `095ebfc6` の新規実行は 0 件（全18件のまま）のため重複させない。
3. **③ 正式結合 0/296 へ向けた非重複 ready直接入力:** `#1071` が未充足として明示した「bridge 28辺の凍結 `095ebfc6` 向け正式依存元・SDK受領結合入力（旧 `#881`/`#889`/`#891` は旧 HEAD `3525b403` 基準、凍結版では `#1062` の1枠診断入力のみ）」を、`095ebfc6` の `provider-sdk-lock.json`（`4967273f64f43fc90bc87e3a76dfac2125b57de5ff7305318de03468d622f66b`）・`effective-recipes.json`（`a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`）・`slot-plan.json`（`bf0adbee37d54c3b7003dc15a52a83e924c83f40174eb878b2c67042cda332fa`）および実測 `095ebfc6` 読み戻し13件から全28辺分直接生成。`#1071`/`#1074`/`#1075`/`#1076`/`#1077`/`#1078`/`#1079`/`#1080` と非重複。

## 28辺一覧

| # | Edge ID | Type | Consumer Ord (296) | Consumer `095ebfc6` Run | Provider `095ebfc6` Run | Policy |
| ---: | --- | --- | ---: | ---: | ---: | --- |
| 1 | `pgfr_analyze|15<-provider:pg_cron|15` | `CENTRAL_PROVIDER_EDGE` | 39 | `51957824136` | `-` | - |
| 2 | `pgfr_analyze|15<-provider:pgfr_record|15` | `CENTRAL_PROVIDER_EDGE` | 39 | `51957824136` | `51963302444` | - |
| 3 | `pgfr_analyze|15<-sdk:15` | `SELECTED_SDK_EDGE` | 39 | `51957824136` | `-` | - |
| 4 | `pgfr_analyze|16<-provider:pg_cron|16` | `CENTRAL_PROVIDER_EDGE` | 38 | `51958221938` | `51957702269` | - |
| 5 | `pgfr_analyze|16<-provider:pgfr_record|16` | `CENTRAL_PROVIDER_EDGE` | 38 | `51958221938` | `51963647734` | - |
| 6 | `pgfr_analyze|16<-sdk:16` | `SELECTED_SDK_EDGE` | 38 | `51958221938` | `-` | - |
| 7 | `pgfr_analyze|17<-provider:pg_cron|17` | `CENTRAL_PROVIDER_EDGE` | 40 | `51958639387` | `-` | - |
| 8 | `pgfr_analyze|17<-provider:pgfr_record|17` | `CENTRAL_PROVIDER_EDGE` | 40 | `51958639387` | `51963933609` | - |
| 9 | `pgfr_analyze|17<-sdk:17` | `SELECTED_SDK_EDGE` | 40 | `51958639387` | `-` | - |
| 10 | `pgfr_analyze|18<-provider:pg_cron|18` | `CENTRAL_PROVIDER_EDGE` | 41 | `51959023025` | `-` | - |
| 11 | `pgfr_analyze|18<-provider:pgfr_record|18` | `CENTRAL_PROVIDER_EDGE` | 41 | `51959023025` | `51964270401` | - |
| 12 | `pgfr_analyze|18<-sdk:18` | `SELECTED_SDK_EDGE` | 41 | `51959023025` | `-` | - |
| 13 | `pgfr_record|15<-provider:pg_cron|15` | `CENTRAL_PROVIDER_EDGE` | 21 | `51963302444` | `-` | - |
| 14 | `pgfr_record|15<-sdk:15` | `SELECTED_SDK_EDGE` | 21 | `51963302444` | `-` | - |
| 15 | `pgfr_record|16<-provider:pg_cron|16` | `CENTRAL_PROVIDER_EDGE` | 20 | `51963647734` | `51957702269` | - |
| 16 | `pgfr_record|16<-sdk:16` | `SELECTED_SDK_EDGE` | 20 | `51963647734` | `-` | - |
| 17 | `pgfr_record|17<-provider:pg_cron|17` | `CENTRAL_PROVIDER_EDGE` | 22 | `51963933609` | `-` | - |
| 18 | `pgfr_record|17<-sdk:17` | `SELECTED_SDK_EDGE` | 22 | `51963933609` | `-` | - |
| 19 | `pgfr_record|18<-provider:pg_cron|18` | `CENTRAL_PROVIDER_EDGE` | 23 | `51964270401` | `-` | - |
| 20 | `pgfr_record|18<-sdk:18` | `SELECTED_SDK_EDGE` | 23 | `51964270401` | `-` | - |
| 21 | `timeseries|15<-provider:pg_cron|15` | `CENTRAL_PROVIDER_EDGE` | 43 | `51959447922` | `-` | Policy A |
| 22 | `timeseries|15<-provider:pg_partman|15` | `CENTRAL_PROVIDER_EDGE` | 43 | `51959447922` | `-` | Policy A |
| 23 | `timeseries|16<-provider:pg_cron|16` | `CENTRAL_PROVIDER_EDGE` | 42 | `51959923429` | `51957702269` | Policy A |
| 24 | `timeseries|16<-provider:pg_partman|16` | `CENTRAL_PROVIDER_EDGE` | 42 | `51959923429` | `-` | Policy A |
| 25 | `timeseries|17<-provider:pg_cron|17` | `CENTRAL_PROVIDER_EDGE` | 44 | `51960279463` | `-` | Policy A |
| 26 | `timeseries|17<-provider:pg_partman|17` | `CENTRAL_PROVIDER_EDGE` | 44 | `51960279463` | `-` | Policy A |
| 27 | `timeseries|18<-provider:pg_cron|18` | `CENTRAL_PROVIDER_EDGE` | 45 | `51960714714` | `-` | Policy A |
| 28 | `timeseries|18<-provider:pg_partman|18` | `CENTRAL_PROVIDER_EDGE` | 45 | `51960714714` | `-` | Policy A |

## オフライン検査

```sh
PYTHONDONTWRITEBYTECODE=1 python3 docs/bridge28-frozen-095ebfc6-formal-binding-direct-input-v1/test_bridge28_frozen_095ebfc6.py
```
