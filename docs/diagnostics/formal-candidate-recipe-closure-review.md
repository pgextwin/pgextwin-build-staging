# 63拡張・296枠 正式統合前の実効recipe結合監査（メタデータのみ）
 
## 結論
 
診断296/296、修正待ち0、正式結合0/296。診断PRの一括マージ、workflow_dispatch、正式収録、公開、署名、改名、可視性変更、削除を一切行わない。これは採用台帳そのものでも、リリース意図票でもない。採用台帳の各行の実原本・真正票・採用範囲との結合後に、必要な最終recipe差分だけを決めるための監査。
 
1. 保全済みの統合候補の64 recipe宣言（pgsentinel PG15分岐を含む）、63拡張・296一意枠、PG15/16/17/18/19 = 59/61/61/62/53。各宣言の生バイトSHAと候補rosterは296/296一致。内訳 dll-sql211、sql-only67、dll-only18。55 adapter参照、64 tests contract/smoke参照、90 license参照（版別宣言の延べ件数）にローカル欠落なし。宣言済み外部由来packaging SHAにも不一致なし。125の直接ローカル包材参照は全て存在、3つのlicenseDocumentは上流由来文書をlicense source stageから解決するためローカルファイルではない。これらは静的存在/宣言照合であり、実ビルド、実ZIP、ライセンス法的確定を意味しない。
2. `recipeSHA256` は各 `extension.json` の生バイトだけ。adapter、生成器、順序付きpatch stack、shared build helper、SDK、依存DLL/SQL、notice、最終展開されたinstall filesはその一個の値では結合されない。正式実効recipeの閉包は未確定。
3. 既存公PRの実差分から優先比較すべき生成変更候補29枠（下記）。このうちpg_partman 5枠は旧供給と新生成規則のSQL元バイト一致を独立確認済みなので、**順序差だけでは再Run不要**。残り24は生成差分の優先比較枠であり、24件の新規実行を決めたものではない。
4. 公PR #530 のrecipe宣言更新17拡張・83版枠はnotice/README等のZIP向け包材変更（pg_hint_planはPG17–19だけ）。実install targetマップの変更0。別のadapter/patch/生成器変更と重複するので数を足し合わせない。
5. pgfr_record/pgfr_analyze/timeseriesの12枠は現統合候補の共通入口で依存runtime HOLD。別の公PR #530 にはPrivate診断用入力bridgeがあるが正式runnerへそのまま転用しない。依存の現物hashと順序を結合する作業が必要。
6. 残りの全枠も採用台帳と最終install member同一性を行単位で結合する。未比較の枠を「変更なし」「正式合格」と推測しない。
 
## 実効recipeと差分判定の最短手順
 
各版の閉包レコードには以下を同じslot keyで保持する:
 
- source host/repo/ref/commit/tar SHAと正確なPG minor/SDK SHA・arch。
- 選択されたmanifest/variant、実adapter、呼ばれた共通スクリプト、適用順序付きpatch SHA（事前/事後イメージ）、コンパイラ・リンカ・フラグ、全生成器・入力・実生成物SHA。ambient PATH、旧artifact代用、他PG major/異版DLL再利用を禁じる。
- 全実行時依存（SDK内contrib、外部ライブラリ、同じmajorの他拡張）とtest-only依存を区別。実配布対象でなければ混入させない。tool/archive digestを真正承認票SHAに代用しない。
- 展開された最終install pathごとの bytes/SHA、controlのdefault_version・SQL install/upgrade経路、DLLのPE/import/export、client EXE、生成SQL、noticeの出所・SHA。包材マップだけでなく、実際の最終ZIPと各メンバーを照合。
- 採用診断行のPR/HEAD/Run/attempt/job/artifact/真正承認票SHA、範囲、未実行・明示除外、実ロードDLL/SQL/CLI/依存のSHA。古い成功Run、供給build-only、否定対照、限定成功を置換しない。
 
上記から実効入力閉包・install payload閉包・最終ZIP/notice閉包を別のcanonical digestにする。
 
**再検証の規則**
 
| 最終候補の差 | 手順 |
|---|---|
| 採用時の同版実install memberと実依存、承認済み範囲が元バイトで一致 | 既採用診断へ結合。既存runtime再Run不要。正式package/notice/署名検証は別。 |
| README/NOTICE/ZIP包材だけが変化 | notice出所・権利、実ZIP roster/SHA、install member・依存不変を検証。元バイト一致ならruntime再Run不要。 |
| コンパイラ/SDK/patch/生成器/SQL/CLI/実依存が変化 | 最終実出力を比較。異なるruntime bytesを含む版だけ、その版の既採用範囲で再診断。ツール変更だけで他版を一律再Runしない。 |
| 元証跡不在、不一致、範囲拡張、依存経路未承認 | HOLD。対象slotと不足証拠を明記。 |
 
現段階の候補roster、manifest hash、診断成功数から正式asset hashやrelease intentを導出しない。
 
## 優先29枠の具体差分
 
| 拡張 | PG枠 | 現統合候補と診断採用候補の差／最短結合 |
|---|---|---|
| RUM | 15–19 (5) | [#550](https://github.com/pgextwin/pgextwin-build-staging/pull/550) の限定B最終base patch（31,019 B SHA-256 `9931ec09685abcf1752bb6a56758558de4c6b6a8ad8dba279fe1d228f5bc4cfb`）21 hunksを固定1.3.15原本へ一度だけ厳密適用。現候補はPG19 compatibilityのみでbaseが欠ける。PG19に限りbaseの後に互換35 hunks、SHA `c9ac6b88009f12190339720c33c180ec014ad337b3fab6a90a269c229ae4fb57`。PG15–18はこれを適用しない。PG19実C17を保持。#529/#533/#531旧案/旧DLLを採用しない。実供給#564/#553/#565/#566/#567、採用runtime#575/#557/#573/#574/#571。35+51×5は成立済み。 |
| pg_tle | 15–19 (5) | #550 final-ten patch 99,199 B SHA `bb4781323129e32d8d7de667919e542211bf5ea3fa374ddc7144abccc0aa5c47`、厳密56 hunks・5 postimages。旧compatとの重ね掛け禁止。全5実供給はC11（PG19も）、現旧adapterのPG19 C17を慣性で採用しない。WinFlexBison2.5.24原本ZIP SHA `39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505`、exact I386 win_flex.exe 569,344 B SHA `d370f1880fd7606325aefdf1bc10a0023187d63eb70455630550b609ff06cc46`。同じ入力/生成器の実 scanner output 67,337 B は5版でSHAが異なる。原因を推測/正規化せず各実生成物と版別DLLを保持・比較。#561/#562/#554/#563/#558供給、#568/#569/#556/#570/#559実canaryを結合。固定10/10×5と認証worker lifecycle済み。正式vendor bindingは別。 |
| roaringbitmap | 15–19 (5) | [#528](https://github.com/pgextwin/pgextwin-build-staging/pull/528) patch 2,388 B SHA `3911cb0edc59ed7b7fa04f235198da8113699d8cec7ba148bf33c2bcbb453923` が[#530](https://github.com/pgextwin/pgextwin-build-staging/pull/530) に実バイト一致。旧patchと異なる。LLP64入力parseと32/64bit側、実DLL・pgfaceting依存を一致させる。#530の成功は供給のみというタイトル/範囲を守り、runtime採用行は別途結合。 |
| pg_bigm | PG15 (1) | [#523](https://github.com/pgextwin/pgextwin-build-staging/pull/523), Run51688784671 success。実def差分は `_PG_init` 1件の追加、SHA `90207987f9078741827628d39243b81b62a3987c25a313ef866d7e438e2f788b`。PG15の採用実runtimeを台帳から結合。共通defを他4版にも変更するならそれらの実出力を比較し、同一でなければ影響版のみ再診断。 |
| HTTP | 15–19 (5) | #530はcurlのSchannel-only設定＋OpenSSL等の依存backendを明示OFF、CMakeCache実値照合。実ビルド条件差。正式の依存closureと実DLLを採用済みローカルAPI診断に結合。外部TLS試験は別判断であり無断追加しない。 |
| pg_hint_plan | 17–19 (3) | #530はこの3版のquery_scan.c生成をambient PATH/Chocolateyからpin済みWinFlexBison2.5.24/flex2.6.4へ変更。PG15/16は実生成branchを使わない。各生成物/正しい版別upstream/実DLLとFlex noticeを結合。 |
| pg_partman | 15–19 (5) | #530でSQL構成順をordinal化。固定5.5.1原本の45ファイル（types1/tables1/functions37/procedures6）をordinal＋Windows CRLF結合で独立再現し、337,874 B SHA `d0bb3f3e232399ff08493a6a9f5ced2b6a61f559dd75c6b0c5781ad3d9da5368` が保全旧供給5/5の実SQLと完全一致。生成規則差単独でruntime再Runしない。最終BGW/SQL/upgrade/dependency bytesも別に一致確認する。 |
 
#530は118 pathの供給枝で、多数のF01–F16診断スクリプト、.gitattributes、workflow、共通build入力bridge等を含む。この枝の全マージはしない。必要なsource/notice/adapter差だけを選び、最終toolchainを固定して比較する。`.gitattributes` によるcheckout時のLF/CRLF変換も実効入力変化になり得るので、厳密適用前後・生成結果の元バイトを確認する。
 
## 83枠のZIP包材/NOTICE、実務で閉じる項目
 
[#530](https://github.com/pgextwin/pgextwin-build-staging/pull/530) 実宣言の比較:
 
- h3 core Apache notice、HTTP curl bundled ISC notice、HypoPG upstream attribution、ODBC/TDS source attribution、orafce Bison generated-skeleton exception、pg_cron Vixie/UC Berkeley notices、pg_show_plans PostgreSQL attribution、pg_squeeze/pg_stat_monitor upstream source attribution、pg_tle PostgreSQL/Flex notices、pgq JSONTRIGA/Slony ISC、roaringbitmap CRoaring/ISA detection notices、set_user PostgreSQL/OpenBSD notices。
- pglogical UPSTREAM-READMEのsource pathをdocs/README.mdへ、pgmqをpgmq-extension/README.mdへ、pldebugger Artistic source provenance包材を追加。
- pg_hint_planのみPG17/18/19追加Flex notice。PG15/16の版別noticeは不変。
 
計17宣言、実install target追加/削除0、16拡張各5＋pg_hint_plan3＝83枠。notice文面を再生成せず元出所・実バイト・対象sourceとの関係を照合。配布条件そのものの法的判断が残る場合はownerへ。包材/ZIPだけ変わり実install memberと依存が同一ならruntime再診断不要。
 
## 依存閉包: 12枠の既存明示HOLDと版別波及
 
現統合候補の `scripts/invoke-central-build.ps1` は pgfr_record / pgfr_analyze / timeseries に明示 DEPENDENCY_RUNTIME_HOLD。#530ではPrivatePgfrLockedDependency、PrivateF07LockedDependencyという限定bridgeを使う。これを汎用公開runnerに暗黙転用しない。正規の一時隔離・同一版・hash検証・非credential入力を持つ最終candidate smoke構成へ移す。
 
同PGの依存順: SDK pg_stat_statements＋pg_cron → pgfr_record → pgfr_analyze、pg_cron＋pg_partman → timeseries。採用済み局所実worker/SQLの実bytesと照合。依存の実install hashが変わればconsumersの同じmajorだけを再診断。HypoPG→index_advisor、roaringbitmap→pgfacetingも同様。pg_partman用pgTAPは隔離試験依存であってruntime配布への追加義務ではない（既ownerのcurrent-version基準）。pg_jobmon、pg_profileのSDK dblink、pgsentinel/PoWAのSDK pg_stat_statements、その他下表の依存/前提も採用台帳の実値へ結合。
 
## Owner判断と実務境界
 
| 項目 | Owner/権利判断 | 実務で閉じる部分 |
|---|---|---|
| Q3C 2.0.6、5枠 | GPL配布可否/対応ソース提供方式を確定。COPYINGがGPL v2本文であることだけで権利・正確なSPDX suffixを断定しない。 | 対応ソースclosure、元版ソース、実patch/build scripts、notice、最終binaryの対応関係を機械検証。現候補のQ3C_SOURCE_PROFILE_HOLDでは .gitattributes、workflow、THIRD-PARTY-NOTICES、Q3C adapter、invoke-central-build、q3c-corresponding-source の6 controlsが不一致。最終確定treeに対してmanifest再固定、既存gateは維持する。 |
| plpgsql_check、5枠 | 原LICENSEがMIT型、別PACKAGE-INFOがBSD 3-Clause、SPDX NOASSERTIONの不一致。正式表記/権利の確定が必要。 | 正規source commitのLICENSE原本、著作権、実packageInfo/SPDXの整合。診断合格を権利判断に代用しない。 |
| HTTP、5枠 | ローカルAPI診断を正式な限定範囲として明記するか、別途外部URL/TLS範囲を承認するか。 | Schannel固定とcurl vendored notice/依存実物を照合。未承認外部GET/TLS検証の緩和はしない。 |
| timeseries、4枠 | 既採用policy A（#524–527）は確認済みのcore範囲。正式表記にbasic_usage 1/3、compression/citus・incremental_views/ChuckHend fork非対象を明示。範囲拡張のみ別判断。 | 同版pg_cron/pg_partman原物を結合し、未収録依存を暗黙追加しない。 |
| system_stats、5枠 | Windows alternateの実機能差（OS/CPU/メモリ/プロセス等のNULL↔true）はLinux同等という主張にしない。限定機能の正式表示を確定。 | 原expectedを保存し、alternateの出所・実観測と版毎の注記を整合。 |
| TimescaleDB、3枠 | Apache-only 2.32.2、PG16/17/18のみ、TSL/compression等を暗黙に提供しない。 | APACHE_ONLY=ON/TSL生成物0、実DLL2個、SQL/NOTICEを結合。 |
| pg_wait_sampling、5枠 | Windows独自ポートである旨、上流Windows保証と混同しない。 | exact source/patch/dependency/ライセンスと実観測を反映。 |
| pgtt、5枠 | role/security_grants とdrop_authorization 等の実非対象を隠さない。固定18/20等の採用行を版別表示。 | 実際に行った範囲のみ証跡結合。 |
| pg_textsearch、3枠 | #489–491の87/88、POSIX /tmp path/shellに依存するbinary_ioはWindows未実行。 | その他87ケース、generator/Python/true null sinkの実固定入力維持。試験依存は配布しない。 |
| pg_show_plans、5候補診断枠 | 既owner採用のPG15–18公式外部provider・PG19中央routeの区別。診断枠数と正式provider routeを混同しない。 | 同slot route identifier・priority・asset source・Catalog/CLI/Web表示を一貫させる。 |
| ODBC/pgbouncer_fdw、各5枠 | ローカルFDW/privilege APIと外部DSN/実Pooler接続を区別。新接続範囲は別判断。 | 版別SDK/DLL/SQL、ODBC/TDS noticeと実契約。実外部接続を推測で表示しない。 |
| RUM/pg_tle、10枠 | Runtime canary合格とvendor core/build map semantic proofは別。正式vendor contract UNVERIFIED_HOLDを採用範囲・権利・説明の判断へ移す（診断を巻き戻さない）。 | 最終source/patch/generated member/SDK/DLL/notice→実runtime採用行の同一性結合。 |
 
版による不在枠を穴として扱わない: pg_bulkloadはPG18のみ、PL/LuaはPG16のみ、pg_failover_slots/pg_store_plans/pg_variables/pgfr_record/pgfr_analyze/plan_filter/timeseriesはPG15–18、pg_textsearchはPG17–19。pg_hint_plan、pgauditはmajor別固定upstream、pgsentinel PG15は専用recipe。semverの別診断を中央63の枠へ追加しない。未採録/待機laneのscopeを勝手に復活させない。
 
## 63拡張別の監査入口
 
「—」はこの比較で特定の生成差分を立証していないことを意味する。正式recipe同一性成立という意味ではない。全項目を別の採用台帳のslot keyに結合し、最終runtime bytesの比較により変更版のみ追加検証する。

| 拡張 | PG (枠数) | 種別 | 差分分類 | 特記・依存・採用範囲 |
|---|---|---|---|---|
| anon | 15/16/17/18/19 (5) | dll-sql | — | Local partial masking only; do not imply full anonymization/security certification |
| credcheck | 15/16/17/18/19 (5) | dll-sql | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| duckdb_fdw | 15/16/17/18/19 (5) | dll-sql | — | DuckDB static/dynamic package exact dependency, local embedded file FDW only |
| h3 | 15/16/17/18/19 (5) | dll-sql | — / ZIP notice | H3 core pin+notice; no PostGIS-dependent coverage presumed |
| http | 15/16/17/18/19 (5) | dll-sql | DEPENDENCY_BUILD_PROFILE / ZIP notice | curl pinned static Schannel etc; TLS/external endpoint outside existing local diagnostic |
| hypopg | 15/16/17/18/19 (5) | dll-sql | — / ZIP notice | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| index_advisor | 15/16/17/18/19 (5) | sql-only | — | HypoPG exact same-major package; recommendations not applied |
| ip4r | 15/16/17/18/19 (5) | dll-sql | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| odbc_fdw | 15/16/17/18/19 (5) | dll-sql | — / ZIP notice | ODBC native driver/runtime+source notice; local FDW API only, no external DSN claim |
| orafce | 15/16/17/18/19 (5) | dll-sql | — / ZIP notice | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pg_background | 15/16/17/18/19 (5) | dll-sql | — | Native worker and current-version six scope |
| pg_bigm | 15/16/17/18/19 (5) | dll-sql | PE_EXPORT | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pg_bulkload | 18 (1) | dll-sql | — | PG18 DIRECT only; SDK plus PostgreSQL-derived inputs, native DLL and required CLI |
| pg_cron | 15/16/17/18/19 (5) | dll-sql | — / ZIP notice | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pg_dbms_metadata | 15/16/17/18/19 (5) | sql-only | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pg_failover_slots | 15/16/17/18 (4) | dll-only | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pg_hint_plan | 15/16/17/18/19 (5) | dll-sql | SCANNER_GENERATOR / ZIP notice | per-PG upstream refs, Flex used PG17–19 only |
| pg_incremental | 15/16/17/18/19 (5) | dll-sql | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pg_ivm | 15/16/17/18/19 (5) | dll-sql | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pg_jobmon | 15/16/17/18/19 (5) | sql-only | — | SDK dblink local test |
| pg_partman | 15/16/17/18/19 (5) | dll-sql | GENERATED_SQL_BYTE_EQUAL | pgTAP SQL test-only isolated dependency not redistributed; preserve optional BGW and exact 5.5.1 generated SQL |
| pg_permissions | 15/16/17/18/19 (5) | sql-only | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pg_profile | 15/16/17/18/19 (5) | sql-only | — | SDK dblink and plpgsql; dependent local snapshot/report |
| pg_qualstats | 15/16/17/18/19 (5) | dll-sql | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pg_repack | 15/16/17/18/19 (5) | dll-sql | — | Native DLL and required CLI together |
| pg_show_plans | 15/16/17/18/19 (5) | dll-sql | — / ZIP notice | Keep external CYBERTEC and central routes separate per adopted per-major provider policy |
| pg_squeeze | 15/16/17/18/19 (5) | dll-sql | — / ZIP notice | Logical output plugin, owned worker and cleanup; ensure exact SDK and source attribution |
| pg_stat_monitor | 15/16/17/18/19 (5) | dll-sql | — / ZIP notice | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pg_statviz | 15/16/17/18/19 (5) | sql-only | — | SQL-only, current-version six supplement policy |
| pg_store_plans | 15/16/17/18 (4) | dll-sql | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pg_textsearch | 17/18/19 (3) | dll-sql | — | 87/88 accepted known Windows POSIX binary_io exclusion; Python/generator test-only evidence, not shipped automatically |
| pg_tle | 15/16/17/18/19 (5) | dll-sql | PATCH_AND_GENERATED_SCANNER / ZIP notice | exact WinFlex archive and executable + per-slot generated scanner; build-only tool not hidden runtime dependency |
| pg_track_settings | 15/16/17/18/19 (5) | sql-only | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pg_variables | 15/16/17/18 (4) | dll-sql | — | Current-version six scope |
| pg_wait_sampling | 15/16/17/18/19 (5) | dll-sql | — | Independent Windows port, no upstream Windows guarantee |
| pgaudit | 15/16/17/18/19 (5) | dll-sql | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pgbouncer_fdw | 15/16/17/18/19 (5) | sql-only | — | Local SQL/privilege API only; real PgBouncer endpoint not assumed |
| pgfaceting | 15/16/17/18/19 (5) | sql-only | — | roaringbitmap exact accepted same-slot rebuilt dependency; retest only if dependency identity differs |
| pgfr_analyze | 15/16/17/18 (4) | sql-only | — / 依存bridge HOLD | pgfr_record + pg_cron + SDK pg_stat_statements; exact same-slot dependencies; private dependency bridge into smoke runtime |
| pgfr_record | 15/16/17/18 (4) | sql-only | — / 依存bridge HOLD | pg_cron + SDK pg_stat_statements; private dependency bridge into smoke runtime; no production fallback |
| pglogical | 15/16/17/18/19 (5) | dll-sql | — / ZIP notice | Native DLL+subscriber CLI declared in production recipe; retained two-cluster diagnosis not proof of every CLI mode |
| pgmq | 15/16/17/18/19 (5) | sql-only | — / ZIP notice | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pgq | 15/16/17/18/19 (5) | dll-sql | — / ZIP notice | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pgsentinel | 15/16/17/18/19 (5) | dll-sql | — | SDK pg_stat_statements and libpq; PG15 separate recipe route, PG16–19 other route |
| pgtap | 15/16/17/18/19 (5) | sql-only | — | SQL-only package; declared extension/version and actual SQL test dependencies; no unapproved tooling restoration |
| pgtt | 15/16/17/18/19 (5) | dll-sql | — | SQL+native, role-exclusion boundaries and session loading |
| pguint | 15/16/17/18/19 (5) | dll-sql | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| plan_filter | 15/16/17/18 (4) | dll-only | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pldebugger | 15/16/17/18/19 (5) | dll-sql | — / ZIP notice | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| pllua | 16 (1) | dll-sql | — | PG16 only; fixed Lua 5.4.9 and PostgreSQL-derived error table/notice |
| plpgsql_check | 15/16/17/18/19 (5) | dll-sql | — | LICENSE text vs other labels owner/source clarification |
| powa | 15/16/17/18/19 (5) | dll-sql | — | SDK pg_stat_statements; true fixed preloads; extension dependencies only in accepted scope |
| q3c | 15/16/17/18/19 (5) | dll-sql | — | GPL corresponding-source assembly, owner decision and actual guard closure |
| roaringbitmap | 15/16/17/18/19 (5) | dll-sql | PATCH_STACK / ZIP notice | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| rum | 15/16/17/18/19 (5) | dll-sql | PATCH_STACK | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| safeupdate | 15/16/17/18/19 (5) | dll-only | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| set_user | 15/16/17/18/19 (5) | dll-sql | — / ZIP notice | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| system_stats | 15/16/17/18/19 (5) | dll-sql | — | Windows alternate output has functional NULL/true distinctions; keep scope label; no Linux expectation replacement claim |
| tdigest | 15/16/17/18/19 (5) | dll-sql | — | Bind exact per-slot upstream, SDK, adapter/patch/tools, final install members, notices and adopted diagnostic; no specific new delta established here. |
| timescaledb | 16/17/18 (3) | dll-sql | — | Apache-only CMake and no TSL objects |
| timeseries | 15/16/17/18 (4) | sql-only | — / 依存bridge HOLD | pg_cron + pg_partman exact same-major objects, policy A; citus/columnar/ChuckHend fork excluded |
| vector | 15/16/17/18/19 (5) | dll-sql | — | Native API/loaded DLL current-version six scope |
| wal2json | 15/16/17/18/19 (5) | dll-only | — | Logical output plugin exact SDK; local decode only |
 
機械照合用の同一63行・296枠は `formal-candidate-scope-review.json`。これは採用台帳を上書きしない。
 
## 正式工程前の区切り
 
真正票と期限原本の耐久私的保全・採用台帳を先に閉じる。他レーンの診断枝/供給枝は参照だけ。最終実効recipe・同じ実install bytes・notice/依存を結合後、正式Build/Catalog新ID、asset SHA/ID、版別scope/route、署名・CLI/Web/feedを別承認で統合する。現在は正式binding 0/296、dispatchAuthorized=false、publicationAuthorized=false。
 
このPRは監査Markdown/JSONのみで、private原本、raw stdout/diff、承認元JSON、配布DLL/SQL、秘密、正式adapter、workflowを収録しない。既診断合格数は変更しない。
