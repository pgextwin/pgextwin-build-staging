# 前正式化 実務同一性閉鎖 checkpoint — #578 の実物比較

**診断296/296・失敗修正待ち0・正式結合0/296維持。メタデータのみ・CI不要。**
[#578](https://github.com/pgextwin/pgextwin-build-staging/pull/578) HEAD `e72800e6cb56478c7d64fad375fda1aa3e14149e` の106重点／296一意枠について、既存の私的退避原本を再hashした実物と、#576/#577 の固定メタデータ、#530 の固定public blob、実運用の同PG候補の正確なpublic pinだけを比較した。**正式新recipeのビルドや正式な採録は行っていない**。原本ZIP、DLL、SQL、原readback、承認JSON、rawログ、notice本文の転載なし。既存PRやprivate候補のソースを変更していない。

## 実際に閉じた部分（retained evidence sub-closure）

### G29のうち15枠 — 既診断の比較ターゲットを実物で確定

| 対象 | 既存実原本からの比較結果 |
|---|---|
| RUM 5版 | 5 build-only新供給zip・5実canary readbackのCRC/一意内部メンバー・zip/SPDX/SHA256SUMS・exact source/sdk・build/runtime HEAD/Run・所有backendロードDLLを再hash照合。6 install member×5＝30、全55 inner memberがbuild receiptに一致、stage/install before/after/afterCanary一致。固定35/35＋51/51を保つ。 |
| pg_tle 5版 | build-only供給と別build receipt、5実canaryを同様に実readbackへ結合。17 install member×5＝85、全135 inner member一致。stage/install before/after一致。exact source tar、同版SDK、生成scanner実SHA、C11全版。固定10/10＋実認証worker lifecycleを保つ。 |
| 10版計 | **290/290 checks**。実内包115 install membersと、#577 canonical full rosterおよびSQL/control roster **10/10 + 10/10**一致。RUM固定原本のcontrol+4 SQL×5=25、pg_tle upstreamの15 SQL×5=75は同一原本bytes。pg_tle controlはbuildOutput（直接tarの同名ファイルではない）なので、実供給/診断bytes比較に限定。現旧候補manifestのinstall target一覧は実115メンバーと一致するが、最終adapter/patchをまだ結合していない。 |
| pg_partman 5版 | 既存29原本pack内のsame-major供給5 ZIPから各104 install members、計520のSHA算出。#577にある全55 receiptのcanonical full rosterと55/55一致。手元にある31 raw readback（PG16 7件/PG17 12件/PG18 12件）もactual stage map/outer/inner/direct receipt SHAまで31/31一致。PG15/19は既存索引digest照合であり、raw新読取とは言わない。固定sourceから各control＋101 upgrade SQL＝102×5=510/510一致、生成SQL338kBの既証明337874B同SHA、LICENSEも固定source/旧候補/供給で一致。**40/40 checks**。 |

`retained-final-ten-runtime-identity.csv` と `retained-partman-identity.csv` が最終候補と比較する具体ターゲット。canonical install digestは #577 と同じ、相対path→[実bytes, SHA-256]の辞書をキー順、compact JSON UTF-8としたSHA-256。各runtime rowには採用済み供給・実canary exact PR/HEAD/Run、原本ZIP/inner/readback/実ロードDLL/SDK/生成物のdigestを結合。診断包材のouter SHAを正式ZIPのSHAに代用しない。

**G29の比較優先残14枠**はroaringbitmap5、HTTP5、pg_hint_plan PG17–19の3、pg_bigm PG15の1。15枠のretained identity確定は、最終候補から生成した同一bytesがすでに存在するという意味ではない。最終RUM/pg_tleの#550厳密patchと版別compiler/SDK、pg_partman最終BGW・依存・install membersをこの実基準に結合する。対象別出力比較で一致すれば既診断を再利用し、変化した版だけMuseが必要時に個別dispatchする。期待値変更なし。

### NOTICE83 — 実候補素材のpinと不足箇所を確定

`notice-input-selection.csv` は #530 exact HEAD `6298df359dd2bb5db5a2e98281f2aca75064bccb` の33 distinct追加/置換source path（延べ版別参照163）。既存旧候補では新追加文書31が未結合。

- 31 repository fileを直にbase64取得→raw bytesからGit blob SHA-1とSHA-256を機械算出、**31/31 exact Git blob**。明示された manifest SHA **21/21 MATCH**、未明記10ファイルは観測SHA/bytes/固定blobを追加候補pinとして一覧化（本draftはmanifest非変更）。今回の差分対象のファイルが全て実blobで取得できた枠は73/83、そのうち追加全ファイルの既存明示pinがあるのは40枠。83全体の法的再配布許可や正式ZIP完成を意味しない。
- 残2 path（10枠）は同一固定upstreamからのREADME移動で実source member未materialized：2ndQuadrant/pglogical REL2_4_8 commit `9a0e182745885ad0152ea387988c95a483396a81` の `docs/README.md`、pgmq/pgmq v1.13.2 commit `51468f6ba2afeb4a4a9a67e9a532f37b590a0929` の `pgmq-extension/README.md`（optional宣言）。既存原本から実path/member digestの供給が必要、勝手な新GET/README再生成はしない。
- `retained-notice-package-witnesses.csv` の **32/32**：#530のpg_tle新追加4 notice×5版＝20、pg_cron新追加3 notice×4版＝12は、実保全供給のinner package member raw bytes SHAと完全一致。旧候補への差分選択時に同じ実内容を再利用できる。pg_cron PG19は本checkpointで実package確認なし。それ以外は公開選択blob自体の実bytesのみ確認済み。

今後の元source/rights/notice origin関係の確認、未pin10の最終input pin結合、最終ZIPで全member SHA比較が必要。NOTICE-onlyの変更をruntime変更に数えず、実DLL/SQL/CLI/依存まで同値ならruntimeの再診断不要。特別権利判断はQ3C/plpgsql_checkのままで変更しない。

### Bridge12 — 同版候補の具体依存pinと実provider bytes結合

`bridge-central-edge-comparison.csv` には、受け入れ候補のexact public PR HEADの `pin.json` を20個読戻し、消費側／提供側の **20/20中央依存辺**でartifact ID/size/outer SHA、inner名、SDK SHA、全install map、全inner manifestが一致したメタデータを保持。pgfr_record4とpgfr_analyze4は同版のpg_cronを、analyze4はpgfr_recordも、timeseries4 (policy A #524–527)は同版pg_cron＋pg_partmanを固定。これはactual production bridge実行ではない。

`bridge-provider-byte-evidence.csv` は保全原本で **8/8 unique provider originals** (cron4＋partman4)のouter size/SHA、CRC、一意inner全メンバー実SHAを再照合。20中央edgeのうち16/20では当該provider実原本そのものが一致した。これらを最終依存比較基準に使える。
- 残4辺のpgfr_record provider original（PG15 artifact17409826256、PG16 17409971864、PG17 17409793013、PG18 17410111300）は、両側のexact pin一致済みだが当該原本ZIP実体がこの作業環境で未確認。既存私的保全原本を供給すればreadback・実inner全memberを確認可能。期限/保全有無は別台帳で確認し、無断取得しない。
- `bridge-sdk-edge-pins.csv` のpg_stat_statements SDK8辺はPG15–18でsame SDK exact SHA/required fileを結合、analyze PG15/16/17/18版別14/14/15/16 member pinも既存branchから読み戻し済み。SDK原本自体は新取得・抽出していない。SDK内実member/consumer観測SHAが揃うまでpin-only。
- 共通入口の `DEPENDENCY_RUNTIME_HOLD` 橋の正式recipe設計、実consumerの入出力・承認された隔離・dependency identityの結合は残る。一括マージやprivate診断inputの暗黙転用はしない。test-only pgTAPをruntime依存に追加しない。

## 残件・次の最短手

1. 既存sourceとpublic patch/recipe参照に忠実に、RUM/pg_tleの最終patch/toolchain、roaringbitmap #528、HTTP #530 Schannel、pg_hint_plan exact scanner、pg_bigm PG15 def、pg_partman SQL ordinalを独立候補へ選択。#530 118pathを丸ごと取り込まない。実最終install/dependency outputをこのcheckpointと比較。**正式の実効recipe、install payload、dep closure、NOTICE closure、outer ZIPはいずれも未結合0/296**。
2. NOTICEの31固定blob（既存pin21、候補pin10）＋README2原本を結合。法的根拠を出所で確認し実最終ZIPの同梱対象へ結合。必要な32実package notice witnessを既存根拠として再利用。
3. 上記4 pgfr_record原本、8 SDK辺の実member evidenceを供給・同値確認。最終bridgeを個別診断にできる条件が整った時のみMuseへ新PRとscopeを提示。
4. 296行採用台帳は他A/Muse管理。期限済私的退避とfresh source/member evidenceの状態を混同せず、未確認の生値を推測で記載しない。本表の15/73/12は異なる部分閉鎖で重複するため加算せず、106優先枠は維持。owner判断のrights10/vendor正式判断10/別範囲拡張15/正式注記41を#578のoverlayのまま保持。正式公開・署名・マージ・repo変更は別承認。

本checkpointの全比較は静的／read-only、**MuseのCI dispatch不要**。正式0/296不変。