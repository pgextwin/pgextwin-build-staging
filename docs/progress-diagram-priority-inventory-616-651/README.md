# 優先度順・横バー進捗票（#616–#651 固定スナップショット）

2026-12-25 21:54 JST のオーナー指示（増減に応じ項目更新、優先度順・横バー維持）を反映する資料。自身の staging PR #616～#651（36件）の固定HEAD・既存記録からのみ作成。実外部アクセス、原本取得、実runtime、署名、正式収録、公開、マージ、dispatch、repo操作なし。これは資料であり、実進捗や条件を変更しない。

**診断 296/296 枠（63拡張）・失敗修正待ち 0 枠・正式結合 0/296 枠：不変。**

## 1. 現行の図に残す／追加する優先度順項目

- P1：誤受入防止の実欠陥修正。既存修正済テストは完了欄へ。独立した署名運用異常の次回確認を別記。
- P2：正式結合に直結する実検証、原本・実候補・真正票・最終出力。実行順序は #604/#608/#615 の既定順、表示順位自体は新gateでない。
- P3：その他validator、正式公開後の施策。正式公開最終確認→SEO施策・PGPORT guard→個別承認後の上流連絡。非収録やparityは独立feature。
- バーは各行の分子/分母を16目盛に近似した表示。数字が正。集約・部分集合・準備・実証・旧観測は各行独立で、合算しない。旧実測を新最終実測にしない。
- 担当は既存作業実績とMuseの確定手番。実統合・包装・管理者の担当者が一意でない箇所は未確認と記載。agyは明示されたQ3C source供給設計を担当。オーナー最終決定はMuseの受付権限とは別。

| 優先 | 図の扱い | 項目 | 実数・単位 | 証拠の種類 | 担当レーン | 直近根拠PR | 次の具体入力／作業 |
|---|---|---|---|---|---|---|---|
| P1 | 追加 | 定時署名の次回正常完了確認 | 0/1 ░░░░░░░░░░░░░░░░ 後続新規Run確認 | 未確認の後続確認 | dot・Muse | [#643](https://github.com/pgextwin/pgextwin-build-staging/pull/643) | 既記録は20:41 JSTのpg_textsearch PG17 attest timeout。次の自然な定時attempt1の完了・元認可とpin・新しいclaims確認待ち。既存Run再実行なし。修正案採否・実適用未確認。 |
| P2 | 追加 | 既存HOLD分類6件（実閉鎖） | 0/6 ░░░░░░░░░░░░░░░░ 既存分類 | 集約表示・非加算 | GeminiアプリTask・dot・Muse | [#650](https://github.com/pgextwin/pgextwin-build-staging/pull/650) | 1 owner・2 data・1 implementation・2 live。分類と6/6静的検証は完了。実閉鎖には既定入力と承認が必要。 |
| P2 | 維持 | 信頼Windows host原本実受入 | 0/9 ░░░░░░░░░░░░░░░░ 原本 | 実受入 | Muse・dot・GeminiアプリTask | [#644](https://github.com/pgextwin/pgextwin-build-staging/pull/644) | 8新規原本＋保全済WinFlex移送1。実9原本の版・size・SHA・memberと受入receipt、所有host・隔離。#639静的6/9、3はPG15/16 core sourceおよびcurlの内部member pin不足。 |
| P2 | 追加 | 実private最終候補の組立 | 0/1 ░░░░░░░░░░░░░░░░ 候補組立 | 実候補（供給未観測） | dot・Muse | [#645](https://github.com/pgextwin/pgextwin-build-staging/pull/645) | #595 actualPrivateCandidateAssembly=1 pending。実private選定tree・最終adapter/recipe/source/NOTICE、実標準単一枠workflow。作成・組立実担当は未確認。私的準備に置換しない。 |
| P2 | 維持 | 優先アクション実判定 | 0/45 ░░░░░░░░░░░░░░░░ 優先行 | 実判定 | dot・GeminiアプリTask・Muse | [#647](https://github.com/pgextwin/pgextwin-build-staging/pull/647) | 実private候補/full reviewed tree・標準単一枠workflow（実装担当帰属未確認）、実原本、真正票、Muse単一枠dispatch/Run、実結果の既定判定。 |
| P2 | 追加（優先45内の明示） | 生成差分29枠の最終出力比較 | 0/29 ░░░░░░░░░░░░░░░░ 優先枠 | 実最終比較 | dot・Muse | [#648](https://github.com/pgextwin/pgextwin-build-staging/pull/648) | 実最終build ZIP、実際の生成物・install roster・現recipe/SDK、該当真正票とRun。旧29/29実保全比較は準備根拠のみ。 |
| P2 | 維持 | 依存bridge実最終閉包 | 0/28 ░░░░░░░░░░░░░░░░ edge | 実最終依存 | dot・GeminiアプリTask・Muse | [#649](https://github.com/pgextwin/pgextwin-build-staging/pull/649) | 20中央provider辺：同版最終inner SHA、provider install map、consumer runtime before/after・真正票。8 SDK辺：実whole SDK receipt、実member before/after・runtime真正票。旧timeseries4 runtime maps欠損（8中央辺）。 |
| P2 | 維持 | NOTICE最終ZIP閉包 | 0/83 ░░░░░░░░░░░░░░░░ 枠 | 実最終ZIP | GeminiアプリTask・dot・Muse | [#639](https://github.com/pgextwin/pgextwin-build-staging/pull/639) | 実同一buildの83 final ZIP、完全NOTICE/license roster・sidecar/SBOM/producer結合。#628 exact component checker。実包装担当未確認。 |
| P2 | 維持 | Q3C GPL対応source pack・実最終結合 | 0/5 ░░░░░░░░░░░░░░░░ 枠 | 実最終ZIP | agy・dot・Muse | [#640](https://github.com/pgextwin/pgextwin-build-staging/pull/640) | 上流固定source、最終対応source pack、同一build/language/SDK/最終DLLの証跡、実標準route・各ZIP同梱、実生成/検証。GPL条件で収録し同梱する方針は承認済。 |
| P2 | 維持（未成立1） | Q3C既定control（私的準備） | 5/6 █████████████░░░ control | 部分準備 | agy・dot | [#640](https://github.com/pgextwin/pgextwin-build-staging/pull/640) | 実標準route結合の1条件。5/6準備は actual final0/5と異なる。 |
| P2 | 維持 | plpgsql_check最終metadata結合 | 0/5 ░░░░░░░░░░░░░░░░ 枠 | 実最終結合 | dot・Muse | [#651](https://github.com/pgextwin/pgextwin-build-staging/pull/651) | 実最終ZIP、訂正済み表示と実LICENSE/README、SBOM/manifest/recipeの同一物証跡。changedなら既定retest。#651 strict reader適用。 |
| P2 | 維持 | roaringbitmap最終同一package実DLLロード証跡 | 0/5 ░░░░░░░░░░░░░░░░ 枠 | 実最終runtime | dot・Muse | [#589](https://github.com/pgextwin/pgextwin-build-staging/pull/589) | 実最終packageのDLL SHAと同一PostgreSQLプロセス内owned module load/runtime witness、真正票、正常cleanup。#455旧3/3は代用不可。 |
| P2 | 維持 | HTTP旧readback原本回収・代替実証 | 0/4 ░░░░░░░░░░░░░░░░ 版 | 実供給/代替 | dot・Muse | [#589](https://github.com/pgextwin/pgextwin-build-staging/pull/589) | 既私的保管の旧4 readback実bytesまたは同一pin新最終packageの既定bounded route検収・真正票。同一診断範囲だけ。旧公開artifact404を再照会しない。 |
| P2 | 維持 | clean Build / Catalog 実新リポID | 0/2 ░░░░░░░░░░░░░░░░ repo | 実repo | Muse・dot | [#607](https://github.com/pgextwin/pgextwin-build-staging/pull/607) | 実名・可視性・初期設定・新IDのオーナー最終確認後、承認された操作・実ID読戻し。 |
| P2 | 維持 | 正式操作のオーナー最終一括確認 | 0/1 ░░░░░░░░░░░░░░░░ 確認 | 実承認 | Muse・dot | [#615](https://github.com/pgextwin/pgextwin-build-staging/pull/615) | 実候補・正式署名/公開範囲・新ID/旧切替とrollback・禁止事項を提示して明示承認。Q3C GPL方針の既承認とは別。 |
| P2 | 維持 | 正式結合 | 0/296 ░░░░░░░░░░░░░░░░ 枠 | 正式実結合 | Muse・dot | [#650](https://github.com/pgextwin/pgextwin-build-staging/pull/650) | 正式同一成果物・実承認・新ID紐付け・必要な実検収とオーナー明示操作承認。今回作らない。実統合作業担当未確認。 |
| P3 | 追加 | PGPORT実host観測・bind/start | 0/3 ░░░░░░░░░░░░░░░░ 実観測 | 実Windows検証 | dot・GeminiアプリTask・Muse | [#645](https://github.com/pgextwin/pgextwin-build-staging/pull/645) | 正式公開最終確認後、信頼hostのnetsh除外範囲・所有loopback予約/bind・PostgreSQL start/stopの実証。15432候補を機械的保証としない。 |
| P3 | 追加 | PGPORT実経路へのguard適用 | 0/1 ░░░░░░░░░░░░░░░░ 実装項目 | 実適用 | dot・GeminiアプリTask・Muse | [#645](https://github.com/pgextwin/pgextwin-build-staging/pull/645) | 正式公開最終確認後、実経路に既定guardを適用、actual standard route/metadataの読戻し。実装配布担当未確認。 |
| P3 | 維持 | 外部SEO施策実施 | 0/6 ░░░░░░░░░░░░░░░░ 施策 | 実外部操作 | Muse・dot・GeminiアプリTask | [#621](https://github.com/pgextwin/pgextwin-build-staging/pull/621) | 正式公開最終確認＋個別に許可されたSearch Console、Bing、winget、Scoop、awesome-postgres、Analyticsで実receipt。 |
| P3 | 維持（承認・送信分離） | 個別上流連絡の承認 | 0/79 ░░░░░░░░░░░░░░░░ 連絡行 | 実個別承認 | Muse・dot・GeminiアプリTask | [#624](https://github.com/pgextwin/pgextwin-build-staging/pull/624) | SEO・PGPORT後、私的masterの該当宛先/内容・対象を確認して個別承認。旧watch6は継続、未同定6は新記録なしで再探索しない。 |
| P3 | 維持（承認・送信分離） | 個別上流連絡の実送信 | 0/79 ░░░░░░░░░░░░░░░░ 連絡行 | 実外部送信 | Muse・dot・GeminiアプリTask | [#624](https://github.com/pgextwin/pgextwin-build-staging/pull/624) | 各実連絡承認後のみ。73/79参照同定済み、残6探索終了。新規連絡0、許可取得の成否は separate evidence。 |
| P3 | 追加 | 非収録ページ既存表示カバレッジ | 13/29 ███████░░░░░░░░░ 項目 | 凍結済み旧公開記録 | GeminiアプリTask | [#633](https://github.com/pgextwin/pgextwin-build-staging/pull/633) | 6/16は既記録から補完可能・4/16候補scope判断・6/16未同定。実ページ差分・29件の正しい根拠が必要。外部lookupなし。 |
| P3 | 追加 | parity表示/検索4欠落の実装解消 | 0/4 ░░░░░░░░░░░░░░░░ 既存欠落finding | 凍結済み旧公開記録 | GeminiアプリTask | [#625](https://github.com/pgextwin/pgextwin-build-staging/pull/625) | Catalog parity field、CLI --parity、Website filter field、Website filter controlの実装・配備証跡。実装担当未確認。 |

実閉鎖と異なる「準備」「旧記録」「後続確認」も明示した 23 行（新規表示 8 行、ほか維持/分離）。横バーの分母を妥当な計量単位に限定した。実物がない項目の数は増やさない。

## 2. 図から外せる完了準備・探索終了

これらは独立準備の終了または探索の処置完了。対応する実判定/正式/公開項目が完了した意味ではない。未特定名称0/4は終了した照会であり、合否を定義していない。

| 扱い | 図の処置 | 項目 | 実数・単位 | 証拠の種類 | 担当 | 直近根拠PR | 留意 |
|---|---|---|---|---|---|---|---|
| 完了/終了 | 図の完了表示から外しヘッダ維持 | 診断済み全枠 | 296/296 枠 | 確定診断 | dot・GeminiアプリTask・Muse | [#651](https://github.com/pgextwin/pgextwin-build-staging/pull/651) | 修正待ち0、正式0/296別。 |
| 完了/終了 | 完了して外せる | 期限付き成功readback処置 | 360/360 artifact | 保全または置換済 | Muse・dot | [#577](https://github.com/pgextwin/pgextwin-build-staging/pull/577) | 359私的保全＋1 superseded不要。保全360とは言わない。 |
| 完了/終了 | 完了して外せる | host受入票準備 | 9/9 原本 | 準備 | dot・Muse・GeminiアプリTask | [#644](https://github.com/pgextwin/pgextwin-build-staging/pull/644) | 実受入0/9、静的member確認6/9。静的未確認3はHOST9行で保持。 |
| 完了/終了 | 完了して外せる | 優先行実行準備・固定root比較 | 45/45 行 | 準備 | dot・GeminiアプリTask | [#647](https://github.com/pgextwin/pgextwin-build-staging/pull/647) | 実判定0/45、82テンプレ実充足は未観測。 |
| 完了/終了 | 完了して外せる | 単一枠入力票テンプレート | 82/82 票 | 準備 | dot・Muse | [#606](https://github.com/pgextwin/pgextwin-build-staging/pull/606) | 45 primary +37 witness。新枠、新Runではない。 |
| 完了/終了 | 完了して外せる | 既保全旧build比較 | 37/37 旧枠 | 旧実原本比較 | dot | [#618](https://github.com/pgextwin/pgextwin-build-staging/pull/618) | 899 inner members。最終0/45・生成0/29と分離。 |
| 完了/終了 | 完了して外せる | 生成差分既旧原本再照合 | 29/29 旧枠 | 旧実原本比較 | dot | [#648](https://github.com/pgextwin/pgextwin-build-staging/pull/648) | 新最終29は未供給。 |
| 完了/終了 | 完了して外せる | 依存bridge検証準備 | 28/28 edge | 準備 | dot・GeminiアプリTask | [#649](https://github.com/pgextwin/pgextwin-build-staging/pull/649) | 実final0/28。旧実12 provider、12 consumerは別。 |
| 完了/終了 | 完了して外せる | NOTICE旧参照/固定source準備 | 83/83 枠 | 旧参照＋source準備 | GeminiアプリTask・dot | [#639](https://github.com/pgextwin/pgextwin-build-staging/pull/639) | #617既述旧公開ZIP・補完5、#628 dot保全subsetとは別。最終0/83。 |
| 完了/終了 | 完了して外せる | Q3C私的source pack layout準備 | 5/5 版 | 準備 | agy・dot | [#640](https://github.com/pgextwin/pgextwin-build-staging/pull/640) | 5 fixtures正規・26/26負例。実final0/5、control5/6は保持。 |
| 完了/終了 | 完了して外せる | plpgsql_check正規metadata準備 | 5/5 版 | 旧実物＋準備 | dot | [#651](https://github.com/pgextwin/pgextwin-build-staging/pull/651) | 旧5原本35 members、#651 28反例修正済。最終0/5。 |
| 完了/終了 | 完了して外せる | roaringbitmap実証条件準備 | 5/5 版 | 準備 | dot | [#589](https://github.com/pgextwin/pgextwin-build-staging/pull/589) | 実新最終5未観測。 |
| 完了/終了 | 完了して外せる | clean作成直前票 | 2/2 repo | 準備 | dot・Muse | [#607](https://github.com/pgextwin/pgextwin-build-staging/pull/607) | 実ID0/2。 |
| 完了/終了 | 完了して外せる | 最終確認票準備 | 1/1 票 | 準備 | dot・Muse | [#615](https://github.com/pgextwin/pgextwin-build-staging/pull/615) | 実承認0/1。 |
| 完了/終了 | 完了して外せる | 既存6 HOLDの静的被覆 | 6/6 分類 | 静的被覆 | GeminiアプリTask | [#650](https://github.com/pgextwin/pgextwin-build-staging/pull/650) | actual closed0/6。新gateなし。 |
| 完了/終了 | 完了して外せる | 署名timeout提案の回帰試験 | 53/53 test | オフライン回帰 | dot | [#643](https://github.com/pgextwin/pgextwin-build-staging/pull/643) | 19+34。実署名・適用・自然回復は未確認。 |
| 完了/終了 | 完了して外せる | SEO外部施策準備 | 6/6 施策 | 準備 | dot・Muse・GeminiアプリTask | [#621](https://github.com/pgextwin/pgextwin-build-staging/pull/621) | #621静的8779/8779。実外部0/6。 |
| 完了/終了 | 作業分類完了・調査バーから外せる | 非収録16不足の分類実行 | 16/16 不足項目 | 分類完了（補完未実装） | GeminiアプリTask | [#633](https://github.com/pgextwin/pgextwin-build-staging/pull/633) | 6補完可能・4scope HOLD・6未同定分類、既ページ13/29。 |
| 完了/終了 | 探索終了として外せる | 上流連絡参照探索処置 | 79/79 行 | 探索処置（同定73/79） | dot・GeminiアプリTask | [#624](https://github.com/pgextwin/pgextwin-build-staging/pull/624) | 73同定、6未同定のまま探索終了。承認・送信0/79。 |
| 完了/終了 | 照会終了として外せる | 未特定ゲート4件の照会 | 0/4 名称 | 名称未同定／合否未定義 | dot・Muse | [#607](https://github.com/pgextwin/pgextwin-build-staging/pull/607) | 名称0/4。合否未定義、件数だけ。照会済み再開なし、新gateなし。 |

## 3. 既存誤受入修正の進捗（試験単位・既完了。合計しない）

| PR | 範囲 | 既報の実結果 | 未実証境界 |
|---|---|---|---|
| #622・#626・#629・#632・#636 | runtime/bridgeの型、実frame・Run、独立producer、共有identity・install roster | #626 型30、#629 接続5、#632 20+3、#636 新規反例9/9 HOLD・正常fixture維持 | 実final dependency0/28、SDK原本0/4、旧実と合成fixtureは別 |
| #628 | NOTICE componentとsidecar閉包 | 旧11誤受入修正、fixture32/32。旧local subsetの17/36不変52/52 | 新final0/83、#617の旧公開83再取得なし |
| #633 | 16不足・45 priority | 旧反例6/6再現→厳格拒否、既実記録維持 | 実priority0/45、公開非収録ページ更新なし |
| #635 | 28 dependency/supply | 7反例修正、静的28/28 | 実final0/28 |
| #639 | data-missing | 6反例修正、静的162/165・partial3・実0/165 | 165は異種集約、host/priority/bridge/NOTICEに重複 |
| #640 | Q3C同一package/member roster | 旧7誤受入→正規5/5・負例26/26 | 実final0/5 |
| #641 | PGPORT read-only local worker entry | 新46拒否、lexical8、静的readback5拒否、旧実アンカー5+2 | 実host/port reserve/bind/start/workflow適用なし |
| #643 | 署名timeout限定retry | 53/53（19+34）; #638 patch変更なし | 新production適用、実署名、次回自然回復未確認 |
| #644 | standalone host root | 旧誤受入5、root拒否9/9、全60/60・旧12 readback | 実host0/9 |
| #645 | impl/live境界 | 旧8、修正12/12拒否、selftest18/18、38/83静的・45/83実環境待ち | 実live0、既定の後工程順序のまま |
| #647 | 優先45 root | 旧6、修正root拒否9、全62/62、未供給45 HOLD | 実0/45 |
| #648 | 生成29 root | 旧4、修正root拒否6、全72/72、旧29/29、未供給29 HOLD | 実新29未供給 |
| #649 | provider/SDK root | 旧6、修正root拒否8、全72/72、旧12/12、未供給28 HOLD | 実新28未供給 |
| #650 | 既存6分類被覆 | 旧8、修正12/12拒否、selftest20/20、静的6/6被覆 | 実閉鎖0/6 |
| #651 | plpgsql_check component identity/member/retest | 旧25誤MATCH＋3誤SAMEを修正25/25拒否＋3/3既retest route、実旧5原本35 members、既試験維持 | 実final0/5。追加レビューは切替指示で保留（新試験未実施） |

## 4. 重複・順序を誤らないための内数

- 優先45＝37 build comparison（生成29＋追加provider8）＋8 bridge witness。82票＝45 primary＋37 witness、実行件数ではない。依存28＝中央20＋SDK8、原本SDK4はhost9の内数。旧原本比較と実最終閉包を区別。
- NOTICE83＝優先45内22＋通常251内61。Q3C5・plpgsql_check5は通常251内。roaring5は優先45内、HTTP旧4はHTTP5内。生成29、NOTICE83、45、28、各5を足して296を超えるような図にしない。
- #631は旧41信号→重複排除15（うち6分類、別9）。#650 6/6被覆、実閉鎖0/6、owner1/data2/implementation1/live2。新しいgate数ではない。#639 165単位＝host9＋priority45＋edge28＋NOTICE83、静的162/partial3、実0。#645 83単位＝38静的＋45 live/private pending、実0。両者は異種集約・重複、正式slotに足さない。
- PGPORT #641の45 runtime検査行は優先45実判定と同一集合とみなさない。旧55432の現物5行、候補15432 in-memory、実変更0/5。#645のlive3・実適用1は別単位。#650が記録した分類は従来の正式→SEO/PGPORTの実行順序を変更しない。
- 上流79＝54許可取得型＋25貢献/報告。既監視6は54内。参照73＝48＋25。6件は未同定のまま探索終了で新規照会不要。承認0/79・送信0/79は同集合を別ステップで表示し、権利者の許可取得とは区別。
- 旧非収録ページ13/29、補完候補6/16、scope HOLD4/16、未同定6/16。候補19/29は未反映。既研究候補4とexternal CLI対応4を勝手に追加しない。
- 旧署名Run 51773065058 attempt1はPG17 attest timeout、512 jobs (510 success /1 failure /1 skipped)、以前の有効証跡は別。今回の新定時Run確認は実ログの再調査をしていない。#638/#643は提案のみ、正式0/296に加算しない。
- 原本保全は対象成功readback360の処置（359保全＋1旧RUM不要）。失敗raw7未取得、provider4、供給20は別枠。HTTP旧4は失効記録がある別対象。#455旧readback保全済みは最終同一DLL witnessではない。
- 実private candidate組立0/1は#595の既定1。実標準workflow未供給を別の件数に増やさない。選定overlayやdocumentファイル数を正式実物と置換しない。
- 未特定gate4は名称0/4、合否未定義、照会終了。再調査・任意のG0–G6抽出・新gateなし。Q3C GPL条件で収録し同梱する方針は既承認であり、正式操作承認0/1と混同しない。

## 5. 固定した根拠

全36 PRのHEADと7 JSON blobの読戻しを [progress-items.json](progress-items.json) に固定。新しい外部repo照会やlive更新はしない。主張が過去記録にしかない場合は凍結済み旧事実として記述し、実供給/担当不明は未確認のまま。既定操作制約（NO DISPATCH / NO MERGE / NO FORMAL / NO PUBLISH / NO SIGN）維持。個別詰まりはなく、共通の実原本、信頼host、実private候補・真正承認・実新最終出力の待ちを明示する。
