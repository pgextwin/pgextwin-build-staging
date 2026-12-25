# 実務閉鎖準備：63拡張・296一意枠の #576 × #577 結合

**メタデータのみ、dispatch不要。採用診断296/296・修正待ち0・正式結合0/296。**
これは正式recipeの実装、マージ、署名、公開、正式登録ではない。private原本・承認JSON・raw差分・SQL/DLL等を複製しない。既存draftの公知メタデータだけを、固定HEADとblobから読み戻して結合した。#576/#577の内容や既存診断の期待値を変更しない。

## 入力固定と納品物

- [#576](https://github.com/pgextwin/pgextwin-build-staging/pull/576) HEAD `e1f63ed60454bbf7187dda6f82f9baf21fc22a7e`: 63拡張の生成差、NOTICE差、依存bridge、正式scope/権利分類。
- [#577](https://github.com/pgextwin/pgextwin-build-staging/pull/577) HEAD `59b1bfb17b26f5946f611f83a08a46f9030d634b`: exact候補PR/Run/HEAD/attempt/既知artifact、bounded receipt、installed member観測、最終10枠の実ロードwitness、旧報告参照。採用行の全原本が閉じたという意味ではない。
- `priority-closure-slots.csv`: 重複なし106枠、1 extension|PG major = 1行。
- `remaining-closure-slots.csv`: 優先106と排他的な190枠。特定の生成差なしは同一性確定ではない。
- `dependency-bridge-edges.csv`: 12消費枠の28依存辺（同じ消費枠に複数依存があるため別表、中央枠の増分なし）。SDK同PG contribと中央別拡張の候補を区別。依存の実物hashは未結合。
- `summary.json`: exact入力blob、件数、差分anchor、機械検算13/13、正式欄0の根拠。

## 重複排除した workset

| 排他bucket | 一意枠 | 対象 |
|---|---:|---|
| Gのみ | 11 | RUM5、pg_bigm PG15の1、pg_partman5 |
| Nのみ | 65 | 13拡張各5：h3/HypoPG/ODBC/orafce/pg_cron/pg_show_plans/pg_squeeze/pg_stat_monitor/pglogical/pgmq/pgq/pldebugger/set_user |
| G∩N | 18 | HTTP5、pg_tle5、roaringbitmap5、pg_hint_plan PG17–19の3 |
| Bのみ | 12 | pgfr_record4、pgfr_analyze4、timeseries4 |
| 優先和集合 | **106** | G29＋N83＋B12＝124延べ、二重計上18を除く |
| その他 | 190 | 新retroactiveな再診断要求なし。最終member未結合を維持 |
| 全体 | **296** | PG15/16/17/18/19 = 59/61/61/62/53、一意slot重複0 |

NはmanifestのZIP包材map差、83枠すべて実install target map差0。生成変更G∩Nの18枠は、NOTICEのみの変更と扱って実runtime再確認を省略しない。Gのうちpg_partman5について、#576の生成SQL337,874B SHA-256 `d0bb3f3e232399ff08493a6a9f5ced2b6a61f559dd75c6b0c5781ad3d9da5368` が #577の55件の当該SQL member観測（PG15/16/17/18/19の7/11/15/15/7件）にも完全一致。これにより**ordinal化そのものでは再Run不要**。最終BGW DLL、SQL upgrade/control、依存、最終install rosterの一致は別。残りG24は出力比較対象であって、24件の起動決定ではない。

## 証跡結合の現状（今回の公メタデータsnapshot範囲）

| 区分 | 全296 | 優先106 | その他190 |
|---|---:|---:|---:|
| 選択候補とexact PR/Run/HEAD/attempt/readback SHAが一致 | 17 | 12 | 5 |
| 上記＋Muse実元票再hash MATCH報告が結合 | 12 | 12 | 0 |
| 選択以外も含むbounded receiptが索引済み | 20 | 15 | 5 |
| 旧独立報告参照（fresh receiptと別） | 8 | 0 | 8 |
| 選択候補のexact receipt未結合 | 279 | 94 | 185 |
| 実所有backend上のloaded module witness | 10 | 10 | 0 |
| 最終実効recipe／install payload／依存closure／NOTICE／outer ZIP／正式結合 | 0 | 0 | 0 |

RUM5・pg_tle5の実canaryと同slot供給の実DLLが結び付いた。pg_partman PG17/18のexact epoch-weekly receiptと元票が結び付いた。他版の多数の観測元は別Runであり、選択候補へ機械的に昇格しない。旧成功報告とfresh receiptは別列。#577の索引未結合は「過去診断が未成功」「必要なartifactが私的領域にもない」という意味ではない。期限保全台帳の正規更新を別途参照する。期日前退避済みの個別私的記録を本表から推論しない。

`review_candidate_*` は確認入口にすぎない。受け入れた診断スコープと最終payloadの結合前に正式採用しない。各行の `final_*_sha256` は初期状態の空値であり、未確認値を推測しない。所有者の元票再hash報告と実readback pointerを混同しない。 `MATCH_REPORTED_BY_ORIGINATOR` は実元JSON再計算をMuseが報告した既存行の照合であり、この公draftは元JSONの配布・再hashではない。

## 実務閉鎖の順序（CI一括起動なし）

1. **29生成候補**: RUM #550 base21 hunksを一度、PG19のみ後から既存compat35 hunks/C17。pg_tle #550最終56 hunksを旧compatと二重掛けせずC11全5、WinFlexBison固定原本、実generated scanner各版の原バイトを保つ。roaringbitmap #528 exact patch、#530は供給のみ。pg_bigm PG15 #523の実def差はfunctional smokeの証拠と区別し、他4版へ共通変更すれば対象出力を比較。HTTPのSchannel-only profileとpg_hint_plan PG17–19の固定Flex生成器は実SDK・生成物・link/依存を結合。pg_partmanは上記SQL同一性を利用。期待値・承認ゲート緩和や旧DLLの横流しをしない。
2. **83 NOTICE/ZIP包材候補**: #530 118path全体を一括マージしない。該当源・版・ライセンス原文、実NOTICE SHA、同梱対象、ZIP rosterを保持。実install target map差0と実member不変は別の証明。G∩N18を一度だけ処理。noticeのみと分かり実runtime/deps同一ならruntime再Run不要。
3. **依存bridge12**: 現共通入口の `DEPENDENCY_RUNTIME_HOLD` を正規の検証済みproduction-candidate診断橋へ設計。依存は同PG・実artifact・hash・隔離・承認を結合できるまでHOLD。SDK pg_stat_statements + pg_cron → pgfr_record → pgfr_analyze（表の辺には全runtime closureとしてcron/SDKも含める。直接呼出関係を断定しない）；pg_cron + pg_partman → timeseries。private診断bridgeを無条件転用しない。PGTAPはtest-only。SDK/ライブラリ/依存の実ファイルを正規install目録へ結合し、meta SHAを実DLL SHAに代用しない。PG依存が変わる版だけconsumer側再診断。HypoPG→index_advisor、roaringbitmap→pgfacetingその他同様、これら波及候補は12枠に加算せず最終出力比較から決定。
4. **各行の最終閉包**: source commit/実原本SHA・PG exact SDK・arch・variant manifest・順序付きpatch pre/postimage・adapter・shared helper・compiler/linker flags・tools/生成物・runtime/test-only dependency別・各install member path/bytes/SHA・notice source/bytes/SHA。最終入力閉包・install member閉包・依存閉包・NOTICE/包材閉包・outer ZIP SHAを別列で保存。相対path canonical集合、同一path重複と不明メンバーを拒否し、元バイトhashを整形後hashに置換しない。候補行の採用範囲、実receipt、真正元票と一致した時だけ別途正式収録判断へ。
5. **再診断判断**: 実DLL/SQL/EXE/control依存の元バイトと診断範囲が同一なら既診断結合。NOTICE/README/outer ZIP差だけならrights・実ZIP・member identityの静的検証でよい。実runtime/dependencyの差、条件の拡張、採用証跡不在なら変更版だけ追加診断（Muse手番、個別GO）。差未確定を全再Runにしない。本draftはdispatch対象ではない。

## Owner待ち・限定範囲を重複なく区別

これは優先bucketへのoverlayであり、追加枠ではない。正式権利判断10（Q3C5 GPL corresponding source、plpgsql_check5 LICENSE/SPDX矛盾）と正式vendor契約/説明判断10（RUM5、pg_tle5）を分離する。外部接続の範囲拡張のみ別許可15（HTTP5、ODBC5、pgbouncer_fdw5）；既存local限定診断を取り消さない。既採用範囲/版別注記・provider正式表示の確認41は権利否決待ちではない。残り220は#576で特定owner scope flagなし。ただし全296の最終recipe/包材結合は未完。

注記：Windows alternateのsystem_stats、TimescaleDB Apache-only、timeseries policy A（基本1/3・Citus系/fork非収録）、pg_wait_sampling独立port、pgtt18/20の除外、pg_textsearch87/88のbinary_io除外、anon partial mask、h3 PostGIS非証明、pg_bulkload DIRECT PG18のみ、pg_show_plans externalルートPG15–18/中央PG19を保つ。pg_partman PG19はWindows独立診断で上流CI保証範囲に昇格しない。PG版で対象外のslotを欠落として数えない。旧pglogical PG18元票例外などは採用台帳の正式条件に従い別記。

正式収録・署名・公開・マージ・repo改名/可視性変更は別承認。**診断296/296・修正待ち0・正式0/296のまま**。