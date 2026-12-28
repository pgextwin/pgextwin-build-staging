# G1 exact target 最終確認 オーナー提示パック（最新版・1 枚物）

**作成**: Muse / **状態**: オーナー最終確認待ち（G1 実確認 `0/1`・Phase B 実切替 `0/2` 維持）
**G1 planner（dot 並行分）接続状態**: **最新実測接続済み**（`#1620` HEAD `95c6f2d1a6f05b414409369c2c8f7f5eef453939`［admin 完全行 `4/4`］＋`#1622` HEAD `a621eb5104155576a31f54663d178e148ca78b0b`［09:02 移行先空き確認 `build-dev` / `catalog-dev` 404 接続、JSON SHA-256 `cde442445448406a06e43199fe8205c7ea7bde8be707bb0966617d6d476a985a`、`16/16` tests PASS］）。既存プランナー未供給入力は **`21 → 19 → 17` 件** まで収束済み（残り 17 件はすべて切替後の目標設定値または実行時 C-2 停止観測であり、現行観測は完了済み・新規ゲート追加なし）。未確定の切替日・正式タグ・CLI 1.0 版・GA4 測定 ID はすべて「未確定（`null`）」維持です。

---

## 1. 現在の準備状況（最新実測値）

| 項目 | 現在値 | 備考・根拠 |
| --- | --- | --- |
| CLI 証拠閉包 | **296 / 296 枠完了** | 未被覆 46 枠（`#1609/#1611/#1613`）・SHA 不一致 18 枠（`#1612`）とも解消済み。真正 `registry` は全 296 枠 `releaseAsset=null`（`0/1`）のまま後段作業 |
| 公開ドキュメント候補適用 | **60 / 68 文書・74 / 84 配置** | clean 本適用 `0/68` 維持。EN/JA リンク・表示確認は **`#1619`**（`5f50acca`）で**不整合 0**。残 8 文書・10 配置の確定即適用入力は `#1614`（Wave A 切替時 6 文書・8 配置→`66/68`・`82/84`、Wave B GA4 払い出し後 2 文書・2 配置→`68/68`・`84/84`） |
| 非収録（29 件） | **候補 EN/JA 確認済み** | **`#1621`**（`ee8d9a3a`）で未表示 21 件×EN/JA（42 表示）確認済み・対訳リンク欠落 2 件パッチ済み。実表示 **8 / 29 件**・実ページ切替 **0 / 21 件**は維持 |
| Phase B 入力収束・G1 planner | **1 / 1 件完了（未供給残 17 件）** | `#1608`（exact target 31 件）＋ dot `#1620`（現行 admin `4/4`）＋ `#1622`（09:02 `build-dev`/`catalog-dev` 空き確認接続、未供給 `21 → 17` 件） |
| 承認前に残っているもの | **G1 最終確認 `0 / 1` 件そのもの** | 上記の候補準備・現行観測は完了済み。オーナーによる一括承認（＋切替後目標設定 17 件の承認・Wave A 真正値確定）待ち |

---

## 2. 一括承認で実施する範囲と切替後の処理順（1〜9）

オーナー承認後、以下の順序で 1 ステップずつ検証しながら進めます（切替失敗時は `BR-1..5` / `CR-1..6` で即切り戻し）。

1. **Phase B 切替（`0/2` リポ系統）**: `build` 系統（`B-1..7`）→ `catalog` 系統（`C-1..8`）の順にリポジトリ名・公開区分・切替後目標設定を反映（アーカイブ 27 件は変更しない）。
2. **`registry/current.json` 真正生成（`0/1`）**: 全 296 枠の `releaseAsset` を実 Release 基準で確定し、真正レジストリを生成。
3. **真正署名 feed・実 asset（`0/1`）**: 正式署名による feed 生成と実 Release asset の確定。
4. **CLI 本番動作（`0/6` 件）**: 実 PostgreSQL・実 Release・真正署名 feed による本番動作確認 6 件を実施。
5. **公開ドキュメント clean 本適用（`0/68` 文書）**: 候補適用済み `60/68` を clean 本適用し、切替時の確定値で **Wave A（6 文書・8 配置 → `66/68`・`82/84`）**、SEO での GA4 払い出し後に **Wave B（2 文書・2 配置 → `68/68`・`84/84`）** を `#1614` 入力で適用。
6. **非収録実表示（実表示 `8/29` → `29/29`、実ページ切替 `0/21` → `21/21`）**: `#1621` の対訳リンク修正パッチを含め、残り 21 件を実ページへ切替。
7. **外部検証（`0/1` 件）**: 公開サイト・ダウンロード導線・署名検証・EN/JA リンクの外部検証を実施。
8. **SEO（`0/6` 件）**: Search Console / サイトマップ / GA4 測定 ID 払い出し等を実施（払い出し後に上記 Wave B を適用）。
9. **上流連絡承認・実送信（`0/79` 件）**: 79 件の上流リポジトリへ連絡を承認・実送信。

---

## 3. exact target 一覧（計 31 リポジトリ）と未供給入力残 17 件の内訳

### 3-1. 切替対象 2 系統（4 リポジトリ）

| 系統 | 順序 | リポジトリ ID | 現行名・公開区分 | Phase B 切替後（承認後） | 切り戻し手順 |
| --- | --- | --- | --- | --- | --- |
| `build` 系統 | 1 (`B-2`) | `1405931353` | `pgextwin/build`（Public） | `pgextwin/build-dev`（Private）※09:02 空き確認済 | `BR-3` / `BR-5` |
| `build` 系統 | 1 (`B-3`) | `1512723678` | `pgextwin/build-clean-candidate`（Public） | `pgextwin/build`（Public） | `BR-2` / `BR-5` |
| `catalog` 系統 | 2 (`C-2`) | `1405939279` | `pgextwin/catalog`（Public） | `pgextwin/catalog-dev`（Private）※09:02 空き確認済 | `CR-3` / `CR-6` |
| `catalog` 系統 | 2 (`C-3`) | `1512723737` | `pgextwin/catalog-clean-candidate`（Public） | `pgextwin/catalog`（Public） | `CR-2` / `CR-6` |

- **G1 planner 未供給入力の最新残数（`#1622` 実測: 17 件、`existingPlannerSettingsReady: false`）**:
  - **Build clean 切替後目標設定（7 件）**: `actions_policy`, `has_discussions`, `has_wiki`, `homepage`, `main_protection`, `topics`, `workflow_permissions`
  - **Catalog clean 切替後目標設定（7 件）**: `actions_policy`, `has_wiki`, `homepage`, `main_protection`, `pages`, `topics`, `workflow_permissions`
  - **旧リポ Actions 目標設定（2 件）**: `legacy_build.actions_policy`, `legacy_catalog.actions_policy`
  - **旧 Catalog Pages 停止観測（1 件）**: `legacy_catalog.existing_pages_stop_observed`（実行時 `C-2` で停止）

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
1. **【推奨】** `pgextwin/build` → `build-dev`（Private）、`build-clean-candidate` → `pgextwin/build`（Public）で承認し、切替後目標設定（未供給 7+1 件）を現行方針どおり確定する
2. 切替後目標設定（main 保護ルール・Discussions 等）の最終仕様を先に個別に指定してから承認する

### 判断 2: `catalog` 系統（ID `1405939279` / `1512723737`）の切替
1. **【推奨】** `pgextwin/catalog` → `catalog-dev`（Private）、`catalog-clean-candidate` → `pgextwin/catalog`（Public）で承認し、旧 Pages 停止（`C-2`）→ 候補 Pages 有効化（`C-4`）を含む目標設定（未供給 7+2 件）を確定する
2. 切替後目標設定の最終仕様を先に個別に指定してから承認する

### 判断 3: アーカイブ 27 リポジトリの扱い
1. **【推奨】** Phase B 変更対象外とし、現行の Public / Archived 状態をそのまま維持する（後日の処遇は別途判断）
2. Phase B 中は維持し、後日の別工程として非公開化・削除検討を起票する

### 判断 4: 一括承認での実行範囲（処理順 1〜9）
1. **【推奨】** 処理順 1〜8（Phase B 切替〜外部検証・SEO・Wave B）までを一括承認し、処理順 9（上流連絡 79 件の実送信）のみ送信直前に最終ゴーサインを出す
2. 処理順 1〜9 すべてを一括承認し、外部検証完了後に上流連絡 79 件まで連続実施する
3. Phase B 切替（処理順 1）のみ先行承認し、切替確認後に 2〜9 を承認する

### 判断 5: 未確定の真正値（Wave A / Wave B・現在すべて `null`）の確定
1. **【推奨】** G1 承認と同時に切替日（`RELEASE_DATE` / `REVIEW_DATE` / `EFFECTIVE_DATE`）・正式タグ（`RELEASE_TAG` / `CLI_RELEASE_TAG` / `CLI_VERSION`）を確定して Wave A（`66/68`）を適用し、SEO 実施時の GA4 測定 ID（`GA_ID`）払い出し後に Wave B（`68/68`）を適用する
2. 切替日・正式タグの確定は Phase B 実行直前まで保留する
