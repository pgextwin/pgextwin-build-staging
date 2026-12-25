# Host-original intake and final dependency receipt composition — NO-GO

**診断296/296、修正待ち0、正式結合0/296。** #595の残HOLD実数、#596の私的ソース積層予行と、#592の単一枠入力順を引き継ぐ。新しいワークフロー、ネットGET、Windows実build/実行、インストール、公開包材、署名、正式収録、mergeは行わない。private原本・raw receipt・真正票・絶対pathは公開しない。今回追加するのは既存検証器の読み取り専用合成と実receiptの比較、供給後の受入手順。単なる新ゲート・同じテストの反復・成功数の水増しではない。

## 1. 今回実測の前段検収

現localの既保全成功readback ZIP 12件を実読。#577 exact artifact metadata（ID/whole bytes/SHA-256/Run/HEAD/attempt）全12/12再結合、readback CRCと唯一の memberを確認。pgfrの8件は#590 exact inner readback SHAも8/8一致。timeseries4件は#577 actual outer identityで一致した元ZIP内から実inner SHAを観測した（旧inner pin捏造なし）。全12旧scope・own installed map・正常停止/cleanup一致。該当原本の新GET、raw failure取得、ZIP改変なし。

| 歴史証拠の実照合 | 実測結果 | 今回の限界 |
|---|---:|---|
| pgfr record/analyze 8旧consumer | 旧central-provider before/after map **12/12 edges** | 旧provider packageの実member lockと対応、最終新packageとは未結合 |
| 同8consumer | 旧 selected SDK edge **8/8**、4版59 unique files×2 consumer=118 receipt-member pairs、stage/before/afterの反復354観測 | SDK raw全実物は0/4、最終実使用未結合 |
| 同8consumer | owned backend same PID/creation/process SID/LocalServiceと実pg_cron／pg_stat_statements module before/after **8/8** | 今回最終所有workerの実観測ではない |
| timeseries旧4consumer | Policy A upstream REGRESS 1/3・ordinary SDK/libpq before/after **4/4**、 own maps・正常cleanup4/4 | 旧receiptはSQL-only own package mapのみ。cron/partman個別member row **8 edges未観測**。pgss selected edgeへの加算なし |
| 負例 | **19/19拒否** | 既存の別真正readback 1件のcross-slot、9原本それぞれファイル未供給と既存の別真正ファイルのbasename不一致18件。SDK/WinFlex/tarの正原本positive実行ではない |

したがって新たに明確に閉じたのは歴史的member観測の照合（20中央edge中12、selected8、ordinary4）であり、**final actual 28 edgesは0/28、9個のhost positive admissionは0/9、formal 0/296のまま**。#590が既に閉じた旧provider12原本・464 member比較は再加算しない。#596の67 paths・296/296 source pin組立て予行も再加算しない。raw / private originalなしの追加正例を合成していない。

## 2. 供給到着時の9原本の単一 intake

#595 5 SDK raw ZIP（PG15.20/16.16/17.12/18.7/19.0 -4 Windows x64）+ #594 local source 3（PostgreSQL 15.20/16.16 tar.bz2、curl8.24.0 tar.gz）+ 既private rehash済WinFlexBison 2.5.24 ZIPのhost転送1。版・basename/whole SHA/size/entryCountは lock に機械固定。未供給8原本＋既私的WinFlex転送1、9はshared original object数（全対象slotへの複製数ではない）。WinFlex private rehashをhost positiveとしない。

既存コードをそのまま利用するため、次のexact public filesを許可済みprivate local directoryへread-onlyで用意し、実head/branch/ファイルSHAを照合する。今回のhelperは本文のSHAに一致しない旧版は実行しない。

| file | exact 出所・役割 |
|---|---|
| `compare-final-dependency-inputs.py` と `provider-sdk-lock.json` | #590 f8628c82、旧provider比較／SDK whole hash+entry+selected59 member |
| `verify-winflex-local-original.py` | #587 d9b28da6、原ZIP CRC/実exe SHA/PE member |
| `verify-final-local-tar-original.py` | #594 a530099f、PG source/curl raw identity＋指定member |

### trusted hostでの手順（実供給後、staticのみ）

1. **正確な供給経路**: #595 private vault→確認済みprivate transfer→信頼Windows host固定local regular absolute file（既存#594のfixed drive・ACL・読取専用source・不変owned copy）。原本pathは当該hostだけに記録。取得元URLはpin provenanceであり、新規GET/汎用egress指示ではない。先に#587/#594の既存local path/ACL admissionを実施し、現物を元のbasenameのままHOLD状態で置く。正規供給元と対象承認が変われば起動せず再照合。
2. 9件の鍵を一件ずつ渡してread-only静的検証を行う。 `--file` はその1原本だけ。PowerShellの実行例（pathはすべてprivate・実値は供給時、実行は今行わない）。

   `python.exe -B scripts/compose-host-and-bridge-receipts.py --lock <HANDOFF_LOCK> --bridge-lock <EXACT_590_LOCK> --existing-scripts <REVIEWED_HELPERS_DIRECTORY> --mode intake --key sdk:15 --file <ACTUAL_ABSOLUTE_PG15_SDK_ZIP>`

   残り `sdk:16`, `sdk:17`, `sdk:18`, `sdk:19`, `winflex`, `pg-core:15.20`, `pg-core:16.16`, `curl` の順。独立原本が不揃いなら到着した分だけ静的検証できるが、既定の実build HOLDを解除しない。このコマンドに入らない別原本を勝手に探さない。
3. 結果はstdout JSONだけ。成功時 `EXACT_STATIC_LOCAL_BYTES_ONLY`、actual SHA/bytes/PG core fieldsを私的・fresh receipt fileへ保存（既存ファイルを上書きしない）。SDK4は既#590 streaming whole+selected roster、PG19は同same helperのselected0件（追加8 edgeではない）。全5で実固定 `pgsql/bin/postgres.exe`, `pgsql/lib/postgres.lib` exact bytes+SHA・CRCを比較する（#564/#567実rebuild sourceで両member path確認）。WinFlexはexact raw/実exe hashを#587 verifierで、PG2/curlは#594 verifierで確認し、#595原本size metadataに照合。受け取ったsourceのrequired member実hashはreceiptに記録。実Windows exeは実行しない。原本移送swapや受領時のACL/egressはこのreceiptだけでは証明できない。
4. 実receipt file raw SHAをMuseが再hashし、既存#592 private frameの `sdk.actual_intake_receipt_sha256`, member count/roster SHA、host WinFlex receipt SHA、trusted local source receipt SHAに結合する。元原本のsource SHAとreceipt raw SHAは別。既存#594 adapterの具体的local argumentとowned copy/post-use rehash・cleanupへ渡す。shared9をconsumerごと再GET/再保全しない。同じ原本に対してhost/copy/run evidenceを結合する。#592既存fresh capsule、対象slot・source・candidate・workflow・ACL/隔離条件がまだ必要で、**静的receiptだけではdispatch GOにしない**。

**失敗切り戻し:** `HOLD_NOT_RUN`／nonzero。入力を変更・削除・再取得しない。root path、固定名、bytes/SHA、member、receipt hash、approved modeの不一致を特定してMuseへ返す。元private原本と以前の真正receiptはそのまま保全、その誤った新candidateのみ除外。future owned-copy staging中エラーは#587/#594既存finally cleanupでそのfresh owned fileだけ片づける。権限、正規hash、network/隔離不一致を「fallback」や旧artifact代用で通さない。

## 3. final provider/consumer 28辺の実receipt組立て（供給後）

#590 graphは20 central provider edges（same-PG pg_cron→record 4、cron+record→analyze 8、cron+partman→timeseries 8）+ selected SDK 8（record/analyze×4）。timeseries ordinary same-PG SDK 4行は一般条件。今回の `inventory` は重複なし、same-PGを確かめるだけでactual edgeを閉じない。

**順序:** #592のprivate 45 action順（37 build compare +8 additional consumer；record4のwitnessはprovider枠内）をそのまま使用。新しい順序や回数を加算しない。
- 同版 cronとpartmanの実最終inner packageを確定。#590 `final-provider` comparatorでold/new raw member diffを保存、old同一でも新actual producer readback/真正票/正常clean・source/recipe/NOTICEは別。
- recordの同版 own final2 SQL/control・cron actual map・verified SDK selected memberを実inputに結合し、record producer確定後にanalyze。timeseriesはown package・cron+partman actual maps＋ordinary SDK。同じ版のprovider payloadは1回だけ確定し、下流へ同一tupleで参照。旧宣言や「hasCron」文字列で実bytesを代用しない。
- 実fixtureを変更しない。pgfrの既承認normal representative scope、timeseries Policy A 実REGRESS 1/3と除外2をそのまま維持。material change・従来runtime witness未結合と判断された該当枠のみMuse単一枠承認を仰ぐ（今は起動しない）。timeseriesはSQL-only own packageでありDLLを捏造しない。

### 実dispatch前 input と実dispatch後 bounded output（既存 #592 schema の結合）

`frame` のactual same-PG `provider_inputs`（実inner SHA, canonical install map SHA, actual producer readback SHA, true approval rehash, preserved, normal cleanup）と `actual_final_package`、whole SDK receiptは既#592の構造をそのまま使用する（新しい承認ゲートを作らない）。runtime runの実独立GitHub metadataから outer ZIP bytes/SHA、Run/head/attemptを得る。 `identity.json` は当該実値を記録する小さなprivate locatorで、仮の値やplan hashから埋めない。

将来の同版 bounded runtime receiptには、この比較器が使う既存実フィールドを保持する。 `stage.sdkSha256/sdkEntryCount`、own `stage.packageSha256/installedMembers`、`result.installedBefore/installedAfter` には **actual own + provider DLL/SQL/control rosterを実ファイルから測定**して含める。pgfr既実 `stage.localSdkDependency`、`result.sdkDependencyBefore/After`、`moduleBefore/After`（SID、non-elevated、owned PID/creation/path/loaded SHA、pgss SHA）をそのまま引き継ぐ。timeseriesは既観測のactual libpq before/after、Policy A 1/3/exit0、通常停止・workspace/task/egress cleanup。現在欠落する2 provider inventoriesをactual mapsとして記録し、既承認scopeが実cron worker/module証明を必要とする場合のみその実観測を残す。新たな全suiteや外部アクセス条件は追加しない。receiptの生ログやraw diffは不要。

実返却後のread-only例（実値が揃うまで実行しない）：

`python.exe -B scripts/compose-host-and-bridge-receipts.py --lock <HANDOFF_LOCK> --bridge-lock <EXACT_590_LOCK> --existing-scripts <REVIEWED_HELPERS_DIRECTORY> --mode review-final --file <ACTUAL_BOUNDED_RUNTIME_OUTER_ZIP> --identity <ACTUAL_RUN_OUTER_IDENTITY_JSON> --frame <EXACT_ORIGINAL_592_FRAME_JSON> --approval <ACTUAL_RUNTIME_APPROVAL_JSON> --sdk-receipt <SHA_BOUND_STATIC_SDK_RECEIPT> --consumer-zip <ACTUAL_FINAL_CONSUMER_INNER_ZIP> --provider-zip 'pg_cron|15=<ACTUAL_FINAL_PG15_CRON_INNER_ZIP>' --provider-zip 'pg_partman|15=<ACTUAL_FINAL_PG15_PARTMAN_INNER_ZIP>'`

これはtimeseries PG15例。他版/record/analyzeは手持ちのexact frameに従う。 `--provider-zip` は実same-PG依存だけ。現実のapproved scope/Run/head/ref/approval JSONのraw hashをactual receipt pointerと照合し、actual provider/consumer inner ZIPのcanonical map、actual installed before/after、actual SDK member map/owned module/cleanupを比較する。 #590の旧/新provider差分も返す（旧same bytesは新final provenを意味しない）。 `EDGE_EVIDENCE_REVIEWABLE_NOT_FORMAL` は手順合格候補であり、**producer genuine evidence・host・実効recipeを独立に結合した#592の採用レビューを置換しない**。 `EDGE_MEMBER_MAPS_REVIEWABLE_RUNTIME_SCOPE_SEPARATE` はSQL-only timeseries member mapが読めたがowned module観測がない場合のレビュー区分であり、approved Policy A scopeに従って必要性を判定する。どちらも正式合格を出さない。 `HOLD_EDGE_EVIDENCE_INCOMPLETE` はmissing/changed/provider/SDK/approval/cleanupの差分を明確化する。別slotを盲目的再Runしない。

今回 `review-final` は actual final producer/consumer raw未供給のため正常final入力実行なし。Python AST compileと既actual historical receipt checks/negative controlsだけ実施。将来host/actual final packageの供給前に成功を作らない。

## 4. 変わらない他のHOLD

#596実source積層・private worktree no-op既達（正式source tree/product outputは未生成）。Q3C 16:08 JST GPL条件で採用方針承認、#582技術6 controls/実対応ソース5包材は未閉鎖。#593 plpgsql_check label correctionの最終実包材5件、生成実出力29、actual final dependencies28、roaring owned DLL5、HTTP旧原本4回復/新同版bounded receipt、最終新repo/registry/asset/署名の独立正式承認はすべて別。HTTP外部URL/TLS/full suiteやraw captureを追加しない。Q3C採用方針を再質問しない。

診断296/296・修正待ち0・正式0/296。dispatch不要・禁止。
