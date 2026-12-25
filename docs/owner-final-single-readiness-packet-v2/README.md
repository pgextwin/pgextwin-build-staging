# オーナー最終判断パケット（実務・供給／外部待ち切り分け、準備のみ）

**診断296/296・失敗修正待ち0・正式0/296。** #597/#605/#607の既存最終intentを#608 ORDER-01・#609～#614までの成果で更新する一票。実確定を増やさない。新しいgate・条件・合否基準を作らず、承認・formal実行を先取りしない。固定ドラフト資料46点を実読戻し、主要件数/actual null等の18/18照合一致。

## 1. 一覧：今の手番・次に必要な具体入力（分母は別単位、合計不可）

| 実項目 | 実数／供給非依存準備 | 区分・手番 | 具体的な次入力（正本） |
|---|---|---|---|
| clean新repo ID | **0/2**、役割・作成直前票2/2 | Ownerの正確なprivate作成範囲の別許可→Muse/管理者 | 一時Private名の実可用性、正式名・旧ID確認、別ID2件、approved clean main/tree、既存reviewed設定/App/環境の実readback。旧実保全・実rollback tuple、最終明示承認は後段。#597/#605/#607。404を空き名にしない |
| 信頼Windows host原本 | **0/9**、tracking9 | **Muse供給＋host受入** | 下記固定9原本の実object、raw archive/member/CRCとactual receipt SHA、正規local transport/ACL/owned copy/post-use・trusted isolation。WinFlexは私的再hash済を移送する1、他8は供給待ち。#595/#598/#606 |
| 優先action | **0/45**、準備45/45 | **実候補作成＋Muse個別真正票・単一枠確認** | 実private完成tree（選択67 pathはまだin-memory）とactual exact recipe/source/SDK/toolchain/NOTICE、実標準one-slot workflow ID/ref/HEAD/blob/schema、実frameと保存元approval JSON再hash。実最終ZIP/inner/install roster/Run readback/cleanupの比較。#592/#603/#604/#606 |
| 依存bridge | **0/28**、準備28/28 | **依存元／消費側の実最終byte供給** | same-PGのproviderとconsumer actual package、producer readback＋true approval＋正常停止・保全、実前後member map、8 selected SDK辺の実raw SDK receiptとmember roster/count。#590/#598/#603。consumer own package欠落時はwitnessをbuild-onlyへ置換しない |
| NOTICE最終ZIP閉包 | **0/83**、source準備83/83 | **実最終ZIP待ち** | 全83の実final ZIP、33固定source path／163 delta membershipと全必要NOTICE/license/provenance、配布包材と同一SHA/SBOM/checksum。#601。旧実package referenceは正式closureでない |
| Q3C同一build対応source | **0/5**、layout5/5 | **実標準route＋実同一build成果物待ち** | 正規route（既存6 controlのうち1未成立、#602で標準workflow2 path未確認）、固定source/実生成コンパイルinput、built DLL＝owned installed DLL＝final ZIP DLL、対応source ZIP・source/license/NOTICE/rebuild内容・同一build実証。#582/#600/#602。GPL収録・対応source同梱の方針は承認済み、再決裁不要 |
| plpgsql_check | **0/5**、metadata rehearsal5/5 | **実final package／新SBOM待ち** | 原LICENSE/README保持・誤labelのPACKAGE-INFO/manifest表示補正、実5 ZIP、fresh Syft/SPDX/checksumsとactual source/license/registry asset結合。#593/#599。旧SBOM流用やNOASSERTIONの推測置換なし |
| roaringbitmap実ロード | **0/5**、witness準備5/5 | **実final同一package＋owned runtime待ち** | 実final install roster/DLL/SDK/recipe、same owned backend PID/creation time・LocalService・postgres.exe/loaded DLL bytes/SHA before/after・正常停止/cleanup。material差があれば既定3回帰ケース＋同一witness。#586/#589。#455旧3/3/保全とfinal実ロードは別 |
| SEO外部施策 | **0/6**、準備6種 | **正式公開後の外部操作待ち（独立した個別許可）** | 正式canonical URL/robots/sitemapと正規property、Search Console/Bing実送信結果、実CLI1.0 URL/版/x64/hash/実manifest/適正listing確認（winget/Scoop）、awesome-postgresの正規掲載先、Analytics最小privacy設定/実receipt。#610。実account IDやキーをここに収めない |
| 正式package結合 | **0/296**、診断296/296 | **実output＋最終Owner intent 1件** | 実採用row roster・新ID/tree/最終recipe、final ZIP/DLL/SQL・assetID/hash/size・packagingRevision・SDK/dep/NOTICE/対応source/SBOM/provenance/真正票。実registry/署名root/fixed feed/CLI1.0/site/profile、旧実bytes/署名と復旧tuple、exact許可スコープ。#577/#596/#597/#605/#607/#608 |

**区分の解釈：**
- 今すぐOwnerに求める新規回答はない。clean私的作成のexact範囲は今は禁止、正規許可の後だけ実ID読戻し。最終一括意思確認は**実承認0/1**。個別frame/Muse真正票や各外部施策の個別実行許可とは別。
- 技術実務は共有原本とactual private候補・標準workflow、実出力を揃えてから進行。表の0値を準備完成で減らさない。SEOは正式公開の**後**でありpreformal acceptanceの前提にしない。外部操作・上流回答を現段階の追加ブロックにしない。
- 45＝生成29＋追加provider8＋追加consumer8、通常251。dependency28＝中央provider20辺＋selected SDK8辺。SDK通常timeseries4は28外、pgfr_record4のconsumer witnessは既provider行に含む。9共有原本は各slotに加算しない。#606の82＝45 primary＋37 conditional witness、actual入力0、CI件数でも独立action行数でもない。
- NOTICE83＝優先22＋通常61。Q3C5とplpgsql_check5は通常251内でNOTICE83対象と交差0。roaring5はpriority/NOTICE両方の内数。HTTP旧4は5 HTTP優先/NOTICE枠内（旧原本の私的正規回収または同版新final-local witness #589、外部TLS/full suiteなし）。いずれも新規枠ではない。#577期限優先360件は359保全／報告＋1superseded不要、失敗raw7未取得は別。296正式採用台帳の個別actual bindingを代用しない。

## 2. Museが用意する固定9原本（原本metaのみ、今は取得・実host受入なし）

| ファイル | bytes | SHA-256 |
|---|---:|---|
| postgresql-15.20-4-windows-x64-binaries.zip | 376,090,444 | `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911` |
| postgresql-16.16-4-windows-x64-binaries.zip | 378,074,150 | `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96` |
| postgresql-17.12-4-windows-x64-binaries.zip | 386,261,230 | `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08` |
| postgresql-18.7-4-windows-x64-binaries.zip | 389,514,203 | `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347` |
| postgresql-19.0-4-windows-x64-binaries.zip | 68,540,492 | `f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80` |
| win_flex_bison-2.5.24.zip | 1,042,625 | `39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505` |
| postgresql-15.20.tar.bz2 | 23,930,664 | `30e65cbbb771a39b553ed2df7e65622e65647aed55dbc19bd0fe853ff0a08442` |
| postgresql-16.16.tar.bz2 | 25,628,437 | `9d5cd8633043b75740d5d59749c6b7365e6aeb53c47098b1a5e80bb18f87881a` |
| curl-8.24.0.tar.gz | 4,534,211 | `879678355aba249bff88332d297dae28c606dbd435720faa52d166c2abf15ef4` |

固定取得元、SDKのserver/import libraryおよびentry/member roster、WinFlex inner exe、core2/curlの必要memberは既存#595/#598に一致するmachine-readable票を併記。WinFlex original私的再hash済でも信頼Windows host上の実受入は0/9。SDK5＋source3＋移送1を、次の供給の手番としてそのまま扱う。正規local raw receiptを取得し、既存#606形式で実frameへ引き渡す。新GET、PATH代用、古いartifact代替なし。

## 3. 最後のOwner意思確認（1票、未提示・未選択）

準備資料が揃った時に、既存#597/#605の問いを一度だけ提示：**実証できた正式枠と実新旧ID、切替対象操作・公開/署名範囲・復旧可能性を明示したうえで、どの範囲を実行するか。** 今は不明欄を埋めず新しい承認を求めない。とくに#608 ORDER-01の既定解釈を適用：正式名依存の署名/外部readbackを承認前に実施させない。事前に成立可能な実候補・権限・旧復旧tupleを揃え、残る正式名依存の項目/手順/完了判定をintentへ明記→明示許可→その範囲で実行→独立実証→許可済み下流route。失敗時は既定rollback。新たな署名要件・条件は追加しない。

| 選択肢 | 内容 |
|---|---|
| A 全成立範囲を切替 | 全296で実証成立なら全296。actual新旧ID/名前/ref/visibility、採用枠とartifact署名、具体許可操作を特定した状態で推奨。実証前の一括承認ではない |
| B 明示の限定切替 | 成立済み枠だけ・不足枠や限定機能明示、同一新scopeでregistry/feed/CLI/siteを再投影。296を正式計上しない |
| C 延期 | 現在の状態。旧公開を維持、準備のみ。未成立を正式化しない |

最終intentへ必要なactual入力：**選択枠と範囲／両新旧ID・名前・権限・実保全／actual candidate recipe-source-package・asset metadata・NOTICE/対応source・SDK/provider/真正票／新信頼root・実feed/CLI/site・正式名依存の残工程／真正の旧rollback tupleと実操作のscope**。現時点で値を作らない。旧release APIのmetadata一致やimmutable=falseから旧byte/復旧成立を推定しない。削除、課金、改名・visibility変更、署名・正式公開その他の外部操作は別の明示許可なしには行わない。

Q3CのGPL適合収録＋対応source同梱は既決定であり追加Owner質問を作らない。plpgsql_check表示補正も実務。未知「4ゲート」は#607で照会終了（名称0/4・pass null）、既存7/旧12から再割当しない。

## 4. 公開後の外部待ち（既存順序、別作業）

正式公開＆正規匿名readback → SEO6種とPGPORT **両方** → exact個別許可後の上流新規連絡。PGPORTは#609の六rows/15432候補等のoffline準備であり、実Windows host/bind/startはいずれも0。正式公開後に既存の実観測（IPv4 TCP dynamic/excluded range・占有/owned context）と許可された同一対象で検証し、今は実コード変更・bind/startなし。SEO6は実外部操作0、既存property状態未確認。#610/#612/#613/#614上流79＝許可54＋貢献25、既監視6は54内、同定73（先のlive71＋既記録2）、未知6は全探索終了・追加照会0、承認0/送信0。非公開の対象・宛先・本文を出さない。既返信監視は従来read-onlyのまま。新しい外部返事待ちを作らない。

**結果：** 一票更新、実Owner承認0/1。上表のactual 0/分母すべて不変。詰まりは既存の実host9・実private候補/標準workflow・actual最終出力/依存/NOTICE/対応source/witnessと、正規新ID・最終明示権限待ちのみ。正式公開前にSEOを必須化せず、将来の具体的な操作時だけ別の許可。現在追加のご回答・照会は不要。正式収録、公開、署名、マージ、dispatch、上流連絡、SEO実施、repo操作/課金、実Windows実行なし。
