# Phase B 手順 B-5 実行時観測・切り戻し判定 直接入力パック（新 `pgextwin/build` Private Vulnerability Reporting 有効化直後）

**ステータス: 実行時観測・切り戻し判定の直接入力パック作成のみ（Phase B手順B-5実行時観測・切り戻し判定の直接入力パック `0/1 → 1/1`・実Phase B `0/2`・実G1 `0/1` 維持）**
※既存オープンPR・既存パック一覧との重複確認の結果、`#1660`（`B-4`）・`#1659`（`B-3`）・`#1657`（`B-2`）・`#1653`（`C-2`）・`#1656`（`C-3`）・`#1655`（`C-4`）・`#1652`/`#1651`/`#1650`、ならびに dot 担当の合成予行/ランナー（`#1654`・`#1658` 等）のいずれにも **`B-5`** の実行時観測・切り戻し判定直接入力パックが存在しないことを確認しました。`#1595`（`phase_b_execution_input.py` / `phase_b_github_adapter.py`）・`#1616`・`#1417` に基づき、`B-4`（`#1660`）の直後に実施する **`B-5`**（新 `pgextwin/build`［`repositoryId: 1512723678`］への Private Vulnerability Reporting 有効化 `enable_pvr`）の直接入力パックを作成しました。正式収録・公開・実署名・マージ・リポ操作・上流送信・外部登録・課金は一切行っていません。

---

## 1. 観測対象

- **対象工程**: Phase B `build` 系統切替 手順 **`B-5`**（新 `pgextwin/build` の Private Vulnerability Reporting［PVR］有効化、`#1595` 準拠 `enable_pvr`）
- **対象リポジトリ（exact target `#1616` 準拠）**:
  1. **PVR有効化対象**: リポジトリID **`1512723678`**（手順 `B-3` 改名昇格・`B-4` 保護/Actions適用済みの新 **`pgextwin/build`［Public］**）
  2. **退避側（非接触・維持確認）**: リポジトリID **`1405931353`**（手順 `B-2` 退避済みの **`pgextwin/build-dev`［Private］** が未変更・非公開・Actions無効のまま維持されていること）
- **確認する状態（`#1595` `phase_b_github_adapter.py` 準拠）**:
  - `PUT /repos/pgextwin/build/private-vulnerability-reporting` 実行後のリードバック `GET /repos/pgextwin/build/private-vulnerability-reporting` が `enabled == true` を返すこと
  - `B-4` で確定済みの `pgextwin/build` 公開状態・`has_pages == false`・`main` ブランチ保護・Actions/最小権限、および退避側 `pgextwin/build-dev` の非公開/Actions無効状態に退行がないこと

---

## 2. 観測タイミング

- **前提条件**: オーナー一括承認（G1 `#1652` / `#1651`）が完了し、前手順 **`B-2`（`#1657`）・`B-3`（`#1659`）・`B-4`（`#1660`）がいずれも `PASS`** であること。
- **実施する時点**: 手順 **`B-5`（`1512723678` 新 `pgextwin/build` への `enable_pvr` 有効化）を実施した直後**、かつ次手順 **`B-6`（Secret名・App連携棚卸し、`#1417` 参照）→ `B-7`（`verify_line_identity` 最終確認、`#1595` 参照）** および後続の `catalog` 系統（`C-1..8`）へ進む前。
- **承認前の扱い**: 承認前の実リポ設定変更は禁止のため、すべての記録項目は空欄（`null`）のまま維持します。

---

## 3. 観測方法（3点リードバック）

手順 `B-5` の実行直後に、以下3点を順に確認します（私的トークン・個人アカウントIDは記録時に黒塗り）。

1. **新 `pgextwin/build` の PVR API リードバック（`enable_pvr`）**:
   - `GET /repos/pgextwin/build/private-vulnerability-reporting` を呼び出し、`enabled == true` を確認する。あわせて `repos/pgextwin/build` の `id == 1512723678`・`full_name == "pgextwin/build"`・`private == false`・`has_pages == false` を再確認する。
2. **公開 Security 導線の非破壊確認＆ `B-4` 設定非退行確認**:
   - 未ログイン（匿名）アクセスで `https://github.com/pgextwin/build/security` が HTTP `200` で閲覧可能であること、および `B-4` 適用済みの `main` ブランチ保護・Actions ポリシー（`sha_pinning_required == true`）が変化していないことを確認する。
3. **退避側 `pgextwin/build-dev` 非接触維持確認**:
   - `repos/pgextwin/build-dev` の `id == 1405931353`・`private == true`・Actions 無効が維持されており、誤って退避側へ操作していないことを確認する。

---

## 4. 合格判定条件（4条件すべて必須）

以下の **4条件すべて** を満たした場合のみ、手順 `B-5` を **合格（`PASS`）** と判定し、次手順 **`B-6`（Secret名・App連携棚卸し）** → **`B-7`（`verify_line_identity` 最終確認）** へ進みます。

1. **対象ID・公開状態一致**: `pgextwin/build` の `id == 1512723678`・`private == false`・`has_pages == false` であること
2. **PVR有効化一致**: `GET /repos/pgextwin/build/private-vulnerability-reporting` が `enabled == true` を返すこと
3. **Security導線＆`B-4`非退行**: 匿名アクセスで `https://github.com/pgextwin/build/security` が HTTP `200` を返し、`main` ブランチ保護・Actions設定に退行がないこと
4. **退避側 `build-dev` 無影響**: `pgextwin/build-dev`（`id == 1405931353`）の `private == true`・Actions 無効が維持されていること

---

## 5. 判定が付かない場合のフェイルクローズ扱い

以下のいずれかに該当する場合は **判定不能（`UNRESOLVED`）** とみなし、**即座に停止して次手順 `B-6`（Secret名・App連携棚卸し）・`B-7`（最終確認）および `catalog` 系統（`C-1..8`）へ進みません**。推測で合格と記録することは禁止です。

- PVR 有効化直後の反映遅延により、`GET /repos/pgextwin/build/private-vulnerability-reporting` が一時的に `enabled == false`・`404`・`5xx`・タイムアウトを返す場合
- 権限不足や一時障害により3点リードバックのいずれかを取得できない場合
- **再確認手順**:
  1. **30秒間隔で最大2回** まで上記3点リードバックを再実行する。
  2. 2回再確認しても4条件がすべて揃わない場合は、下記の「切り戻し判定条件」へ移行する。

---

## 6. 切り戻し判定条件（`BR-1..5`・`#1519` 接続）

以下の **いずれか1件でも** 該当した場合は、**即時切り戻し対象（`ROLLBACK_REQUIRED`）** と判定し、次手順 `B-6`・`B-7`・後続の `catalog` 系統（`C-1..8`）・`#1632`〜`#1418` を完全停止のうえ、既存の切り戻し手順 **`BR-1..5`** および切り戻し判断シート **`#1519`** に従います。

1. **ID不一致・誤対象操作**: `pgextwin/build` の `id` が `1512723678` でない、または退避側 `pgextwin/build-dev`（`1405931353`）を誤って公開化・設定変更してしまった場合
2. **PVR未有効の恒常残存**: 2回再確認しても `private-vulnerability-reporting` が `enabled == true` にならず、脆弱性報告窓口が未整備のまま公開継続となる場合
3. **`B-4`設定退行・恒常API障害**: `main` ブランチ保護や Actions ポリシーが崩れた、または2回再確認しても API が解決不能な場合

---

## 7. 判定記録テンプレート（記録項目のみ・実値はすべて空欄）

※承認前・未実行のため、実値欄はすべて空欄のままです。手順 `B-5` 実行時に実測値のみを記入してください（機械可読版: `b5-runtime-observation-record-template.json`）。

| 記録項目 | 記入内容（`B-5` 実行時に入力・現在は空欄） |
|---|---|
| 観測日時（UTC / JST） |  |
| 前手順 `B-4` 合格参照（`#1660` 判定結果） |  |
| G1承認参照（`#1652` / `#1651` 確定参照） |  |
| `pgextwin/build` ID・公開・Pages確認（`id == 1512723678`・`private == false`・`has_pages == false`） |  |
| `pgextwin/build` PVR API結果（`GET /private-vulnerability-reporting` の `enabled`） |  |
| 匿名Security導線HTTPステータス（`https://github.com/pgextwin/build/security` が `200` であること） |  |
| `B-4` 設定非退行確認（`main`保護・Actions `sha_pinning_required` 維持） |  |
| 退避側 `pgextwin/build-dev` 維持確認（`id == 1405931353`・`private == true`・Actions無効） |  |
| 再確認回数（0〜2） |  |
| 最終判定（`PASS` / `UNRESOLVED` / `ROLLBACK_REQUIRED`） |  |
| 切り戻し判断・実行参照（該当時のみ `BR-1..5`・`#1519`） |  |
| 記録者・備考 |  |
