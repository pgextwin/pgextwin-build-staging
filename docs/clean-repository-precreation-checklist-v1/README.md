# clean新リポ2件 作成直前票／未特定4件の最終照合（準備のみ）

**NO EXECUTION / NO REPO OPERATION / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN / NO MERGE。** 診断296/296、修正待ち0、正式0/296。#605の準備を操作直前のチェックリストへ具体化する。#604のhost・単一枠計画を再実施しない。新規gate・新条件を導入しない。

## 1. 「ゲート4件」最終照合：未特定（件数のみ）で確定

- stagingの既存PR #1–605 **605/605** のtitle/body（7ページ）横断検索。明示的4件表現該当は#542・#604・#605。さらにGitHub索引5検索で一意7候補（#4/#542/#564/#565/#566/#604/#605）、候補の原文取得。#4は別extensionの単一枠、#542はRUMの設計Section 4、#564–566はRUM再buildの範囲、#604/#605は既に未特定と述べるのみ。いずれも今回の4件の定義元ではない。直後の並行#606（cd00bccce05a9ce2e0259f0363db3cc1d858ed7e、host/入力雛形）も新規読取りし、該当定義なし。
- 旧台帳#576/#577/#578/#579、統合監査#591/#592/#595/#596/#597/#598/#603、#604/#605の固定HEAD上の関連資料 **19/19** の実blob読戻し。#596のG0–G6は既定7観点であり4件と同定できず、以前の12公開ゲートとも結合根拠なし。照合元HEAD/path/blobはJSONに固定。
- Museの現記録でも固有名称・参照PR未確認（18:50 JST回答）。18:59 JSTの最終照合依頼により、**件数のみ4、名称0/4、実通過数は未定義/null** として照会完了。G0–G6・旧12から任意抽出しない、新規gateなし。探索範囲は公開PR metadata全件＋該当固定資料＋関係する会話であり全歴史枝や非公開資料全文の検索ではない。既存実務は未知4を理由に今後止めず、再照会なし。合格0件と断定もしない。

## 2. 作成直前の2件（将来用、現実repoは作らない）

| 対象 | 実旧公開名/ID/main | 旧保全先候補 | 新private一時名の提案（名前確保は未実施） | 将来正式名 |
|---|---|---|---|---|
| Build | pgextwin/build / 1405931353 / a58cd085a5cce82def87c232a51aadd900b5d687 | build-dev | build-clean-candidate | pgextwin/build（別承認後Public） |
| Catalog | pgextwin/catalog / 1405939279 / 69cebbe314d2f0ae44406d215c6184c30ded020b | catalog-dev | catalog-clean-candidate | pgextwin/catalog（別承認後Public） |

実APIで旧ID/HEAD/visibility/main/archived再確認2/2。旧二つは今もPublicで正式名を占有する。候補名4件のGETは404、**権限上見えないだけの可能性を残すため空名・予約・不存在としない**。正式名は既決方針、一時名は今回の提案のみ。管理者による実名可用性確認と別の作成権限なしでは実作成しない。新ID0/2、実Repo作成0。公開staging ID1504524330を昇格、旧Repoや履歴を再利用しない。旧保全2件と新clean2件は別実体。local-auth系・旧archive27件は今回対象外。

- 旧build public ruleset list：active2、旧catalogの可視一覧0（branch protection/継承設定の不存在までは断定不可）。旧公開mainにworkflow source file Build35/Catalog18を実読取り。ただしworkflow enabled stateのlist取得はconnector制限（HTTP400）で未確認、件数・名前から自動起動や新設定を推定しない。
- 旧public基本設定はJSONのactual欄に記録。新private初期設定値は下の手順の計画値であり、実readbackではない。過去の監査で求められた環境、secret/variable、App再認可、branch protection/rulesets/Pagesは **権限ある管理者が必要最小設定を実際に作成・確認する項目**。秘密値やprivate設定の内容を公開PRに出さず、旧自動化を無条件にコピーしない。

## 3. 作成直前から切替・差戻しまで（既存#597/#605の手順を操作単位に整理）

| 順序 | 内容とその主体 | 確認・失敗時 |
|---|---|---|
| P0 いま | 上表と旧実設定の読取り、候補・方針の固定 | 作成0。設定値を推測せず、実名と新IDを捏造しない |
| P1 別途作成可能と確認後 | 管理者が名前可用性と権限を確認。新repoは **空・Private・fork/template/自動README等なし**、選択された監査済みclean sourceだけでmainの清潔な初期履歴を作る計画。source中にworkflowがある場合はその配置前に自動起動/Pages公開なしを確認 | 実ID・URL・visibility・owner・main/refを読み、旧/stagingと異なるIDであること。不一致なら追加操作せず止め旧系を保つ。今はどれも行わない |
| P2 Private下の実準備（別許可後） | exact snapshot/recipe、必要な保護、レビュー/必須CI、最小permissions・環境/runner/App選択・秘密再発行/参照・変数・Pages源を実設定値で確認。旧の広い設定、履歴・タグ・旧release/issue/PR/実験logを移さない。ライセンス・上流来歴・NOTICEは失わない。新IDを公式署名/配布参照へ結合する。 | #596 G1–G5、#592/#604の9原本・45 action・28 edgeの実条件は変更しない。IDや明示許可が不足ならHOLD。署名が正式名に依存するものは正式name後の当該証跡に残し事前合格を捏造しない |
| P3 最終intent 1件 | #597/#605のA全成立範囲、B明示限定、C延期を具体的な新旧ID/対象scope/操作/旧実保全とrollback tupleでOwnerへ提示する（現在はC、実承認0/1） | 新repo IDの実証・正式名による未実行項目は分離して記録。既存の実務不足は維持。旧0.8.2信頼が新IDで動作するとはしない。署名/公開・repo操作の自動承認なし |
| P4 実切替（将来の明示権限のみ） | old ID/name/ref/visibilityとnew ID/private・-dev先可用性を再確認、実旧bytes/署名検証済復旧tupleを保全、認められた操作範囲で旧書込み凍結→旧2件を各-devへ改名・非公開温存→新正規IDを正式名へ割当。正式名に結合するactual成果物・署名feed/CLI/公式経路を正規承認範囲で実検証、必要なPublic化/公開措置はその権限の範囲だけ。 | 両正式名が新IDに接続し、既定の実証・匿名配布とsource/registry/署名/CLI/site同一epochが一致してから承認済み下流導線に反映。正式名/匿名検証が移行後にしかできない場合はそこまでの中断と切戻しを事前に計画。正式0/296は今回不変 |
| P5 異常時 | P0～P3は中止して旧を維持。切替開始後は承認済み差戻し手順で新をPrivateの退避名へ戻し、実旧IDを旧正式名・旧visibilityへ復帰、旧正規route・旧設定を復元。 | 実旧ID/ref/tag/release/asset bytes/signature/CLI/feed/site/profileと以前の権限の独立readback。旧metadataだけで復旧成功としない。復旧先名/原本/署名/権限が無ければ切替を始めない。削除・旧鍵即失効・archive27の操作はこの手順に含めない |

Catalogの既存初回bootstrap（前回監査はmain保護→承認済PR経路→Validate attempt1→feedをlatest、CLIをmake_latest=false→1.0実CLI・公開検証→site指し替え）の順序を維持する。実新routeが成立した際に当該操作の明示許可と実証拠で行う。旧workflow・保護のexact設定を新cleanにそのまま複製する主張ではない。#605 G5/G6の実要件と#597 owner票の具体値を書き込める形に整えただけで新規gate・新条件追加なし。旧名変更や公開で既存サービスが停止する時間・影響は正式切替intentに明記する。

## 4. 結果と残HOLD

clean準備2/2は従前から完了、今回操作直前票2/2を新規に具体化。実新ID0/2、保護/環境/App/Pages等の新actual設定0（未作成）、owner実承認0/1、正式0/296。未知4は名称0/4・未特定件数4・判定null、**追加照会待ちは終了**。実anchorを得ていない条件はこれまでのHOLDのまま。作成・改名・Visibility・削除・署名・正式収録・merge・dispatchは全て未実行、供給非依存準備のための追加回答は不要。実物と正式権限の従前待ちのみ。#604/#606のhost/優先45/依存28は別票で扱う。
