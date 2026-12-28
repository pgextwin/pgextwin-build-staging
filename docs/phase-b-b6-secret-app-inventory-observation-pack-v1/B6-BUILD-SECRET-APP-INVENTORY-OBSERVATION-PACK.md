# Phase B 手順 B-6 実行時観測・切り戻し判定 直接入力パック（新 `pgextwin/build` Secret名・Variable/Environment・Org App連携 棚卸し直後）

**ステータス: 実行時観測・切り戻し判定の直接入力パック作成のみ（Phase B手順B-6実行時観測・切り戻し判定の直接入力パック `0/1 → 1/1`・実Phase B `0/2`・実G1 `0/1` 維持）**
※既存オープンPR・既存パック一覧との重複確認の結果、`#1661`（`B-5`）・`#1660`（`B-4`）・`#1659`（`B-3`）・`#1657`（`B-2`）・`#1653`（`C-2`）・`#1656`（`C-3`）・`#1655`（`C-4`）・`#1652`/`#1651`/`#1650`、ならびに dot 担当の合成予行/ランナー（`#1654`・`#1658` 等）のいずれにも **`B-6`** の実行時観測・切り戻し判定直接入力パックが存在しないことを確認しました。`#1417`（`PHASE-B-REPO-CHECKLISTS-AND-ENDPOINTS.md`）・`#1616`・`#1595` に基づき、`B-5`（`#1661`）の直後に実施する **`B-6`**（新 `pgextwin/build`［`repositoryId: 1512723678`］の一時シークレット名 `Q3C_*` 4件棚卸し・オーナー承認済み Secret/Variable/Environment 配置・Org App 10件の選択リポジトリ見直し）の直接入力パックを作成しました。正式収録・公開・実署名・マージ・リポ操作・上流送信・外部登録・課金は一切行っていません。

---

## 1. 観測対象

- **対象工程**: Phase B `build` 系統切替 手順 **`B-6`**（新 `pgextwin/build` の Secret名・Variable・Environment・Webhook・Org App 連携棚卸し、`#1417` 準拠）
- **対象リポジトリ（exact target `#1616` 準拠）**:
  1. **棚卸し・付与対象**: リポジトリID **`1512723678`**（手順 `B-3` 改名昇格・`B-4` 保護/Actions適用・`B-5` PVR有効化済みの新 **`pgextwin/build`［Public］**）
  2. **不要紐付け解除・退避維持対象**: リポジトリID **`1405931353`**（手順 `B-2` 退避済みの **`pgextwin/build-dev`［Private］**）
- **確認する項目（`#1417` 実測スナップショット準拠・※実値は絶対に記録せず名前/件数のみ確認）**:
  - 新 `pgextwin/build`（`1512723678`）の事前一時シークレット名 4件（`Q3C_FRAME_BASE64`, `Q3C_FRAME_SHA256`, `Q3C_LOCK_BASE64`, `Q3C_LOCK_SHA256`）が棚卸し済みで、未承認・不要な一時シークレットが残存していないこと
  - 新 `pgextwin/build` の Secret名・Variable名・Environment名がオーナー承認済みリストと完全一致し、Webhooks は承認なき限り `0` 件維持であること
  - Org インストール済み GitHub Apps（対象 10件）の選択リポジトリ構成を見直し、不要な `pgextwin/build-dev`（`1405931353`）の付与を外して必要最小限のみを `pgextwin/build`（`1512723678`）へ付与済みであること

---

## 2. 観測タイミング

- **前提条件**: オーナー一括承認（G1 `#1652` / `#1651`）が完了し、前手順 **`B-2`（`#1657`）・`B-3`（`#1659`）・`B-4`（`#1660`）・`B-5`（`#1661`）がいずれも `PASS`** であること。
- **実施する時点**: 手順 **`B-6`（`1512723678` 新 `pgextwin/build` の Secret名/Variable/Environment 棚卸し・Org App 選択リポジトリ見直し）を実施した直後**、かつ次手順 **`B-7`（`verify_line_identity` 最終確認：`1512723678` ＆ `1405931353` の最終整合確認）** および後続の `catalog` 系統（`C-1..8`）へ進む前。
- **承認前の扱い**: 承認前の実 Secret・Environment・App 変更は禁止のため、すべての記録項目は空欄（`null`）のまま維持します。

---

## 3. 観測方法（4点リードバック・名前と件数のみ）

手順 `B-6` の実行直後に、以下4点を順に確認します（**Secret実値・秘密鍵・私的トークン・個人アカウントIDは一切取得/記録禁止**、名前・件数・対象IDのみ記録）。

1. **新 `pgextwin/build` の Secret名・Variable名一覧リードバック**:
   - `repos/pgextwin/build/actions/secrets` および `repos/pgextwin/build/actions/variables` から **名前一覧と件数のみ** を取得し、一時シークレット名（`Q3C_FRAME_BASE64`, `Q3C_FRAME_SHA256`, `Q3C_LOCK_BASE64`, `Q3C_LOCK_SHA256`）の棚卸し結果およびオーナー承認済み一覧との一致を確認する。
2. **新 `pgextwin/build` の Environment・Webhook リードバック**:
   - `repos/pgextwin/build/environments` および `repos/pgextwin/build/hooks` を取得し、オーナー承認済みの Environment のみ存在すること・未承認 Webhook が `0` 件であることを確認する。
3. **Org App（10件）選択リポジトリのリードバック**:
   - Org 管理画面または Installations API から対象 Org App 10件の選択リポジトリ一覧を確認し、不要な `pgextwin/build-dev`（`id == 1405931353`）の付与が外れ、承認済み App のみが `pgextwin/build`（`id == 1512723678`）へ付与されていることを確認する。
4. **`B-4`/`B-5` 非退行＆退避側 `build-dev` 維持確認**:
   - `pgextwin/build`（`id == 1512723678`）の `private == false`・`has_pages == false`・`main` 保護・PVR 有効、および `pgextwin/build-dev`（`id == 1405931353`）の `private == true`・Actions 無効が維持されていることを確認する。

---

## 4. 合格判定条件（4条件すべて必須）

以下の **4条件すべて** を満たした場合のみ、手順 `B-6` を **合格（`PASS`）** と判定し、次手順 **`B-7`（`verify_line_identity` 最終確認：`pgextwin/build`［`1512723678`, Public］＆ `pgextwin/build-dev`［`1405931353`, Private］）** へ進みます。

1. **一時Secret棚卸し＆承認済みSecret/Variable一致**: `Q3C_*` 4件の棚卸しが完了し、新 `pgextwin/build` の Secret名・Variable名がオーナー承認済みリストと一致すること
2. **Environment整合＆未承認Webhookゼロ**: Environment がオーナー承認済み構成と一致し、未承認 Webhook が `0` 件であること
3. **Org App 10件の最小権限付与**: 不要な `pgextwin/build-dev`（`1405931353`）紐付けが解除され、必要最小限の承認済み App のみが `pgextwin/build`（`1512723678`）へ付与されていること
4. **前工程設定＆退避側無影響**: `B-4`/`B-5`（`main`保護・Actions・PVR）および退避側 `build-dev`（`private == true`・Actions無効）に退行がないこと

---

## 5. 判定が付かない場合のフェイルクローズ扱い

以下のいずれかに該当する場合は **判定不能（`UNRESOLVED`）** とみなし、**即座に停止して次手順 `B-7`（`build` 系統最終確認）および `catalog` 系統（`C-1..8`）へ進みません**。推測で合格と記録することは禁止です。

- Org App 選択リポジトリ変更や Secret/Environment 更新の反映遅延により、API が一時的に旧一覧・`5xx`・タイムアウトを返す場合
- 権限不足や一時障害により4点リードバックのいずれか（特に Org App 10件の紐付け一覧）を取得できない場合
- **再確認手順**:
  1. **30秒間隔で最大2回** まで上記4点リードバックを再実行する。
  2. 2回再確認しても4条件がすべて揃わない場合は、下記の「切り戻し判定条件」へ移行する。

---

## 6. 切り戻し判定条件（`BR-1..5`［`BR-4` 含む］・`#1519` 接続）

以下の **いずれか1件でも** 該当した場合は、**即時切り戻し対象（`ROLLBACK_REQUIRED`）** と判定し、次手順 `B-7`・後続の `catalog` 系統（`C-1..8`）・`#1632`〜`#1418` を完全停止のうえ、既存の切り戻し手順 **`BR-1..5`**（`BR-4` の Org App 連携健全性確認を含む）および切り戻し判断シート **`#1519`** に従います。

1. **ID不一致・誤リポへのSecret/App付与**: `1512723678` 以外の別リポへ本番 Secret・Environment・App 権限を誤付与した場合、または退避側 `pgextwin/build-dev`（`1405931353`）を公開化／Actions 再有効化してしまった場合
2. **未承認Secret/Webhook/過剰App権限の残存**: 2回再確認しても不要な `Q3C_*` や未承認 Secret/Webhook、または不要な App 権限が解消できない場合
3. **恒常API障害・前工程設定の破壊**: 2回再確認しても棚卸し結果が解決不能、または `B-4`/`B-5` の保護・PVR 設定が崩れた場合

---

## 7. 判定記録テンプレート（記録項目のみ・実値はすべて空欄）

※承認前・未実行のため、実値欄はすべて空欄のままです。手順 `B-6` 実行時に**実測した名前・件数・判定結果のみ**を記入してください（Secret実値・トークンは記入厳禁。機械可読版: `b6-runtime-observation-record-template.json`）。

| 記録項目 | 記入内容（`B-6` 実行時に入力・現在は空欄） |
|---|---|
| 観測日時（UTC / JST） |  |
| 前手順 `B-5` 合格参照（`#1661` 判定結果） |  |
| G1承認参照（`#1652` / `#1651` 確定参照） |  |
| `pgextwin/build` ID確認（`id == 1512723678`・`private == false`） |  |
| 一時Secret 4件（`Q3C_*`）棚卸し結果（未承認残存ゼロ確認） |  |
| `pgextwin/build` 承認済み Secret名・Variable名一致確認（名前/件数のみ・実値記録禁止） |  |
| `pgextwin/build` Environment一覧一致・未承認Webhook 0件確認 |  |
| Org App 10件 選択リポジトリ見直し結果（`build-dev` 解除・`1512723678` 最小付与） |  |
| `B-4`/`B-5` 非退行＆退避側 `build-dev`（`1405931353`, `private`, Actions無効）維持確認 |  |
| 再確認回数（0〜2） |  |
| 最終判定（`PASS` / `UNRESOLVED` / `ROLLBACK_REQUIRED`） |  |
| 切り戻し判断・実行参照（該当時のみ `BR-1..5`・`#1519`） |  |
| 記録者・備考 |  |
