# clean Build/Catalog 2件・最終owner intentの準備切り分け（NO-GO）

**診断296/296・修正待ち0・正式結合0/296。** #597の既存本番ID・配布基準・owner決裁票と#596 source dry-runを引き継ぎ、今回の要求に沿ってclean 2件と最後のowner一括確認1件を個別の実数で固定する。既存の実務前提を増やさず、正式repo作成、改名、Public化/非公開化、削除、正式収録、公開、署名、merge、dispatch、課金・外部連絡は実行しない。

## 1. 件数の切り分け

| 対象 | 供給に依存しない既存準備 | 今回新たな実務閉鎖 | 残作業 |
|---|---:|---:|---|
| clean Build / Catalog ID役割・既存旧ID・source/route境界 | 2/2 | 0/2（既存#597に足る） | **実新ID 0/2、2件とも未成立** |
| ユーザー申告の「ゲート4件」 | 固有名を一意に同定できた数0/4 | 0/4（未定義のため判定不可） | **未特定（件数のみ）4**。実pass判定・再分類なし |
| 最終正式操作のowner確認票 | 1/1（#597） | 0/1（今回現況の追補） | **実承認0/1、最後の一括判断1件HOLD** |

今回のMuse追補により「ゲート4件」はMuse側にも固有名称・参照PRなし。既存の定義から一意に対応を特定できなかった。したがって4件をG0〜G6や過去12公開ゲートから任意に選ばず、新ゲート名・合否条件・実合格数を捏造しない。4は報告件数のみで、定義照会のために他の実務準備を止めない。未知4を既存7や12に足し算しない。

## 2. clean 2件の実read-only照合

今回 #597 基準を再取得。旧public repo5/5（数値ID・visibility・archive状態・default branch・HEAD）一致。旧公開repo **build/cat** は今も下記名を使用中で、新clean repoではない。

| 正式候補の役割・既存名 | 現在の旧ID・HEAD | 旧系保全予定名 | 実新ID |
|---|---|---|---|
| 新clean Build / pgextwin/build | 1405931353 / `a58cd085a5cce82def87c232a51aadd900b5d687` | build-dev（lookup 404、空き名と断定不可） | 未確定 |
| 新clean Catalog / pgextwin/catalog | 1405939279 / `69cebbe314d2f0ae44406d215c6184c30ded020b` | catalog-dev（lookup 404、同） | 未確定 |

公開build-staging ID1504524330、.github ID1405881132、site ID1496445857は変化なし。private staging3名と旧保全予定名2つ（5件）のread-only API 404は見える権限で解決できない事実だけ。不存在・名前予約可・新repo成立とはしない。staging実験履歴のpromoteや既存旧ID再利用なし、既存private local-auth系には触れない。

- 旧latest Build（pg_statviz/v1.3-windows.1）・Catalog feed・CLI 0.8.2 release metadata 3/3、exact tag commit3/3、critical asset metadata **28/28**（Build21、feed2、CLI5）も #597 時点と一致。旧公開repo source pin/producer/site/profile 5/5 blob一致。元 #597 の1,073旧metadata rows 全体を再取得したとはしない。旧公開バイナリ・signature・feed本文取得、暗号検証、実rollback証拠は0。3 releaseともimmutable=false。旧proofを新署名・新IDやactual recoveryの代用にしない。
- 新clean Buildは63/296のactual承認済source snapshotと実final artifactの所有repo。新clean Catalogはregistry-v1一意正本、固定feed/CLI1.0/schema/site/profileの所有repo。新ID、repo/ref/head、actual source/effective recipe、正式output/bundleの値は未確定。既存live公開名/redirectが新IDの正当性を証明することはない。
- ID再結合で前提となる旧コードを再確認：Catalog `ReleasePins.cs` は旧Build 1405931353 を固定、`SignedPublicCatalogFeed.cs`／`cli-signed-catalog-feed.yml` は旧Catalog 1405939279・旧v4署名feed。旧root/site/profile routesも現blob一致。actual新ID・新root/signature/workflow/registry-v1/fixed feed/NativeAOT CLIの値が提供されるまで数値や署名pinを仮設定・緩和しない。公開旧consumerが異IDへ自動信頼拡張することを仮定しない。

ここまでのclean 2件の**役割/旧識別/配布境界**は供給不要で準備済み。今必要なのはactual承認後の正規新repo作成とlive new numeric ID/clean tree/readback、旧名前・保全実態の正式確認、新actual source/output/署名・公開とrollback証拠。旧公開名やarchive先へ実操作は不可。新clean repoを実際に作成したとの報告ではない。

## 3. 定義済み既存ゲート（参照のみ、4件に該当すると主張しない）

#596 HEAD `41f8fa8f7f59ef0fd7c91bcab1db856abeb7c3be` は明示的に下記7観点を持つ。最新の既存証跡を示すだけで、新たなgateを追加したり未知4の名前を割り振ったりしない。

| #596既存名称 | 後続既存証跡と現在の境界 |
|---|---|
| G0 保存・採用証拠の固定 | #577 ターゲット保存359＋旧不要1、raw7未取得分離、正式採用の具体行結合は実物までHOLD |
| G1 実source候補 | #596 67 path in-memory dry-run／2368/2368、#599 metadata、#600/#602 Q3C設計。actual private最終tree/recipe未確定 |
| G2 実供給・単一枠生成 | #592/#595/#598/#603 供給非依存準備完了、host0/9・actual priority0/45、新standard private execution route未成立 |
| G3 実出力同一性 | #586/#589/#590/#603, actual generation0/29・actual edge0/28・roaring actual witness0/5、HTTP旧原本4の回復又は新同版証拠HOLD |
| G4 LICENSE/NOTICE包材 | #601 source83/83完了・final ZIP0/83、#599 plpgsql_check prep5/5・final0/5、#602 Q3C5版 actual0・standard route control1 HOLD、GPL採用・対応source同梱方針済 |
| G5 四候補投影 | 実新clean IDs0/2、新actual final asset・registry/feed/CLI/site/profile projection 0。#597旧identityと今回fresh readbackは準備のみ |
| G6 最終承認・署名・公開 | #597 最後のowner 1件、実承認0、正式0/296。既承認方針、旧署名・診断・draftを現在の正式権限と混同しない |

旧過去の12公開ゲート記録もあるが、未特定4とは対応未確認。同一分母扱いしない。実HOLDを勝手に減らさない。

## 4. オーナー最終一括確認票 1件

#597 の決裁選択肢・原則をそのまま使用し、現在の evidence を追補。正式前に判断する対象は**新clean repoへ正式に切り替える対象・操作範囲**の一件。今は実情報が揃うまで回答/操作を要求しない。Q3C GPL条件採用・対応source同梱方針は承認済みなので再決裁化しない。

| 選択肢 | 意味・推奨 |
|---|---|
| A 全成立枠を一括切替 | 全実証・新ID・署名・実配布・旧保全が成立した範囲に限る推奨（全296で成立なら全296） |
| B 立証済み範囲で限定切替 | 不足枠や機能を明示保留し、正式row set / route / projection を再照合。未立証を正式計上しない |
| C 延期 | 現在の推奨状態。旧公開を維持し可逆な準備だけ継続 |

正式意思確認packetのactual欄は未確定（JSONでnullを維持）：新Build/Catalog exact name/ID/ref/visibility/clean source/treeと旧系保全先、具体的承認対象操作（作成／改名／visibility等）、採用枠・asset ID/hash/size・範囲注記・LICENSE/NOTICE/対応source・SBOM/recipe/SDK/依存/真正票、署名root/workflow/epoch・feed/CLI1.0/site/profile実証、実旧byte・署名検証済rollback tuple、承認された操作者と操作範囲。名前が空きと推測してrepoを作らない。actual new IDは別途明示許可のある正規操作の後にのみ読戻せる。所有者の以前の新clean ID方針は作成/改名を今実施する権限ではない。削除・課金・外部連絡を選択肢から暗黙承認しない。現時点の禁止操作はすべて維持。

## 5. 次工程

このPRでは既存clean 2件のread-only preparationの十分性とowner intentを現在の実情報で固定し、固有名称の不明な4件はcount-onlyとして凍結した。未知4のために実務を止めないし、新たな実ゲートを作らない。次の供給到着時実行順序票は別担当 #604 HEAD `4b7016df3dc8274ad779425135d24dadc6cbb1ef`（既存 #592/#598 を統合した別票）。重複実施しない。actual formal repo/署名/正式供給はすべて待ちのまま、既知の実物・正式権限が揃ったあとだけ切替判断を提示する。

個別追加の供給依存準備はなし。参照不明4件はMuse追補で既知の未特定状態とし、追加返事待ちを作らない。実repo ID2・最終承認1および既知本番実証は未確定であり、正式0/296を維持する。dispatch不要・禁止。
