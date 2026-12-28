# Phase B 手順 B-4 実行時観測・切り戻し判定 直接入力パック（新 `pgextwin/build` 保護・Actions・権限・Build Pages非有効化 適用直後）

**ステータス: 実行時観測・切り戻し判定の直接入力パック作成のみ（Phase B手順B-4実行時観測・切り戻し判定の直接入力パック `0/1 → 1/1`・実Phase B `0/2`・実G1 `0/1` 維持）**
※既存オープンPR・既存パック一覧との重複確認の結果、`#1659`（`B-3`）・`#1657`（`B-2`）・`#1653`（`C-2`）・`#1656`（`C-3`）・`#1655`（`C-4`）・`#1652`/`#1651`/`#1650`、ならびに dot 担当の合成予行/ランナー（`#1654`・`#1658` 等）のいずれにも **`B-4`** の実行時観測・切り戻し判定直接入力パックが存在しないことを確認しました。`#1595`（`phase_b_execution_input.py`）・`#1616`・`#1651`・`#1417` に基づき、`B-3`（`#1659`）の直後に実施する **`B-4`**（新 `pgextwin/build`［`repositoryId: 1512723678`］への Build Pages 非有効化確認 `require_pages_stopped`・Actionsポリシー/ワークフロー権限設定・`main` ブランチ保護 `protect_main` 適用）の直接入力パックを作成しました。正式収録・公開・実署名・マージ・リポ操作・上流送信・外部登録・課金は一切行っていません。

---

## 1. 観測対象

- **対象工程**: Phase B `build` 系統切替 手順 **`B-4`**（新 `pgextwin/build` への保護・Actions・最小権限・Build Pages 非有効化の適用確認、`#1595` 準拠）
- **対象リポジトリ（exact target `#1616` 準拠）**:
  1. **設定適用先**: リポジトリID **`1512723678`**（手順 `B-3` で改名昇格済みの新 **`pgextwin/build`［Public］**）
  2. **退避側（非接触・維持確認）**: リポジトリID **`1405931353`**（手順 `B-2` で退避済みの **`pgextwin/build-dev`［Private］** が未変更・非公開・Actions無効のまま維持されていること）
- **確認する設定群（G1一括判断 `#1651` 項目 `#5`・`#6`・`#7` ＋ 既存Build Pages非有効方針）**:
  - `require_pages_stopped`: Build リポジトリは GitHub Pages を有効化しない方針（`has_pages == false`・Pages API `404`）
  - `clean_build.actions_policy`（G1 `#5`）: 推奨 `enabled=true`, `allowed_actions=all`, `sha_pinning_required=true`
  - `clean_build.workflow_permissions`（G1 `#6`）: 推奨 最小権限（`default_workflow_permissions=read`、必要ジョブのみ明示）
  - `clean_build.main_protection`（G1 `#7`）: `main` ブランチ保護有効化（必須チェック `resolver`・`enforce_admins=true`・PR必須・フォースプッシュ禁止）

---

## 2. 観測タイミング

- **前提条件**: オーナー一括承認（G1 `#1652` / `#1651` の項目 `#5`〜`#7` 確定済み）が完了し、前手順 **`B-2`（`#1657`）および `B-3`（`#1659`）がいずれも `PASS`** であること。
- **実施する時点**: 手順 **`B-4`（`1512723678` 新 `pgextwin/build` への Actions ポリシー・ワークフロー権限・`main` ブランチ保護適用および Build Pages 非有効確認）を実施した直後**、かつ次手順 **`B-5`（`enable_pvr`：Private Vulnerability Reporting 有効化）→ `B-6`（Secret名・App連携棚卸し）→ `B-7`（`verify_line_identity` 最終確認）** および後続の `catalog` 系統（`C-1..8`）へ進む前。
- **承認前の扱い**: 承認前の実リポ設定変更は禁止のため、すべての記録項目は空欄（`null`）のまま維持します。

---

## 3. 観測方法（4点リードバック）

手順 `B-4` の実行直後に、以下4点を順に確認します（私的トークン・個人アカウントID・Secret実値は記録時に黒塗り）。

1. **Build Pages 非有効化リードバック（`require_pages_stopped`）**:
   - `repos/pgextwin/build` の `id == 1512723678`・`has_pages == false` を取得し、`repos/pgextwin/build/pages` が HTTP `404`（Pages 未設定）であることを確認する。
2. **Actions ポリシー＆ワークフロー権限リードバック（G1 `#5`・`#6`）**:
   - `repos/pgextwin/build/actions/permissions` および `repos/pgextwin/build/actions/permissions/workflow` を取得し、オーナー承認値（推奨: `enabled == true`・`allowed_actions == "all"`・`sha_pinning_required == true`・`default_workflow_permissions == "read"`）と完全一致することを確認する。
3. **`main` ブランチ保護リードバック（G1 `#7`・`protect_main`）**:
   - `repos/pgextwin/build/branches/main/protection` を取得し、オーナー承認値（必須ステータスチェックに `resolver` を含むこと、`enforce_admins.enabled == true`、PR必須、フォースプッシュ禁止 `allow_force_pushes.enabled == false`）が有効であることを確認する。
4. **退避側 `pgextwin/build-dev` 非接触維持確認**:
   - `repos/pgextwin/build-dev` の `id == 1405931353`・`private == true`・Actions 無効が維持されており、誤って退避側へ設定適用されていないことを確認する。

---

## 4. 合格判定条件（4条件すべて必須）

以下の **4条件すべて** を満たした場合のみ、手順 `B-4` を **合格（`PASS`）** と判定し、次手順 **`B-5`（Private Vulnerability Reporting 有効化 `enable_pvr`）** → `B-6` → `B-7` へ進みます。

1. **対象ID・Build Pages非有効確認**: `pgextwin/build` の `id == 1512723678`・`private == false`・`has_pages == false` かつ Pages API が `404` であること
2. **Actions・最小権限一致**: `actions_policy`（G1 `#5`）および `workflow_permissions`（G1 `#6`）がオーナー確定値どおりであること
3. **`main` ブランチ保護一致**: `main` ブランチ保護（G1 `#7`）が有効で、必須チェック `resolver`・`enforce_admins=true`・PR必須・フォースプッシュ禁止が揃っていること
4. **退避側 `build-dev` 無影響**: `pgextwin/build-dev`（`id == 1405931353`）の `private == true`・Actions 無効が維持されていること

---

## 5. 判定が付かない場合のフェイルクローズ扱い

以下のいずれかに該当する場合は **判定不能（`UNRESOLVED`）** とみなし、**即座に停止して次手順 `B-5`（PVR有効化）以降および `catalog` 系統（`C-1..8`）へ進みません**。推測で合格と記録することは禁止です。

- 設定適用直後の反映遅延により、ブランチ保護 API または Actions Permissions API が一時的に `404`・旧値・`5xx`・タイムアウトを返す場合
- 権限不足や一時障害により4点のうち1点でもリードバック取得できない場合
- **再確認手順**:
  1. **30秒間隔で最大2回** まで上記4点リードバックを再実行する。
  2. 2回再確認しても4条件がすべて揃わない場合は、下記の「切り戻し判定条件」へ移行する。

---

## 6. 切り戻し判定条件（`BR-1..5`・`#1519` 接続）

以下の **いずれか1件でも** 該当した場合は、**即時切り戻し対象（`ROLLBACK_REQUIRED`）** と判定し、次手順 `B-5`〜`B-7`・後続の `catalog` 系統（`C-1..8`）・`#1632`〜`#1418` を完全停止のうえ、既存の切り戻し手順 **`BR-1..5`**（必要に応じ `BR-1` で `1512723678` を `build-clean-candidate` へ戻し、`BR-2`〜`BR-5` で `1405931353` を復帰確認）および切り戻し判断シート **`#1519`** に従います。

1. **ID不一致・誤対象設定**: `pgextwin/build` の `id` が `1512723678` でない、または退避側 `pgextwin/build-dev`（`1405931353`）の Actions を誤って再有効化／公開化してしまった場合
2. **保護・最小権限・SHAピン留めの未適用残存**: 2回再確認しても `main` ブランチ保護（`resolver`・`enforce_admins=true`・フォースプッシュ禁止）または `sha_pinning_required=true`／最小権限 `read` が反映されず、未保護・過剰権限のまま公開状態が続く場合
3. **Build Pages 誤有効化・恒常API障害**: 新 `pgextwin/build` で意図せず GitHub Pages が有効化（`has_pages == true`）された、または2回再確認しても設定APIが解決不能な場合

---

## 7. 判定記録テンプレート（記録項目のみ・実値はすべて空欄）

※承認前・未実行のため、実値欄はすべて空欄のままです。手順 `B-4` 実行時に実測値のみを記入してください（機械可読版: `b4-runtime-observation-record-template.json`）。

| 記録項目 | 記入内容（`B-4` 実行時に入力・現在は空欄） |
|---|---|
| 観測日時（UTC / JST） |  |
| 前手順 `B-3` 合格参照（`#1659` 判定結果） |  |
| G1承認参照（`#1652` / `#1651` 項目 `#5`・`#6`・`#7` 確定値） |  |
| `pgextwin/build` ID・Pages確認（`id == 1512723678`・`has_pages == false`・Pages API `404`） |  |
| `pgextwin/build` Actionsポリシー（`enabled` / `allowed_actions` / `sha_pinning_required`） |  |
| `pgextwin/build` ワークフロー権限（`default_workflow_permissions`） |  |
| `pgextwin/build` `main` ブランチ保護（必須チェック `resolver` / `enforce_admins` / PR必須 / フォースプッシュ禁止） |  |
| 退避側 `pgextwin/build-dev` 維持確認（`id == 1405931353`・`private == true`・Actions無効） |  |
| 再確認回数（0〜2） |  |
| 最終判定（`PASS` / `UNRESOLVED` / `ROLLBACK_REQUIRED`） |  |
| 切り戻し判断・実行参照（該当時のみ `BR-1..5`・`#1519`） |  |
| 記録者・備考 |  |
