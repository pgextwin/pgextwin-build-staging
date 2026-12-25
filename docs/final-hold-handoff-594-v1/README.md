# 残HOLD実数・供給handoff表（#592/#593/#594 時点、NO-GO）

**診断296/296・修正待ち0・正式結合0/296。実dispatch/正式収録/公開/署名/merge/改名/visibility変更なし。** これは現物供給と実行準備を明確に分離する現在地の表。完了した過去試験・保全・source静的検証を「進行中件数」に加算しない。実際に一件ずつ結果が増える動的項目から順に記録し、同じslot・shared原本・edgeを異なる単位で二重加算しない。未完件数は以下の定義ごとに更新する。priority action rowはRun予定件数の確定値ではない。

## 1. Q3Cの訂正・完了した前提の扱い

Museからの今回の明示連絡：**2026-12-25 16:08 JSTにownerはQ3Cを「GPL条件を満たして収録（除外しない）、対応ソース提供方式はagyへ設計委任」と決定済み。** #582設計を前提に実務準備へ進むことも明示された。従って #591・#592・#593・#594の「Q3C owner明示承認待ち」「owner decision not granted」等の当時記述は本記録で訂正し、**唯一の先行Q3C方針承認待ち＝0**。旧ドラフト/証跡は変更しない。#582案Aは設計経路として使用可能、実製品対応ソース・6 controls・GPL notice/final package結合は未実施。正式収録、公開、署名、マージ、可視性変更の許可とは別。

#593のplpgsql_check固定LICENSEと5旧供給現物の実務比較、#594のlocal intake構造/静的69/69、#577の対象保全359＋不要1は既完了のため未完実数に含めない。#594により以前の **adapter直接GETをなくす設計不足は解消済**。今残っているのは源原本・実host positive intake/隔離/最終source実体/actual output・実boundの不足。旧失敗raw7は別枠の未取得維持、先の不要旧success #460は未取得でよいと確定、再取得を作業にしない。

## 2. 更新頻度順の残HOLD（**未完の実数**）

| 頻度 | 種別・担当 | 残件数と分母 | 何が閉じる条件か／重複注意 |
|---|---|---|---|
| 最頻繁（1枠ごと） | 信頼Windows host・Muse | **45 priority action rows 未判定**：37 build comparison と8 additional bridge-witness。37=29生成差分＋8追加provider | #592固定順。actual final outputが既に同一identityで提供されればbuild省略。conditional witnessは素材差または既証跡未結合時のみ。pgfr_record4 consumer witnessは37のprovider後続内、追加4枠扱いしない。 |
| 最頻繁（1枠ごと） | 最終候補実務＋host | **251 remaining ordinary keys** の行単位final recipe/ZIP/依存等未結合 | 45と排反、合計296。全件一律CI不要。現在formal0/296。hint PG15/16のcore supplyとQ3C5、plpgsql_check5はここに含む。 |
| 最頻繁（依存ごと） | host | **final 28 edges 未結合**（20 central-provider actual final compare、8 selected SDK member） | 12 consumer keys：record4は37内、analyze4/timeseries4は8。timeseries ordinary SDK identity4は別の一般条件でありselected8へ加算しない。旧20辺成立はここへ足さない。 |
| 中（1版ごと） | host | **roaring actual final same-package load witness 5/5 pending** | seq24–28の内数。actual final ZIP＋所有実backend/loaded DLL before/after/SDK/roster＋fixed3/3はmaterial difference時；same-byteなら最小witnessのみ。pgfacetingへ同版差分波及判定。 |
| 中（共有原本ごと） | Muse供給→host | **5 SDK archives ＋3 source archives** の現final受領未確認。**+1既私的WinFlexのhost移送** | 9 unique shared host admission対象。WinFlex源実hash済を「供給未完新原本」にしない。SDK4 selected subsetの59 file verificationは5の内4。原本をconsumer枠数倍要求しない。9件は既受領/positive0と、私的再hash報告1件を分ける。 |
| 中（歴史原本ごと） | Muse供給 | **4 HTTP旧receipt原本照会または代替**、履歴採用 routeでは**3旧真正票re-hash** | PG19旧実approval一致済は含めない。旧原本が無ければ最終HTTP同版new bounded receiptに合わせる（seq30–33）、旧Runの再発行/旧SHA代用なし。 |
| 低（候補組立て・入口ごと） | 実務者＋Muse＋host | **1 actual final private candidate / execution lane**、66 distinct source choice paths | #584 53 +#585 8 +#587 4 +#594 7 −6同path=66；候補path数で、最終実体完了数ではない。#594は#587にstack。新しいexact private execution host / runner/manifest/body/recipe hash/approval未成立。旧public workflowは再利用しない。 |
| 低（包材規則／製品版ごと） | 実務者 | **Q3C 6 controls / 5版final対応ソースzip結合**、**plpgsql_check 5版finalラベル/包材結合** | ordinary251の内数。Q3C方針承認済のためowner待ちで止めない。#582対応ソース実装/notice検証、#593 metadata proposalの実候補適用/正規license再照合。調査済み旧5個を未完扱いしない。 |
| 最低（一括） | owner | **1 最終正式判断 batch**、正式化は0/296のまま | Q3C先行方針は解消済、現段階で追加権利質問無し。actual evidence/正式scopeが揃った後に正式採用・公開、署名、merge、repo切替等を別明示確認。外部通信/scope拡大や失敗raw照会は今は要求しない。 |

同じ枠のbuild・SDK・依存・NOTICE・receiptは累積新規枠ではない。正式に結合されていない296キーの原簿と45優先actionは別軸。実際の変更を確認しない限り「296回の再Run」も「45回ちょうどの再Run」も示さない。

## 3. Muse供給分の固定原本（原本内容をpublicに載せない）

### 同版whole SDK 5（4 selected SDKの上位集合）

#592に記載された各SDKの実固定`ci/pin.json` Git blob 5/5を独立再読し、URL・サイズ・SHA・entry count一致。公式版/正確な入手元は下表、HTTP/新原本ネット取得は実施していない。原本は手持ちprivate exact fileを優先し、元源の再GETが必要なら信頼host取得経路の個別許可を先に確定。汎用egressを与えない。受け渡しは許可済みprivate vault/検証済みtransfer、trust host所有local regular absolute file、既定ACL・read-only source・fresh owned copy-check。実SDK raw ZIP/CRC/member roster hashと実postgres/import lib/selected libpq等を受領後個別検証。**現在final実原本5/5未結合（その内#590の4原本0/4）**。

| PG / 原本名 | 原本bytes | SHA-256 | exact公式取得元 | 期待entry |
|---|---:|---|---|---:|
| 15 / postgresql-15.20-4-windows-x64-binaries.zip | 376,090,444 | `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911` | [EDB exact ZIP](https://get.enterprisedb.com/postgresql/postgresql-15.20-4-windows-x64-binaries.zip) | 21876 |
| 16 / postgresql-16.16-4-windows-x64-binaries.zip | 378,074,150 | `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96` | [EDB exact ZIP](https://get.enterprisedb.com/postgresql/postgresql-16.16-4-windows-x64-binaries.zip) | 21980 |
| 17 / postgresql-17.12-4-windows-x64-binaries.zip | 386,261,230 | `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08` | [EDB exact ZIP](https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip) | 22222 |
| 18 / postgresql-18.7-4-windows-x64-binaries.zip | 389,514,203 | `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347` | [EDB exact ZIP](https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip) | 22285 |
| 19 / postgresql-19.0-4-windows-x64-binaries.zip | 68,540,492 | `f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80` | [EDB exact ZIP](https://get.enterprisedb.com/postgresql/postgresql-19.0-4-windows-x64-binaries.zip) | 4527 |

### local source four objects（新規供給3、既保全WinFlexの移送1）

#594 exact digestを維持し、今回公式public release/ディレクトリ**サイズメタデータのみ**照会。PG source actual archiveは読んでいないため固定pin・size期待と現実ファイル実rehashは区別する。必要memberの実size/SHAが未記録のものはhost verifierのactual receiptで記録し、許可前に捏造しない。

| 原本・版 | 期待size B（取得元メタデータ） | SHA-256 | 公式入手元・消費枠 | 現状態 |
|---|---:|---|---|---|
| win_flex_bison-2.5.24.zip | 1,042,625 | `39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505` | [固定origin](https://github.com/lexxmark/winflexbison/releases/download/v2.5.24/win_flex_bison-2.5.24.zip) / TLE5＋hint17–19の3 | private実rehash既済／host transfer+positive未済 |
| postgresql-15.20.tar.bz2 | 23,930,664 | `30e65cbbb771a39b553ed2df7e65622e65647aed55dbc19bd0fe853ff0a08442` | [固定origin](https://ftp.postgresql.org/pub/source/v15.20/postgresql-15.20.tar.bz2) / pg_hint_plan/15.20 | 原本未供給・host positive未済 |
| postgresql-16.16.tar.bz2 | 25,628,437 | `9d5cd8633043b75740d5d59749c6b7365e6aeb53c47098b1a5e80bb18f87881a` | [固定origin](https://ftp.postgresql.org/pub/source/v16.16/postgresql-16.16.tar.bz2) / pg_hint_plan/16.16 | 原本未供給・host positive未済 |
| curl-8.24.0.tar.gz | 4,534,211 | `879678355aba249bff88332d297dae28c606dbd435720faa52d166c2abf15ef4` | [固定origin](https://github.com/curl/curl/releases/download/curl-8_24_0/curl-8.24.0.tar.gz) / HTTP5 | 原本未供給・host positive未済 |

- WinFlexBison2.5.24 GitHub asset ID30328979、公式size1,042,625一致（API digest null、Muse元byte実rehash報告済）。必要 `win_flex.exe` root 569,344B SHA-256 `d370f1880fd7606325aefdf1bc10a0023187d63eb70455630550b609ff06cc46` I386。hint はruntime generator version2.6.4＆既flag、TLE固有フラグと混同しない。
- PostgreSQL source 15.20 tar.bz2 size23,930,664 は[公式index](https://ftp.postgresql.org/pub/source/v15.20/)表示。SHAは#594既固定値、別公開.sha256取得は今回不能。16.16 size25,628,437 は[公式index](https://ftp.postgresql.org/pub/source/v16.16/)表示、[公式SHA checksum metadata](https://ftp.postgresql.org/pub/source/v16.16/postgresql-16.16.tar.bz2.sha256)は固定pin一致。いずれもarchive本体を取得/rehashしていない。PG15 queryjumble.c、PG16 queryjumblefuncs.c/queryjumblefuncs.funcs.c/queryjumblefuncs.switch.c の指定member exact actual hashesを検収。
- curl8.24.0 公式 release asset854168707（[release](https://github.com/curl/curl/releases/tag/curl-8_24_0)）のsize4,534,211とdigestメタデータが#594既固定SHAと一致。COPYING SHA `82f2f4427d6545ee5aaac4f0b80428da6cc8ba41c2cf5da3a03680ec327b9681`、CMakeLists actual hash、固定Schannel-only/ static既条件。同原本のfive buildsへの共有、外部HTTP/TLS許可とは別。これらを#594 supply-lockのnull sizeに対する**補足metadata**として使用する。実受領前に古いコードの厳格比較を弱めない。

### HTTP歴史証拠4（新package4と同一ではない）

GitHub exact API404済。権限ある private preservation vault、old VM download、backupで #589 exact locatorを用い「原ZIP whole SHA/sole readback bytes/hash/CRC」を先に照合。抽出readbackだけ一致は detached-only、旧ZIP保全とは区別。以下は過去の歴史IDと一致条件、期限切れ旧Runを再実行せず、本物の別保管先のみを照会。原本が戻らなければ、供給された新最終package付きのbounded local witnessを一度新規で取得し、新ref/HEAD/approval/Runの別証跡にする。

| PG | 元PR/Run・artifact ID | ZIP B / SHA-256 | readback B / SHA-256 | 旧approval rehash |
|---|---|---|---|---|
| 15 | #41 / 51508591701 / 17735064388 | 4422 / `ec335c12b04fa0f4af9fdc17a1261d9a528b4009d36a6f3e675613ed1ca9b83e` | 22598 / `4cec05ff83768cf37d57ac4db7dd4f6ed548e964f24675ed43c8727d216f7a23` | 実元票未照合 [pointer 9449a6867934d2ed6f0c4ba9abd44bba545594b457e402e263e979459ff0c023] |
| 17 | #40 / 51506596832 / 17735951275 | 4410 / `5746c04412861b4b88aaf3fc6009b0e0eb8e44d09d1c1157f146c76218a12a8b` | 22600 / `8b3e101f84e0796093afc242ef40edd70770bbef2f008113e8b796f265bff9f5` | 実元票未照合 [pointer e873f11bc57d94c721d34932489388b9e6206b10800b7b5a7b2aed325ef51595] |
| 18 | #39 / 51504948644 / 17734113157 | 4400 / `739af1895baeb66dc6f7232223877f0f5cfea7eb0d59958bdc55ef870e853910` | 21861 / `2e3d777cb727d3cba011c25445be62185ae71a76b5e0ee4dd5ba4299a18b8cd3` | 実元票未照合 [pointer 672d8bf9f3a59c9ceb34cc9b425940ef77f44447328b0fa0ba480f8dd3218150] |
| 19 | #42 / 51509721279 / 17737465801 | 4450 / `928f2fcd0edcecd676555964cad2a2e215c0b179c02723a1c2ac238bdf568a2c` | 22620 / `33794d606188afe42a4fc2da343a44da4b66a79e403570a6264a268c42c1b614` | 既往MATCH（再供給要求なし） |

PG15/17/18のold approval JSONサイズは未測定、元ファイルのactual bytes・SHA一致が必要（公開しない）。新receiptが必要になった場合の新真正票は当該新frameに対する別真正元票であり、過去pointerの置換は不可。旧原本回収/代替は失敗診断修復件数ではない。

## 4. 信頼hostだけで実施可能な受入と単一枠順（今は禁止）

- #584/585/587/594のsource候補は66 distinct paths、#594が共有runnerとhint/http adapter+manifestを上書き候補化する。#587/594のprivate runner 10-anchor移植と既`DEPENDENCY_RUNTIME_HOLD`・license guardを維持、全枝一括merge不可。正式/公開されていないprivate full treeを実際にmaterialize、全slot/manifest+patch/helper/recipe/provider/NOTICE/packaging identityを固定。#593 plpgsql_check packageInfo label実務訂正候補も診断済み旧バイト証跡を保持し別selected diffとして管理。Q3C six-control実装は#582 designに沿い、同runner等の重複pathの整合を別に取る。
- 9 shared originalsのhost positive admission前はno-build。#587 `verify-winflex-local-original.py`、#594 `verify-final-local-tar-original.py --kind pg-core --pg-version <15.20|16.16>`／`--kind curl` をactual local original指定でstatic-only、actual SHA/size/member/CRC/安全パスを記録。SDK5もsame-major whole archive/member pinsをactual hostで照合。toolchainを実行しないpreflightと、将来のsingle-slot actual tool/scanner/compiler/SDK/owned isolation証明を分ける。
- 実行入口は#592の **未作成new private one-slot diagnostic workflow**。個別exact repoID/visibility/ref/head/manifest hashes、actual supplier/SDK、fresh genuine approval raw rehash + <=900s capsule、attempt1、queue/branchRun0、個別approved local inputs、existing LocalService/owned path/ACL/firewall/cleanup、public output・GET・正式処理なし。旧 public matrix/固定scope workflowは再利用できない。現在ここに実入力が無いのでGOは発行しない。
- 下記の同版原本とactual candidateが揃った後、Museのみが別途承認された単一枠を開始できる。priorityの小さい順、独立供給不足の枠はHOLDのまま他独立枠へ進める。conditional build/witness follow-upは別fresh approval、合否/cleanup/実物hash/保全を判定後次へ。詳しくは `conditional-single-slot-order.csv`（45個のplanned scope, source ref/commit・SDK/旧供給hash・依存・witness policy）。未来のHEAD/approval/final artifactはnilで、判明次第actual valuesを埋める。

| 段階 | #592 planned sequence | 解消後の動作 |
|---|---|---|
| 1 final-ten anchor+残版 | 1 TLE17 → 2 RUM16 → 3 TLE19 →4 RUM19 →5 TLE15 →6 TLE16 →7 TLE18 →8 RUM15 →9 RUM17 →10 RUM18 | actual final-ten source/SDK/patch/generator/output比較。変更/旧証跡未結合でのみ当該fixed canary（RUM35/35+51/51、TLE10/10+bounded policy lifecycle）。 |
| 2 providers | 11–14 cron16/15/17/18 →15–19 partman16/15/17/18/19 →20–23 record16/15/17/18 | actual same-major output/SDK/member。record4のfinal dependency witnessを各provider frameの後に条件付きで入れる。 |
| 3 other generation | 24–28 roaring16/15/17/18/19 →29–33 HTTP16/15/17/18/19 →34–36 hint17/18/19 →37 bigm15 | final同一package/owned DLL（roaring5）、HTTP4歴史回復or新final local、既固定generator/CMake。hint PG15/16はordinary251でcore供給後、ここに未承認新規2枠を加算しない。 |
| 4 additional consumer bridges | 38–41 analyze16/15/17/18 →42–45 timeseries16/15/17/18 | same-major actual provider+SDK known、28 edgesのruntime join・bounded proofのみ、material scope変更を推測しない。 |
| 5 ordinary 251 keys | 後続・実効recipe/actual install/notice/依存比較後に必要範囲のみ編成 | Q3C source package5、plpgsql_check metadata5も静的/包材 closureから。自動251 CIを計画しない。最終採用原簿296のevidence join別。 |

失敗時の扱いは#592契約/次の予行PRと整合。wrong pin/receipt/authority/queue/isolation/cleanupはfail closed HOLD、raw未承認取得なし、旧Run再実行/IWRフォールバック/expected書換えなし。実source/generator/runtime差は診断範囲を保ち最小再検証。全正式0維持。

## 5. 技術的なQ3C closureと最終owner判断

#582の既設計（segasai/q3c v2.0.6 commit `36a237667878cb8e8ece5fe98cc0d703cb056a28`、COPYING 17,992B SHA `32b1062f7da84967e7019d01ab805935caa7ab7321a7ced0e30ebe75e5df1670`）はsource/corresponding-source経路の技術前提として使用する。6 controlsは .gitattributes、workflow、THIRD-PARTY-NOTICES、adapter、invoke-central-build、q3c-corresponding-source の実装と実配布対応検証。#582旧PG16 benchmarkの同梱source 1,531,236Bは歴史測定値、最終対応ソースhashを代用しない。5版対応source/NOTICE/実生成DLL各同一性要証明。現在新たな方針確認は不要、正式収録/公開/署名は別確認。

plpgsql_check #593の真LICENSE SHA `4a809aded5299bdab8903901a1a06bf1cafc6fec8bb4cd803b0389fc8333fe1f`/1,333B と old package 5元物同一は済。実際のfinal package label/NOTICE/whole ZIP/SBOMは未生成、5版のmetadata package照合のみ残。実質矛盾する新権利条件が現れたときだけownerへ。実buildや最終採用を現時点で承認済と扱わない。最終一括判断までは正式0/296。

補足JSONに原本一意ID・ exact bytes/SHA・origin、個別旧receipt pointer・順番・現null字段を保持。私的原本、ログ、生approval本文、private path/credentialを公開しない。
