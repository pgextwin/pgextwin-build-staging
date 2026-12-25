# 統合整合監査・承認/供給待ち最終整理（診断専用、正式 NO-GO）

**診断296/296、修正待ち0、正式結合0/296。** この監査は #584–#590 の固定HEAD・Git blobと関連 #576–#583・#577最新行を照合した整合補正記録。すべてドラフト・Run0。元枝の時点付き証跡は変更せず、今後の実務判断にはこの補正記録を併用する。新規workflow/実行/merge/正式収録/公開/署名/改名等の許可を付与しない。私的原本を再取得せず、GitHubの既存公開メタデータとソースのみ照合。過去PRが報告した実バイト検証と今回の読取りを混同しない。

## 1. 実測横断表と選択順

| 対象 | 独立照合結果 | 現在の境界 |
|---|---|---|
| #584 `b7c02ec6` overlay | #583選択55のうち53 path・53 unique・選択blob/サイズ/SHA記録と全件一致、#584実Git tree53/53。残2は #550 RUM/pg_tle patch inputのみ | 53 = 17 manifest +31 local notice/包材 +5 recipe/patch/definition。63拡張全体の完全私的候補・正式treeではない。 |
| #585 `1142e11c` adapter | RUM/pg_tle 2 adapter・10 PG枠の固定原本計画10/10、#586 retained packageと#577実runtime witnessのRun/readback/loaded DLL記録10/10一致。expected 53/12不変、RUM base21 hunks、PG19のみ+35、TLE56 hunks | 10は診断版枠、2はadapter。PRは2文書+8 source files。Windows再実build・正式閉包未実施。 |
| #586 `7d9a818f` comparator | 29一意枠のretained raw package comparison metadata29/29、851 install /1,050 inner observationsの合計一致。テストのretained入出力一致29/29 | **最終新実出力比較0/29**。既retained一致を最終一致に換えない。 |
| #587 `d9b28da6` trusted host | #585にstack。4 source path +3 docs。#584との唯一の同名変更は pg_tle/extension.json。実JSON差分は `/build/toolchain` = kind winflexbison-local/version 2.5.24 の追加のみ | #587のmanifestを#584より後に選ぶ。共有runnerは私的候補への5-anchor移植だけ、public全ファイル置換不可。実host positive intake、SDK・Windows executionまだ。 |
| #588 `adaf92e0` raw custody | #577最新 `4bb7483f` と #589 の #455 report と一致。360=359保全・1不要未取得・0保全HOLD | 既raw7失敗件は別枠、取得しない。#455 loaded DLL未証明。 |
| #589 `32413a48` evidence | #586→#589 HTTP4歴史receipt共通全field一致、retained供給ID/outer/inner/roster/installed DLL 4/4一致。roaring5同provider/outer/inner/roster/installed DLL 5/5。#587時点の同じroaring lockとも一致 | HTTP元ZIP0/4現取得、旧報告を現物としない。roaring actual final loaded DLL0/5、package join0/5。 |
| #590 `f8628c82` dependency | #583 retainedBridgeLock全JSON一致、#578→#590 28 edge集合28/28・重複0。#586と共通の四つのpg_partman provider原本ID/outer/inner/rosterも4/4同一 | 20中央辺は旧元物、8 SDK辺は選択member pin/過去実観測のみ。現SDK原本0/4、final runtime binding0/28。 |

同名path衝突は実ファイル一覧の一件だけ。53＋8＋4−1＝**64 distinct source path candidates**（two input-only patch filesは#585の8件に含む）。#586, #589, #590の3比較/回収scriptとdoc templatesは診断補助で、実install packへの追加ではない。私的統合候補の他の全ローカル変更について、今回の公開tree比較で不変を推定しない。#587 shared runnerの上書きが private `DEPENDENCY_RUNTIME_HOLD` や既存隔離を消すことは不可。個別overlayだけ選び直し、実候補全体成立後にmanifest/recipe/順序付きpatch・helper・toolchain/SDK・provider closureを再固定する。

### 数の重複防止

- G=29、N=83、B=12 consumer slots、G∩N=18、G only=11、N only=65、B only=12 → 優先106一意＋残190＝296。G29,N83,dependency edge28を枠へ加算しない。#583の85 install declaration比較は17 manifestの全版（hint PG15/16の不変版を含む）、N83とは別。NOTICE source closure #581 83/83、31 local paths +2 upstream README exact source member、旧包材観測55件、最終ZIP/NOTICE/権利は未結合。
- G29=RUM5、pg_tle5、pg_partman5、roaring5、HTTP5、hint3、bigm PG15 1。#580の残14は旧比較targetの当時状態で、#581/#586のretained targetsは29/29。**最終実出力, final effective recipe は依然0**。pg_partmanの337,874B SQL5版同一はSQL生成順のためだけの再診断不要条件であり最終全ZIP一致ではない。final-tenのruntime実績を再取得しない。pg_bigm共通.defのPG16–19波及とroaring変更に伴うpgfaceting5版は条件付き比較/依存影響、Gの29へ無条件に追加しない。
- B12=pgfr_record4、pgfr_analyze4、timeseries4。各PGでpg_cron→record→analyze及びcron+partman→timeseries、中央provider edges20・12原本、SDK selected edgelist8（pg_stat_statements/libpq）。timeseries own普通SDK identity4は追加selected edgesではない。旧12原本・464 install hashes、20/20旧provider edge metadata実照合済みだが、SDK4 raw archives/59 expected memberの今回完全元物0/4、final provider edges0/20、final stage/loaded consumer bindings0/28。HypoPG→index_advisor と roaring→pgfaceting の同版伝播もこの12 consumer限定集合外の別実依存として判断する。SDKの試験用/配布用区別を守る。
- 保全360は特定期限cohort、診断296とは別。#577の40独立保全＋319追加Muse private custody報告=359。#588 #455の3/3 raw-absent receipt +真正票671B rehash MATCHはMuse実報告で確定。#460旧successは#575 final canary+#564供給採用のためowner確認済不要・未取得・自然失効（削除しない）。元票も旧供給も公開しない。初期の失敗7件はこの成功360とは別で未取得HOLDのまま。

## 2. 明確な矛盾/時点超過の補正

1. **Q3C 誤った承認前提。** #582 の機械 `design-spec.json` が `ownerDecision.decision=APPROVED_FOR_INCLUSION_UNDER_GPL_TERMS`、decidedBy=owner と記すが、本監査時点の明示owner承認を確認できない。#579「先行必須1問（q3c2.0.6の5枠）」は未決定を正とする。#582は一次資料の既報測定・対応ソース配布の条件付き設計と読み、承認記録には使わない。GPL条件/対応ソースを明示承認後、6 control実装・実生成物と実対応ソースの対応、全NOTICE・ZIP・feed検収を別に行う。診断数・正式0は不変。
2. **raw HOLDの古い前提。** #586末尾「two raw-held receipts」、#587「PG15 raw-held」は当時の事実。現在 #588 + Muse 17:07確認 + #577最新で359+1不要確定。禁止は継続する（新raw GETゼロ）。#455 old installed DLL SHA `162224d49fa7b33b6dd7e6a515495c3843995f687ed8a461e0689cc5b9315af2` と実ロードDLL witnessは別。#589は同じbackendのowned PID/creation ticks/identity/actual module before+after、固定3/3範囲・normal stop/cleanupの準備のみ。正式同一package結合も未達。
3. **HTTP replacement is not recovery.** #586 旧4は exact API404、#589 の選定私的workspace 0/4、別のMuse vault存在不明。historical prior 594/594総独立検収（テスト回数と混同しない）・旧DLL SHAは保存。古いZIPは元whole SHA＋sole readback size/hash/CRC一致が必須、抽出readbackだけなら EXACT READBACK ONLY と区別。別保管先で原本発見を優先、PG15/17/18の旧真正票実ファイル再hashを依頼、PG19既往MATCH。永久欠落なら最終実packageと同時に最小bounded local同版新receipt、別新ref/HEAD・真正票・attempt1・fresh approval、旧ID/SHAは変更しない。供給なしに具体workflowを起動可能とすることは不可。
4. **WinFlex local intake は全拡張に自動適用されない。** #587 `scripts/invoke-central-build.ps1:100–111` は申告されたpg_tle限定。#584 `extensions/pg_hint_plan/adapter.ps1` lines53–75/61はPG17–19で公式 WinFlex ZIPを直接 Invoke-WebRequest、同110–143/132はPG15/16で固定PostgreSQL sourceを直接GET。#587のWinFlex pathを与えたからhintが実行可能とはいえない。対応版の信頼hostへのexact supply / 個別許可済み正規取得とverified local intakeを明示接続するまで、当該5版のその経路を起動しない（Gは17–19のみ）。元pinや版範囲を緩めない。
5. **HTTPのbuild依存GETと診断外部通信は別。** #584 `extensions/http/adapter.ps1:58–99` は `curl-8.24.0.tar.gz` を公式固定asset URLから直接GET（line79、SHA pin 879678355aba249bff88332d297dae28c606dbd435720faa52d166c2abf15ef4/ COPYING SHA 82f2f4427d6545ee5aaac4f0b80428da6cc8ba41c2cf5da3a03680ec327b9681）。全5版のactual source delivery方法・検証・receiptを信頼hostに限定して接続するまでfinal build HOLD。Schannel-only static CMake flags/SDK/member identityを守る。外部TLS/URL/上流full suiteを追加したり隔離を弱めない。
6. **ライセンス差分を旧ラベルだけで閉じない。** #579の既公開plpgsql_check MITの運用既定は#576のLICENSE/metadata/SPDX不整合のリスクを消さない。同一source/正規LICENSEの現物同一性と正規NOTICE/metadata照合を実務化し、実質的な権利矛盾が残る場合は当該5枠だけownerへ。既診断・source準備は止めない。

## 3. 今後のオーナー判断票（実務で閉じられる項目と区別）

| 何を決めるか | 選択肢 | 推奨 | 決めないと止まる範囲 |
|---|---|---|---|
| Q3C 2.0.6 GPL条件の中央配布可否・対応ソース方式（明示承認未確認） | 中央採用+対応ソース同梱案A／別方式を実務法的確認／中央採用を保留 | #582案A 技術候補、ownerの権利判断後。正式判断を先取りしない | Q3C正式5枠、最終対応ソース包材。診断は合格のまま |
| plpgsql_check 正式ライセンス／表示（現物不一致時のみ判断） | 既定MIT維持+原本一致/注記／著作権者・正規資料確認／正式保留 | 実務者がsource pin・LICENSE・PACKAGE-INFO・SPDX比較で先に閉じる。不明なら個別判断 | 未解消5正式枠のみ。既診断と関連しない |
| 最終正式結合・範囲注記・署名feed/repo切替 | 全実証成立後一括採用／不足枠分離／延期 | #579の既定注記・routeを継承、最終実物hash確認のうえ明示承認。個々の曖昧なvendor semantic gateは増やさない | 正式0/296維持。公開・署名・release/merge/改名/visibilityは別確認が必要 |
| 外部HTTP/TLS、ODBC DSN、実PgBouncerやその他範囲拡張（任意） | 局所fixture/限定診断維持／別承認の実fixtureで拡張 | 現行維持。新規質問・試験を増やさない | 拡張のみ。既定診断と実務作業は継続 |
| 失敗raw7件の別目的保存（任意） | 未取得維持／必要性・権利確認後の私的保持 | 現時点不要、取得しない | forensicのみ、成功枠の正式候補証跡は妨げない |

#579の17拡張76枠の切り分けは保持：先行Q3C1/5、実務既定12/55（旧注記8、plpgsql_check、局所scope3）、最終一括4/16（RUM/TLE10、pg_bulkload1、pgtt5）。権利不明を既公開ラベルで無条件閉鎖しない。新たなcoveragesは求めず、timeseries 1/3 policy A、TimescaleDB Apache-only PG16–18、pg_wait_sampling独自Windowsポート、pg_textsearch87/88未実施binary_io、system_stats Windows alternate、pg_show_plans provider PG15–18 external/PG19 central、h3非PostGIS、anon局所mask、pg_bulkload PG18 DIRECT、pgtt role/grants/drop除外、RUM/TLEの限定機能と正確な版別範囲を引き継ぐ。これらは既定policyに従う実務表示、拡張・権利・正式判断のみownerへ。

## 4. 供給待ちと実務で閉じる順

- **WinFlexホスト原本:** Muse private archive 1,042,625 B SHA `39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505` / root win_flex.exe 569,344 B SHA `d370f1880fd7606325aefdf1bc10a0023187d63eb70455630550b609ff06cc46` 実rehash報告済。信頼Windows host・read-only regular exact file pathへの許可済みprivate transfer、#587 positive verifierの実結果、中央launcherの明示input wiringと既隔離/cleanupは未確認。Linux VMで成功を偽らない。hintの別経路は上記4。HTTP curl入力の正規ホスト供給も上記5。
- **SDK4実原本:** #590 selected provider/member comparison用PG15.20/16.16/17.12/18.7-4 exact four archive filenames, bytes, SHA, selected member counts14/14/15/16は companion JSONに固定。許可済み実元物 whole size/SHA/entry roster・59 member再hashが必要。PG19など他builder SDKの真正元物/実バージョンpinは対象版に応じ別途、0/4を全5 majorと混同しない。保全済み8 receipts/118 observationsは歴史証拠。
- **実候補生成/比較:** 信頼hostでprivate candidateの必要64 source paths選択、#587 runner5-anchor適用と旧依存HOLD維持、実パッチ順/生成器/notice/全provider/SDK/発行元/版を固定。29 prior package comparison＋N/bridge consumersの比較を重複なく行う。final output identity, actual provider/SDK flows, install roster, same-backend observed witness, per-run fresh genuine approvalsまで未証明。実build/CI順序は別担当のdispatch準備PRで管理。ここからworkflowを生成しない。
- **HTTP旧4:** #589固定 locatorを権限のある別private vault/旧VM保存先/backupで実行し、ZIPの正確元SHA・receipt・元票一致を確認、失効Artifactは404なので無断回収、旧Run再実行、再構築ZIPへの旧identity付与不可。exact detached readbackと原ZIPを区分。必要なら新しい最終same-package local witnessに限定する。
- **roaring:** #455 raw custody/真票解消済、最終実ロード module witness未証明。#589 templateは source/fixture40/40報告、実行未済。最終same-PG ZIP/SDK/roster source/recipe/provider/acceptance join後に同一backend実ロード証拠、異なるmemberならその版の固定3/3＋witnessのみ。pgfacetingへの同版波及を判定。旧raw capture再取得しない。
- **採用原簿:** #577 296候補行は既知、旧診断完了のowner運用数と、行単位exact accepted source/receipt/approval/actual loaded/SDK/recipe matchは別。270 candidate metadata、8 historical independent report、18 artifact index not in snapshotの記録は旧snapshot分類。保全359は原簿/正式結合完了を意味しない。実レコードを私的custodianで補完し、同一byte/範囲に再Run不要、欠落又は変化対象のみ最小条件を決める。

**判定:** source/metadata照合は成立。上記矛盾と不足をこの補正記録で明示し、元ドラフトはそのまま、正式 NO-GO、CI不要。公開ドキュメントへ原本ZIP・raw・private approval JSON・binary・個人保管パスを含めない。
