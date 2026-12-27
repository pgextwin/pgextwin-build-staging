# G1 exact target 最終確認 提示パック（最終更新版）

- **位置づけ**: G1提示パック最終更新版 直接入力 **`0/1 → 1/1`件 ready**（G1オーナー最終確認そのものは **`0/1` 維持**）
- **旧版からの主要更新差分（`#1431`・`#1476` 以降の完了実績を統合）**:
  - `#1493`: 公開ドキュメント 68/68文書・84/84配置 W2パッチ統合最終直接入力束（`#1470`〜`#1491` 統合）
  - `#1495`: 切替前点検 人間向け統合チェックリスト＋`null`トークン台帳 直接入力束（`#1444`〜`#1477` 参照統合）
  - `#1494`: 公開直後外部検証 直接入力束（3内訳・15ステップ）
  - `#1496`: 正式公開後の告知文案 直接入力束（3種×EN/JA）
- **確定済み前提（実測値）**: 正式結合生産 **296/296枠**、NOTICE正式閉包 **83/83枠**、公開ドキュメント統合 **68/68文書・84/84配置**（clean本適用 `0/68`・ready実測 `14/68`・見込み `20/68`）、非収録候補反映 ready **21/21**（実表示 `8/29`）、CLI 1.0・署名フィード候補完成 **0/1**（別レーンで処理中・非重複）、Phase B **0/2リポ**、SEO **0/6**、上流承認 **0/79**・実送信 **0/79**。

> placeholder判断12種は 2026-12-27 20:58 JST にてすべて推奨案で決定済みのため、本書では再質問しません。実値が未確定の項目（日付・GA測定ID・CLI実値・切替後URL・管理者未実測5項目）はすべて `null` 維持とし、捏造していません。

---

## (a) 残工程10項目の現在値と内訳（処理順）

| 順 | 工程名 | 担当 | 現在値・内訳 | 対応直接入力PR |
|---:|---|---|---|---|
| 1 | CLI 1.0 正式ビルド・署名フィード v1 確定 | dot / release | 候補完成 `0/1`（別レーン処理中・未確定`null`トークン9種） | `#1441`, `#1452` |
| 2 | 切替前 5項目点検（機械観測＋人間向け最終確認） | dot / owner | 機械直接入力＋実測済（`#1444`〜`#1477`）、人間向けチェックリスト＋`null`台帳 `1/1`（`#1495`）、実点検 `0/1` | `#1444`〜`#1477`, `#1495` |
| 3 | G1 exact target 最終確認（オーナー承認） | owner | **提示パック最終更新版 直接入力 `0/1 → 1/1` ready**、G1最終確認 `0/1` 維持 | `#1476`, 本PR |
| 4 | 公開ドキュメント ready14（16配置）候補適用 | Muse / release | パッチ直接入力 `14/14`（`#1470`・`#1493`統合済）、clean本適用 `0/68` | `#1470`, `#1493` |
| 5 | 公開ドキュメント 残り54文書（68配置）置換・clean本適用 | Muse / release | 68/68文書・84/84配置統合 `1/1`（`#1493`）、EN/JA表示確認 `1/1`（`#1466`）、clean本適用 `0/68` | `#1462`, `#1466`, `#1493` |
| 6 | clean切替 Phase B（改名・非公開化・Public化・機能有効化） | owner / release | 実切替 `0/2` リポ（build系統・catalog系統、アーカイブ27件対象外保護） | `#1476`, `#1495` |
| 7 | 非収録ページ 実表示 `8/29 → 29/29` | Muse / release | 候補反映 ready `21/21`（`#1468`）、EN/JA表示確認 `1/1`（`#1474`）、実表示 `8/29` 維持 | `#1468`, `#1474` |
| 8 | 公開直後外部検証 → SEO外部6施策 → 告知投稿 | owner / release / SEO | 外部検証直接入力 `1/1`（`#1494`, 実検証`0/1`）、SEO `6/6`（`#1419`, 実実施`0/6`）、告知文案 `1/1`（`#1496`, 実告知`0/1`） | `#1494`, `#1419`, `#1496` |
| 9 | 上流連絡 79件 個別承認 | owner | 個別承認 `0/79` | `#1476` |
| 10 | 上流連絡 実送信 79件 | owner / outreach | 実送信 `0/79`（個別承認済分のみ送信） | `#1476` |

---

## (b) G1 exact target（実行直前に再実測すべき項目を明示）

> **重要**: リポジトリID・最新HEAD・visibility・切替後URL等の実測値は変更され得るため、未実測のIDやURLは確定値として記載せず、**Phase B 実行直前にオーナー権限で必ず再実測**してから着手してください。

1. **build 系統（一括切替）**
   - 旧リポ: `pgextwin/build` → `pgextwin/build-dev`（private化）
   - clean候補: `pgextwin/build-clean-candidate` → `pgextwin/build`（public化）
   - **実行直前 再実測必須項目**: `repository_id`、デフォルトブランチ `HEAD` SHA、`visibility`、`branch protection`、Actions 権限
   - **切り戻し手順**: `BR-1`〜`BR-5`
2. **catalog 系統（一括切替）**
   - 旧リポ: `pgextwin/catalog` → `pgextwin/catalog-dev`（private化）
   - clean候補: `pgextwin/catalog-clean-candidate` → `pgextwin/catalog`（public化）
   - **実行直前 再実測必須項目**: `repository_id`、デフォルトブランチ `HEAD` SHA、`visibility`、GitHub Pages 配信ソース、Discussions / Private Vulnerability Reporting 有効化状態
   - **切り戻し手順**: `CR-1`〜`CR-6`
3. **アーカイブ 27件の扱い（保護対象）**
   - Phase B 切替（改名・非公開化・公開化・削除）の**対象外**として現行保持します。
   - **実行直前 再実測必須項目**: アーカイブ27件の名称・`archived` フラグが切替対象リストへ誤混入していないこと。

---

## (c) オーナー判断事項（番号付き選択肢・決定済み12種は再質問なし）

### Q1. G1 exact target（build系統・catalog系統・アーカイブ27件保護）と実行直前再実測の承認
1. **【推奨案】** build系統・catalog系統の2系統一括切替、アーカイブ27件の対象外保護、および実行直前再実測（ID/HEAD/管理者5項目）の完了を条件に G1 承認する
2. 一部対象や条件を修正したうえで再提示を求める
3. G1承認を保留（HOLD）し、CLI 1.0・署名フィード v1 確定後に再確認する

### Q2. 切替前点検〜公開後工程（切り戻し・外部検証・SEO・告知・上流連絡）の実行順序
1. **【推奨案】** 切替前点検（`#1495`）→ Phase B 切替 → 公開直後外部検証（`#1494`）全3内訳 PASS → SEO外部6施策（`#1419`）→ 告知投稿（`#1496`）→ 上流個別承認・送信 の順で進める（いずれか FAIL 時は即時停止・切り戻し）
2. 公開直後外部検証 PASS 後に一度オーナー再確認を挟んでから SEO・告知へ進む

---

## (d) 後続工程の順序と各直接入力PRの対応付け

1. **切替前点検（5内訳・管理者read-only再実測）**: `#1444`, `#1459`, `#1464`, `#1469`, `#1472`, `#1477`, **`#1495`**
2. **公開ドキュメント68文書一括適用 & 非収録21件候補反映**: **`#1493`**, `#1466`, `#1468`, `#1474`
3. **Phase B 一括切替（異常時は `BR-1..BR-5` / `CR-1..CR-6` で切り戻し）**: `#1476`, `#1495`, 本PR
4. **公開直後外部検証（未ログインsite/README・Release/feed・Windows新規install E2E）**: **`#1494`**
5. **SEO外部6施策（GSC / Bing / GA4測定ID発行 / winget / Scoop / awesome-postgres）**: **`#1419`**
6. **正式公開後の告知投稿（GitHub Release・Discussions / X / Website EN/JA）**: **`#1496`**
7. **上流連絡 79件 個別承認・実送信**: `#1476`

---

## (e) 未確定 `null` トークン一覧（すべて `UNINJECTED_NULL` 維持・捏造なし）

- **文書トークン（18種、`#1493`・`#1495` と完全一致）**:
  `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_RELEASE_VERSION}}`, `{{CLI_SHA256}}`, `{{CLI_VERSION}}`, `{{DISCUSSIONS_URL}}`, `{{EFFECTIVE_DATE}}`, `{{EXIT_CODE_SPEC_URL}}`, `{{GA_ID}}`, `{{JSON_SCHEMA_URL}}`, `{{PUBLISHED_COMBINATION_COUNT}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{REVIEW_DATE}}`, `{{SECURITY_ADVISORY_URL}}`, `{{SIGNED_CATALOG_SHA256}}`, `{{SIGNED_FEED_ENDPOINT_URL}}`
- **管理者 read-only 実測待ち項目（5項目、`#1472`・`#1495` 由来）**:
  `liveSecretPresenceOrNames`, `liveVariablePresenceOrNames`, `liveWebhookOrEnvironmentSettingReadback`, `liveOrgAppAssignmentMembership`, `currentRuleBypassActors`
