# #608／#609／#610 横断整合監査（metadata-only／NO-GO）

**診断296/296、失敗修正待ち0、正式0/296。** 今回は既存正式手順・PGPORT準備・外部施策／上流連絡準備の整合だけを確認する。実code/設定・既存ドラフトは改変せず、Windows bind/start、外部連絡・アカウント設定・投稿、正式収録・公開・署名・マージ・dispatch・repo操作・課金は行わない。未知ゲート4に名称を割り当てない。

## 1. 固定正本と照合結果

| PR | exact HEAD | 位置づけ |
|---|---|---|
| [#608](https://github.com/pgextwin/pgextwin-build-staging/pull/608) | `79da48d03065306c926a5b3e16d886a8eaf6564a` | 既定正式手順／文書表現ORDER-01解消 |
| [#609](https://github.com/pgextwin/pgextwin-build-staging/pull/609) | `71818ca4d054d1301b29d10a301846a4bbeeb34d` | PGPORT実挿入点・純粋判定準備 |
| [#610](https://github.com/pgextwin/pgextwin-build-staging/pull/610) | `ff42ff7ec262302ba10b31d45927767f41328c79` | SEO 6種・上流匿名79行 |

GitHub実readbackで3件OPEN/draft/未merge/MERGEABLE（Muse確認CLEAN）・各push/PR/dispatch Run0、exact source 11ファイルのGit blobを取得。#609参照の固定base metadata・既local fallback3ファイルも正本readback一致。既#608 388件は読み戻しのみで再実施しない。今回のmetadata比較35/35（`metadata-checks.json`）。**実数・既定運用条件の矛盾0**。未解消の実運用矛盾0。以下は順序の読み違い防止の明確化であり新ゲートではない。

## 2. 施策の実行順序（既定owner方針優先）

1. **正式収録・公開の最終確認→明示された正式操作権限→正式公開・真正署名／source・assets・feed・CLI/site等の独立匿名readback。** #608 ORDER-01の解消を維持。正式名に依存する操作をowner承認前に強行しない。新clean実ID0/2、owner実承認0/1、正式0/296。
2. その成立後に **SEO外部施策（6種）とPGPORT guard実適用を並行**、各適用権限に従う。#609の「将来private runnerのどこに挿入するか」は現時点の準備仕様であり、正式公開前に勝手に有効化する指示でも、新しい正式合否gateでもない。公開前の既定runでportの実問題が生じた場合は既存host/起動基盤の失敗として分類し、順序を変更してguardを先行適用しない。15432が使えると推定してpassにせず、既存scopeに従いHOLD又はownerの別指示を待つ。個別にownerが明示した既存保留のみ認め、自動的な完了扱いをしない。
3. 上記2系統の既定段階が成立した後、**上流新規連絡は個別のexact宛先・本文・掲載先/主体・版/範囲・添付・audienceで承認がある件のみ**。送信・投稿・権利回答は単一のprivate正本へ実証追記。既投稿の返信監視6件はread-only既存作業、上流新規送信順序とは別。催促・再投稿しない。

これで#609のruntime挿入点と#610のpost-publication順序の両方を保持する。各段階の既定合否・権限・cleanup・rollbackは従来どおり。これを「8件目のゲート」や「未知4の一つ」等として追加しない。旧正式操作の事前条件・最終名称依存署名の解釈は#608のORDER-01が正本で、この監査はその解消を取り消さない。

## 3. PGPORT実件数と候補の整合

- 固定base `metadata/postgresql.json` は **6/6行が55432**。うちPG15–19の中央5行だけが将来15432候補に変更対象。旧PG14は非中央archive行で現状維持（仮に別途実行対象になる場合も禁止範囲の55432を許可しない）。#609 prior offlineで公開・private各5行のみ変更し、testPort以外不変をメモリ上で確認。実metadataを書き換えていない。
- #609 prior actual private 64 smoke scriptsにPgPort参照64/64。**3 strict 55432 guard**（ip4r/pguint/q3c）はmetadataのみ変更すると失敗するため同期必須。**別3 local15432 fallback**（qualstats/store_plans/variables）は中央の選択済みportをそのまま受け取り局所再割当しない方針。両3群交差0。元3 fallbackのpublic baseソース実読戻しで49152–65535条件と15432を確認。6行／5行／64スクリプト／3+3箇所は別単位であり追加診断枠・CI数ではない。
- #609 pure policy 定数49152–65535/候補15432、offline13数値＋10否定は過去実測のreadback。**候補15432は既使用履歴があるだけで実hostで未予約とは判明していない。** Windows現在のdynamic TCP割当範囲とnetsh個別除外範囲は分離し、数値判定後も同族loopbackのactual occupied/他owned cluster競合、exclusive bind後のrace、owned process/server port/cleanupを既存範囲で確認する設計。実Windows観測テンプレートは全null、netsh/bind/start0、実適用0。OS設定・既設listener・HTTP owned fixtureのephemeral port・client ephemeral portを変更しない。旧診断を一律再Runしない。
- この実装準備は#604/#606/#608の実行手順・existing gatesを上書きせず、正式前新規必須gateを追加しない。materialized route/実Windows host供給待ちは保持。

## 4. SEOと上流連絡の件数整合

| 種別 | 準備数（既存実数） | 実操作 |
|---|---:|---:|
| SEO Search Console・Bing・winget・Scoop・awesome-postgres・Analytics | **6種**、6つactual欄null | 0 |
| PGPORT | SEOとは別の1施策、offline準備のみ | 実適用0 |
| 許可取得型 | 54行 | 新規承認/送信0 |
| うち従前返信監視 | 6行、54の内数（公開参照4・残2未確定） | 読取り継続、追送0 |
| 貢献・報告型 | 25行 | 新規承認/送信0 |
| **上流合計** | **79一意行 =54+25**（監視6を再加算しない） | 0 |

#610匿名row worksheet全79 ordinal一意。公開参照有のフラグは許可46/54＋貢献25/25＝**71/79**、未確定8/79（#610 pinned時点）。公開repository URL25＋既公開thread参照4は公開索引の別表であり、別29件の新規contactを表さない。既maintainer thread6（第三者のスレッド）は我々の投稿／返信監視6とは別。#610の総参照 GitHub70＋GitLab1は同PRの既実照合値（permission対応は私的正本内）、この監査で非公開対象への再照会・URL確認をしていない。reference確認は権利付与・新規連絡承認ではない。未確認8の個別照合は別担当、更新された場合はprivate正本の根拠と匿名件数だけを新HEADで管理、#610 baselineと重複加算しない。本監査は個別特定結果を先取りしない。

全匿名ordinalの承認・送信フラグfalse、approval/actual action receipt null、宛先／draftはprivate master保持。具体対象・未公開宛先・連絡本文を新規記載していない。79行は上流連絡のreview unitで、中央296・修正0・優先45/依存28・pending54等の製品枠への加算ではない。54を非収録29に単純加算しない。SEO旧#691の公開証跡は旧サイト実証であって、新正式サイト登録状況やindex/rankingの証明なし。アカウント・登録・掲載の現状は今回新たに照会しない。

## 5. 変化なし／次手

#608既存の独立準備とactual区分を維持：実優先0/45、実依存0/28、実host0/9、実新clean ID0/2、未知名称0/4・合否null（照会完了）、owner最終承認0/1。PGPORT実適用0、SEO実施0、上流新規承認0・送信0。実準備の再加算なし、新規実閉鎖0。PGPORTは実Windows host/route/供給と既定実施段階、SEOと上流新規連絡は正式公開の実結果と各人への個別権限待ち。現在は未確定8の別担当（既存私的正本のみ）を除く新照会不要。現実の正式収録・公開・署名・マージ・dispatch・外部操作0。
