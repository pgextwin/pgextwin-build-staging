# 固定候補 296 枠・正式結合の単一枠実行順序票（手動確認用）

**Draft only / DO NOT MERGE / NO DISPATCH / NO FORMAL INCLUSION / NO SIGN / NO PUBLISH / NO REPO OPERATION / NO OUTREACH / NO #930 RESTART.** 候補HEADを変更しない。

Museによるオーナー承認の報告（2026-12-27 00:46 JST「正式結合へ進めてよい」）を、正式結合への進行承認 **1/1** として扱う。個別の真正票、外部取得許可、clean新実IDの取得、公開・署名・マージ等の操作別権限を補ったことにはならない。本票自体は承認を発行せず、実行しない。

候補 `095ebfc6f48b97d6163b190e1e4e95f8feb2608f`、実private index root `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`、slot-plan SHA `bf0adbee37d54c3b7003dc15a52a83e924c83f40174eb878b2c67042cda332fa`。#1074 のroster SHA に対し #592 の実296行を順序付きで再計算し一致。#1068／#1075／#1076／#1079 の全296入力行とslot/ref/commitを1対1結合（重複0、欠落0）。[実行順序票 CSV](execution-order-296.csv) は対象・作業順・元通番・入力PR/HEAD/行参照・予定scope・条件・既実績を1行1枠で指定する。私的封筒・真正票・原ZIP本体は置かない。

## 1. 作業順と分母の重複除外

| 順序票行 | カバーする実枠 | 入力元 | 状態 |
|---|---|---|---|
| 1–45 | #592 固定優先45（22 NOTICE枠を含む） | #1068 22 + #1079 23 | 既Run照合優先。12枠はprovider結合が条件。 |
| 46–225 | 通常非NOTICE180 | #1076 + #1077 | **凍結selector 0/180。全て実dispatch HOLD**（旧#923/#925等の配線草案は適用済みではない） |
| 226–286 | NOTICE残61 | #1068 | 頭が異なる旧#930バッチは使用禁止。既Run/元ZIPを先に照合。 |
| 287–291 | plpgsql_check 5 | #1075 | 固定tool wheel、同出力runtime、正式testedVersion必要 |
| 292–296 | Q3C 5 | #1079 | 同ビルド対応ソースZIP、Q3C control、DLL・実install結合が必要 |

実順序は **45+180+61+5+5=296**。元の #592 の優先45内順序と、各後続群内の元通番順を保持する。NOTICE全83＝優先内22＋残61で、追加83件でも別のdispatch波でもない。#893は旧3525b403の116作業/100実枠（16 shared）であり、今回の固定順を上書きしない。#824旧waveも再開しない。HOLDは結果欄で記録し、#592既方針どおり実依存がない独立枠はMuseの明示判断の下で次へ進める。依存順序を飛ばさず、同時実行は常に最大1枠。

公開パック上の入力準備296/296。#1074実offline frame104/296（33 priority+61 notice+5 plpgsql+5 Q3C）、12 provider条件、180 frozen route欠落。本票によりselector実装・候補差替は行わない。#1077のPL/Lua PG16 adapter pin mismatchも維持する。古い妥当な配線草案や今回の静的 ready 行で現在の実routeを仮装しない。

## 2. 実行モード訂正・既完了証跡利用

#1079の8 `BRIDGE_WITNESS` 行は `dispatchTarget.mode=bridge_witness` と記録されるが、#1033/#1079同一Git blob `b21d1e412b2610c6b955525b10fd0386bb34e233`、実workflow raw SHA `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a` の選択肢は **build_compare / runtime_witnessのみ**。#965にも同じ8枠の scope と `runtime_witness` があるため、本票の `workflow_mode_if_admitted` は runtime_witness とする。内部planKindは維持する。mode文字列を修正しただけで権限・真正入力・正式判定を補ったことにはならない。

既 #1072 の6診断Run（pg_cron|16、orafce PG15–19）は各artifact IDもCSVに保持した。pgfr_analyze4＋timeseries4はMuse確認済み診断witness（8個の実Run番号は当レーン未供給）、pgfr_record4の別runtime Run番号はCSVで参照する。合計18完了操作を再dispatchしない。未改変#662 strictレビュー0/28とdiagnostic bridge28/28を区別し、既成証跡の真の結合を先行する。recordの新旧producer packageとruntimeを取り違えない。#1078のcomponent報告83/83も未結合77の同Run原本・recipeを代替しない。

1枠で追加のRuntime/SDK/NOTICE/Q3C等の検証が必要な場合は、元のslotを保持した条件付き別処理として記録する（別の真正票・exact mode/scope）。既runtimeを再実行しない。実CI回数は296件と一致しない。

## 3. Muse側に必要な単一枠引継ぎ

CSVの `input_pr`, `input_head`, `input_record` から既入力そのものを読む。#1068のJSON pointer (/slots/N) は0-based、JSONLのline Nは1-based。根拠のファイル・Git blob・raw SHAは [manifest.json](manifest.json) に固定した。公開全ファイルの転記ではなく参照閉じとした。

- `frozen_recipe_sha256` は #1072 実readback、各入力PRのoperator-verified pin、#1033期待projectionを区別する。空欄は #1068 の既local generator により真正 private index から解決する（推測禁止）。
- 実remoteHEAD・scope・source/manifest/recipe・当該 workflowを再照合。真正live-preflight、queue 0、今回のslot/modeの実過去状態、attempt1、鮮度 -60..900 秒、同一PG SDK原receipt・PGPORT/isolation・source/notice・必要tool/依存原本、安全なcleanup、真正独立枠別票を既入口で照合する。前回run数を0に置き換えない。
- `allow_pinned_get` は真正にその限定取得が許可された場合だけ true。userの「正式結合へ進めてよい」は全GET・追加素材の許可ではない。一般180は凍結route未適用のため、現在のworkflowにslotを指定して強行しない。必要な別routeの採用は別確認。
- 実conditional routeが存在し真に素材不足の場合だけ既 frame/pack/capsule を生成する。private envelopeとsdk_preflightは原本からMuseが作る。この資料は値を出さない。原本を公開staging・ログへ保存しない。

実行キー（Muse手動・許可後、**現在実行しない**）:

```
workflow: single-slot-final.yml
ref: candidate/final-296-v1
expected_commit: 095ebfc6f48b97d6163b190e1e4e95f8feb2608f
slot: <CSV slot>
mode: <CSV workflow_mode_if_admitted>
allow_pinned_get: <actual explicitly approved value>
sdk_preflight: <actual freshly issued capsule>
private_input_envelope: <actual private original envelope>
```

Museのみが実slotを起動し、Run番号・attempt・conclusion・HEAD/recipe・実artifact locator/size/SHA・readback status・cleanup・実元票/receiptの適切な照合結果を返す。dotはoriginal member/SDK/NOTICE/package・runtime等の既チェックを照合してdraftで判定結果を返す。実行主体の権限やrunner条件を変えない。

## 4. 失敗・不足切り分けと再投入条件（既契約の適用）

| 観測 | 次の行動 |
|---|---|
| selector未実装・旧pin/HEAD/recipe不一致 | 起動中止。真正route採用または正規pin確認を別指示待ち。#930旧入力を流用しない。 |
| same-head既Runあり、attempt・queue・fresh approval不適合 | 既成果を保全してレビュー、同モード再起動しない。古い票で再投入、attempt2化、鮮度の偽装なし。 |
| SDK・source・tool原本の実bytes/receipt不一致 | 前段HOLD。正規元原本・限定取得・真正票を修正する権限がない限り止める。代用/PATH/無許可GETなし。 |
| build/adapter/compile失敗 | 失敗stage・bounded readback・actual artifactを保存、既契約の実再現修正のみ。勝手に新HEAD・CIを作らない。 |
| producer/consumer・actual SDK member・cleanup/runtime不一致 | 該当依存先だけHOLD、原本とgenuine ticketによる正規#622/#662等の結合を求める。旧artifactや別PG流用なし。 |
| ZIP/package/NOTICE/SPDX/metadata・ライセンス不一致 | 該当枠HOLD、#664等の未改変判定を使用。改変ZIP・古いreadback・仮署名へ置換しない。 |
| clean実ID、正式asset ID・hash/size/provenance/metadata・操作別権限未確定 | 正式分子HOLD。新リポ作成、署名、公開、マージ、切替を別確認なしに実施しない。 |

## 5. 正式結合の分子を増やす唯一の単位

**1 unique canonical slotにつき1回**。実承認範囲にあり、正しい正式producer/recipe/原receipt・実出力・必要なruntime/bridge/NOTICE/ライセンス・メタデータ・既G5/G6用の新実ID・formal Asset ID/hash/size/SBOM/provenance/packagingRevision 等を正規に照合・採用した実枠だけを1にする。既 #596/#615/#1071 の条件を変更しない。正式取り込みと公開・署名の権限は分ける。clean実ID2件未取得かつ関連実操作禁止のため、本票は正式0/296を動かさない。署名や公開を先取りせず、対象別に正式判定を発行する。

ready、合成frame、成功Run、unsigned ZIP、NOTICE集約component、bridge 1辺、同一枠のfollowup、owner進行承認を正式分子に足さない。必要な素材が不足なら0維持。

**今回の実増分：新しい296固有枠の統合実行順序票 0/296 → 296/296（準備）**。既ready296/296 → 296/296、正式0/296 → 0/296、正式NOTICE0/83・strict local-only bridge0/28。静的実照合 21/21 PASS（元slot/order/source/ref/commit 296、PR群の排他、roster/plan/workflow SHA、既Run18、8 mode変換、20 provider+8 SDK辺、180 route HOLD、正式0）。新validator・hardening・正式操作・private原本の取得なし。
