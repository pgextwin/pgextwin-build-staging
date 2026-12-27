# G1 exact target 最終確認 オーナー提示パック（最新版・1 枚物）

**作成**: Muse / **状態**: オーナー最終確認待ち（G1 実確認 `0/1`・Phase B 実切替 `0/2` 維持）
**dot 並行分（Phase B 設定差分）接続状態**: **接続確認済み**（`#1596`・`#1598`・`#1615` HEAD `1d137e3f93f370aca040d531824eb5ac6df30669`、JSON SHA-256 `f9f4b95102c30ff3536a6c4bf15008870d946241ebc1389e728bc1909c7c6136`、exact target 31/31 ID 一致・23 アクション／リードバック［Build 11・Catalog 12］・アーカイブ重複 0）。未供給の既存プランナー設定項目（21 ラベル：Build Discussions・Secret/Variable 名など管理 API 未照会項目）は新規ゲートを追加せず未供給（`null`／未確定）のまま保持しています。切替日・正式タグ・CLI 1.0 版・GA4 測定 ID もすべて「未確定（`null`）」維持です。

---

## 1. 現在の準備状況（最新実測値）

| 項目 | 現在値 | 備考・根拠 |
| --- | --- | --- |
| CLI 証拠閉包 | **296 / 296 枠完了** | 未被覆 46 枠（#1609/#1611/#1613）・SHA 不一致 18 枠（#1612）とも解消済み。裏付け照合 3 件は `#1604` / `#1606` / `#1607` で完了済み |
| 公開ドキュメント候補適用 | **60 / 68 文書・74 / 84 配置** | clean 本適用 `0/68` 維持。残 8 文書・10 配置の確定即適用入力は `#1614`（Wave A 切替時 6 文書・8 配置→`66/68`・`82/84`、Wave B GA4 払い出し後 2 文書・2 配置→`68/68`・`84/84`） |
| Phase B 入力収束・設定差分接続 | **1 / 1 件完了（dot 分接続済み）** | `#1608`（exact target 31 件）＋ dot `#1596` / `#1598` / `#1615`（Build 11・Catalog 12 アクション結合、31/31 ID 一致） |
| 非収録（29 件） | **候補反映 29/29 確認済み** | 実表示 **8 / 29 件**・実切替 **0 / 21 件**（表示確認 `#1599`） |
| SEO | **0 / 6 件** | 切替後に実施（GA4 測定 ID 払い出しを含む） |
| 上流連絡（承認・実送信） | **0 / 79 件** | 公開・外部検証完了後に承認・送信 |
| G1 実確認 / Phase B 実切替 | **G1 `0/1`・Phase B `0/2`** | 本パックの承認までは一切の本番変更を実施しません |

---

## 2. 一括承認で実施する範囲（処理順 1〜9）

オーナー承認後、以下の順序で 1 ステップずつ検証しながら実施します（切替失敗時は `BR-1..5` / `CR-1..6` で即切り戻し）。

1. **Phase B 切替（2 リポ系統）**: `build` 系統（`B-1..7`）→ `catalog` 系統（`C-1..8`）の順にリポジトリ名・公開区分・設定（`#1615` 結合済みの 23 アクション／リードバック：Build PVR `B-5`、旧 Catalog Pages 停止 `C-2` と候補 Pages 有効化 `C-4` を区別）を切替（アーカイブ 27 件は変更しない）。
2. **`registry/current.json` 真正生成**: 切替後の本番 `build` / `catalog` 基準で真正レジストリを生成。
3. **真正署名 feed・実 asset**: 正式署名による feed 生成と実 Release asset の確定。
4. **CLI 本番動作 6 件**: 実 PostgreSQL・実 Release・真正署名 feed を用いた本番動作確認 6 件を実施。
5. **公開ドキュメント clean 本適用**: 候補適用済み 60/68 文書を clean 本適用し、切替時の確定値で **Wave A（6 文書・8 配置 → 66/68・82/84）**、SEO での GA4 払い出し後に **Wave B（2 文書・2 配置 → 68/68・84/84）** を `#1614` 入力で適用。
6. **非収録実表示**: 現行実表示 `8/29` 件へ残り 21 件を実切替（`0/21 → 21/21`）し、全 `29/29` 件を実表示化。
7. **外部検証**: 公開サイト・ダウンロード導線・署名検証・EN/JA リンクの外部検証を実施。
8. **SEO（`0/6 → 6/6`）**: Search Console / サイトマップ / GA4 測定 ID 払い出し等の 6 件を実施（払い出し後に上記 Wave B を適用）。
9. **上流連絡（`0/79 → 79/79`）**: 79 件の上流リポジトリへ連絡を承認・実送信。

---

## 3. exact target 一覧（計 31 リポジトリ）

### 3-1. 切替対象 2 系統（4 リポジトリ）

| 系統 | 順序 | リポジトリ ID | 現行名・公開区分 | Phase B 切替後（承認後） | 切り戻し手順 |
| --- | --- | --- | --- | --- | --- |
| `build` 系統 | 1 (`B-2`) | `1405931353` | `pgextwin/build`（Public） | `pgextwin/build-dev`（Private） | `BR-3` / `BR-5` |
| `build` 系統 | 1 (`B-3`) | `1512723678` | `pgextwin/build-clean-candidate`（Public） | `pgextwin/build`（Public） | `BR-2` / `BR-5` |
| `catalog` 系統 | 2 (`C-2`) | `1405939279` | `pgextwin/catalog`（Public） | `pgextwin/catalog-dev`（Private） | `CR-3` / `CR-6` |
| `catalog` 系統 | 2 (`C-3`) | `1512723737` | `pgextwin/catalog-clean-candidate`（Public） | `pgextwin/catalog`（Public） | `CR-2` / `CR-6` |

> **dot 設定差分接続メモ（`#1596` / `#1598` / `#1615`）**: 4 リポジトリ ID・27 アーカイブ ID・23 アクション／リードバック（Build 11・Catalog 12）の整合を確認済み。未供給の既存プランナー設定（21 ラベル：Build Discussions・Secret/Variable 名等）は管理 API 未照会のため未供給のまま保持し、切替実行直前にオーナー権限で確認・補完します。

### 3-2. アーカイブ 27 リポジトリの扱い（Phase B 変更対象外）

Phase B では **改名・非公開化・削除を一切行わず、現行の Public / Archived 状態を維持**します（別時期の非公開化・削除判断は `null`／未確定）。

| # | リポジトリ名 | ID | # | リポジトリ名 | ID | # | リポジトリ名 | ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `pgextwin/hypopg` | `1412861605` | 10 | `pgextwin/pg_permissions` | `1458495085` | 19 | `pgextwin/pg_variables` | `1425679720` |
| 2 | `pgextwin/odbc_fdw` | `1463729372` | 11 | `pgextwin/pg_profile` | `1462184350` | 20 | `pgextwin/pg_wait_sampling` | `1462269382` |
| 3 | `pgextwin/orafce` | `1413246504` | 12 | `pgextwin/pg_qualstats` | `1406489233` | 21 | `pgextwin/pgaudit` | `1406486768` |
| 4 | `pgextwin/pg_bigm` | `1405047175` | 13 | `pgextwin/pg_repack` | `1406488287` | 22 | `pgextwin/pgtap` | `1425678353` |
| 5 | `pgextwin/pg_cron` | `1406140967` | 14 | `pgextwin/pg_show_plans` | `1462078245` | 23 | `pgextwin/pldebugger` | `1462270908` |
| 6 | `pgextwin/pg_failover_slots` | `1462364814` | 15 | `pgextwin/pg_squeeze` | `1462368689` | 24 | `pgextwin/plpgsql_check` | `1410581312` |
| 7 | `pgextwin/pg_hint_plan` | `1406484427` | 16 | `pgextwin/pg_stat_monitor` | `1413245977` | 25 | `pgextwin/set_user` | `1406487415` |
| 8 | `pgextwin/pg_ivm` | `1406488805` | 17 | `pgextwin/pg_store_plans` | `1425680909` | 26 | `pgextwin/wal2json` | `1412861698` |
| 9 | `pgextwin/pg_partman` | `1413245197` | 18 | `pgextwin/pg_track_settings` | `1459305919` | 27 | `pgextwin/website` | `1405940793` |

---

## 4. オーナー判断事項（番号でお選びください）

### 判断 1: `build` 系統（ID `1405931353` / `1512723678`）の切替
1. **【推奨】** `pgextwin/build` → `build-dev`（Private）、`build-clean-candidate` → `pgextwin/build`（Public）で承認する（`#1615` 接続済みの 11 アクション／リードバックを使用）
2. 保留し、未供給の既存プランナー設定（Build Discussions・Secret/Variable 名）を管理権限で事前確認後に最終承認する

### 判断 2: `catalog` 系統（ID `1405939279` / `1512723737`）の切替
1. **【推奨】** `pgextwin/catalog` → `catalog-dev`（Private）、`catalog-clean-candidate` → `pgextwin/catalog`（Public）で承認する（`#1615` 接続済みの 12 アクション／リードバック：`C-2` 旧 Pages 停止・`C-4` 候補 Pages 有効化を含む）
2. 保留し、未供給の既存プランナー設定（Secret/Variable 名等）を管理権限で事前確認後に最終承認する

### 判断 3: アーカイブ 27 リポジトリの扱い
1. **【推奨】** Phase B 変更対象外とし、現行の Public / Archived 状態をそのまま維持する（後日の処遇は別途判断）
2. Phase B とは別工程として、後日アーカイブ 27 件の非公開化・削除検討を起票する（Phase B 中は維持）

### 判断 4: 一括承認での実行範囲（処理順 1〜9）
1. **【推奨】** 処理順 1〜8（Phase B 切替〜外部検証・SEO・Wave B）までを一括承認し、処理順 9（上流連絡 79 件の実送信）のみ送信直前に最終ゴーサインを出す
2. 処理順 1〜9 すべてを一括承認し、外部検証完了後に上流連絡 79 件まで連続実施する
3. Phase B 切替（処理順 1）のみ先行承認し、切替確認後に 2〜9 を承認する

### 判断 5: 未確定の真正値（Wave A / Wave B・現在すべて `null`）の確定
1. **【推奨】** G1 承認と同時に切替日（`RELEASE_DATE` / `REVIEW_DATE` / `EFFECTIVE_DATE`）・正式タグ（`RELEASE_TAG` / `CLI_RELEASE_TAG` / `CLI_VERSION`）を確定して Wave A（66/68）を適用し、SEO 実施時の GA4 測定 ID（`GA_ID`）払い出し後に Wave B（68/68）を適用する
2. 切替日・正式タグの確定は Phase B 実行直前まで保留する
