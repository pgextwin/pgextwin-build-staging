# Phase B 手順 B-3 実行時観測・切り戻し判定 直接入力パック（`pgextwin/build-clean-candidate` → `pgextwin/build`［Public］改名昇格直後）

**ステータス: 実行時観測・切り戻し判定の直接入力パック作成のみ（Phase B手順B-3実行時観測・切り戻し判定の直接入力パック `0/1 → 1/1`・実Phase B `0/2`・実G1 `0/1` 維持）**
※既存オープンPR・既存パック一覧との重複確認の結果、Phase B `build` 系統の `B-2`（`#1657`）および `catalog` 系統の `C-2`（`#1653`）・`C-3`（`#1656`）・`C-4`（`#1655`）、ならびに `#1652`/`#1651`/`#1650`・dot 担当の G1 コードランナー（`#1654`・`#1658` 等）のいずれにも **`B-3`** の実行時観測・切り戻し判定直接入力パックが存在しないことを確認しました。そこで、`B-2`（`#1657`）の直後に続く処理順で最も早い未被覆ステップ **`B-3`**（`#1616` exact target 準拠：リポジトリID `1512723678` `pgextwin/build-clean-candidate`［Public］ → `pgextwin/build`［Public］改名昇格）を作成しました。正式収録・公開・実署名・マージ・リポ操作・上流送信は一切行っていません。

---

## 1. 観測対象

- **対象工程**: Phase B `build` 系統切替 手順 **`B-3`**（clean 候補の正規 `pgextwin/build` への改名昇格）
- **対象リポジトリ（exact target `#1616` 準拠）**:
  1. **昇格側**: リポジトリID **`1512723678`**（`pgextwin/build-clean-candidate`［Public］ → **`pgextwin/build`［Public］**）
  2. **退避側（非接触・維持確認）**: リポジトリID **`1405931353`**（前手順 `B-2` で退避済みの **`pgextwin/build-dev`［Private］** が未変更・非公開・Actions無効のまま維持されていること）
- **確認する状態**: 正規名 `pgextwin/build` が確実に clean 候補リポジトリ（`id == 1512723678`）へ差し替わり、Public・非アーカイブ・`default_branch == "main"`・改名前と同一の `HEAD` コミットで匿名閲覧できること、かつ退避側 `pgextwin/build-dev`（`id == 1405931353`）が損なわれていないこと

---

## 2. 観測タイミング

- **前提条件**: オーナー一括承認（G1 `#1652` / `#1651`）が完了し、前手順 **`B-2`（`#1657`）が `PASS`**（`1405931353` が `pgextwin/build-dev`［Private］へ退避済み・`pgextwin/build` 名前空間解放済み）であること。
- **実施する時点**: 手順 **`B-3`（`1512723678` `pgextwin/build-clean-candidate` → `pgextwin/build` 改名昇格）を実施した直後**、かつ次手順 **`B-4..B-7`（新 `pgextwin/build` へのG1承認済み7項目設定 `#1`〜`#7` 適用）** および後続の `catalog` 系統（`C-1..8`）へ進む前。
- **承認前の扱い**: 承認前の実リポ改名・設定変更は禁止のため、すべての記録項目は空欄（`null`）のまま維持します。

---

## 3. 観測方法（3点リードバック）

手順 `B-3` の実行直後に、以下3点を順に確認します（私的トークン・個人アカウントIDは記録時に黒塗り）。

1. **新 `pgextwin/build` の Repos API & `main` HEAD リードバック**:
   - `pgextwin/build` のリポジトリメタデータと `main` ブランチ参照を取得し、`id == 1512723678`・`full_name == "pgextwin/build"`・`private == false`・`archived == false`・`default_branch == "main"`・`main` HEAD SHA が改名前 `build-clean-candidate` と一致することを確認する。
2. **匿名公開アクセス＆旧名リダイレクト確認**:
   - 未ログイン（匿名）アクセスで `https://github.com/pgextwin/build` が HTTP `200` で閲覧可能であること、および旧名 `pgextwin/build-clean-candidate` に独立リポジトリが残存せず新 `pgextwin/build` 側へ解決されることを確認する。
3. **退避側 `pgextwin/build-dev` の維持確認**:
   - `pgextwin/build-dev` の Repos API と匿名アクセスを再確認し、`id == 1405931353`・`private == true`・匿名 `404`・Actions 無効（`B-2` 完了状態）が維持されていることを確認する。

---

## 4. 合格判定条件（4条件すべて必須）

以下の **4条件すべて** を満たした場合のみ、手順 `B-3` を **合格（`PASS`）** と判定し、次手順 **`B-4..B-7`**（新 `pgextwin/build` へのG1一括判断 `#1`〜`#7`：`homepage`・`topics`・`has_wiki`・`has_discussions`・`actions_policy`・`workflow_permissions`・`main_protection` の適用および整合確認）へ進みます。

1. **昇格先ID・名前・公開状態一致**: `pgextwin/build` の `id == 1512723678`・`full_name == "pgextwin/build"`・`private == false`・`archived == false`・`default_branch == "main"` であること
2. **履歴・HEAD 一致**: 新 `pgextwin/build` の `main` HEAD SHA が改名前 `pgextwin/build-clean-candidate` の実測 HEAD SHA と完全一致すること
3. **匿名公開閲覧＆旧名整合**: 未ログインアクセスで `https://github.com/pgextwin/build` が HTTP `200` を返し、旧名 `pgextwin/build-clean-candidate` が独立リポとして残存していないこと
4. **退避側 `build-dev` 非接触維持**: `pgextwin/build-dev` の `id == 1405931353`・`private == true`・匿名 `404`・Actions 無効が維持されていること

---

## 5. 判定が付かない場合のフェイルクローズ扱い

以下のいずれかに該当する場合は **判定不能（`UNRESOLVED`）** とみなし、**即座に停止して次手順 `B-4..B-7`（設定適用）および `catalog` 系統（`C-1..8`）へ進みません**。推測で合格と記録することは禁止です。

- 改名直後の反映遅延により、`pgextwin/build` の API または Web 応答が一時的に `404`・旧リダイレクト残存・`5xx`・タイムアウトを返す場合
- `main` ブランチ参照の取得が一時的に失敗し、改名前 HEAD SHA と照合できない場合
- **再確認手順**:
  1. **30秒間隔で最大2回** まで上記3点リードバックを再実行する。
  2. 2回再確認しても4条件がすべて揃わない場合は、下記の「切り戻し判定条件」へ移行する。

---

## 6. 切り戻し判定条件（`BR-1..5`［`BR-2` / `BR-5`］・`#1519` 接続）

以下の **いずれか1件でも** 該当した場合は、**即時切り戻し対象（`ROLLBACK_REQUIRED`）** と判定し、次手順 `B-4..B-7`・後続の `catalog` 系統（`C-1..8`）・`#1632`〜`#1418` を完全停止のうえ、既存の切り戻し手順 **`BR-2` / `BR-5`（`BR-1..5`）** および切り戻し判断シート **`#1519`** に従います。

1. **ID不一致・誤対象昇格**: `pgextwin/build` の `id` が `1512723678` でない（旧 `1405931353` や別リポが応答する）、または `main` HEAD SHA が改名前 `build-clean-candidate` と一致しない場合
2. **公開状態異常・匿名閲覧不可**: 2回再確認しても `pgextwin/build` が `private == true`・`archived == true`、または匿名 HTTP `200` で閲覧できない場合
3. **退避側破損・恒常API障害**: 退避側 `pgextwin/build-dev`（`1405931353`）の非公開/Actions無効状態が崩れた、または2回再確認しても `pgextwin/build` が解決不能な場合

---

## 7. 判定記録テンプレート（記録項目のみ・実値はすべて空欄）

※承認前・未実行のため、実値欄はすべて空欄のままです。手順 `B-3` 実行時に実測値のみを記入してください（機械可読版: `b3-runtime-observation-record-template.json`）。

| 記録項目 | 記入内容（`B-3` 実行時に入力・現在は空欄） |
|---|---|
| 観測日時（UTC / JST） |  |
| 前手順 `B-2` 合格参照（`#1657` 判定結果） |  |
| G1承認参照（`#1652` / `#1651` build目標 `#1`〜`#7` 確定参照） |  |
| `pgextwin/build` API結果（`id` / `full_name` / `private` / `archived` / `default_branch`） |  |
| `pgextwin/build` `main` HEAD SHA（改名前 `build-clean-candidate` との一致確認） |  |
| 匿名読取HTTPステータス（`https://github.com/pgextwin/build` が `200` であること） |  |
| 旧名 `pgextwin/build-clean-candidate` 解決結果（独立リポ未残存確認） |  |
| 退避側 `pgextwin/build-dev` 維持確認（`id == 1405931353`・`private == true`・匿名 `404`・Actions無効） |  |
| 再確認回数（0〜2） |  |
| 最終判定（`PASS` / `UNRESOLVED` / `ROLLBACK_REQUIRED`） |  |
| 切り戻し判断・実行参照（該当時のみ `BR-2` / `BR-5`・`#1519`） |  |
| 記録者・備考 |  |
