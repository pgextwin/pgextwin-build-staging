# Phase B 手順 B-2 実行時観測・切り戻し判定 直接入力パック（旧 `pgextwin/build` → `pgextwin/build-dev`［Private］退避直後）

**ステータス: 実行時観測・切り戻し判定の直接入力パック作成のみ（Phase B手順B-2実行時観測・切り戻し判定の直接入力パック `0/1 → 1/1`・実Phase B `0/2`・実G1 `0/1` 維持）**
※既存パック照合の結果、Phase B `catalog` 系統の `C-2`（`#1653`）・`C-3`（`#1656`）・`C-4`（`#1655`）は被覆済みである一方、先行する **`build` 系統（`B-1..7`）** の実行時観測・切り戻し判定パックが未作成だったため、処理順で最も早い **`B-2`**（`#1616` exact target 準拠：リポジトリID `1405931353` 旧 `pgextwin/build`［Public］→ `pgextwin/build-dev`［Private］退避＋Actions無効化）を作成しました。dot 担当の G1 コードランナー（`#1654` 等）とは重複させていません。正式収録・公開・実署名・マージ・リポ操作・上流送信は一切行っていません。

---

## 1. 観測対象

- **対象工程**: Phase B `build` 系統切替 手順 **`B-2`**（旧 `pgextwin/build` の退避・非公開化・Actions無効化）
- **対象リポジトリ（exact target `#1616` 準拠）**:
  1. **退避側**: リポジトリID **`1405931353`**（旧 `pgextwin/build`［Public］ → **`pgextwin/build-dev`［Private］**）
  2. **昇格待機側（非接触確認）**: リポジトリID **`1512723678`**（次手順 `B-3` 対象の `pgextwin/build-clean-candidate`［Public］が未変更のまま残存していること）
- **確認する状態**: `pgextwin/build` 名前空間が確実に解放され、退避先 `pgextwin/build-dev` が Private・ID一致・Actions無効（G1一括判断 `#15` 推奨）となっていること

---

## 2. 観測タイミング

- **前提条件**: オーナー一括承認（G1 `#1652` / `#1651`）が完了し、`pgextwin/build-dev` の名前空き（`#1622`）確認済みであること。
- **実施する時点**: 手順 **`B-2`（`1405931353` の `pgextwin/build-dev` 改名・Private化・Actions無効化）を実施した直後**、かつ次手順 **`B-3`（`1512723678` `pgextwin/build-clean-candidate` → `pgextwin/build` 改名昇格）へ進む前**。
- **承認前の扱い**: 承認前の実リポ改名・非公開化は禁止のため、すべての記録項目は空欄（`null`）のまま維持します。

---

## 3. 観測方法（3点リードバック）

手順 `B-2` の実行直後に、以下3点を順に確認します（私的トークン・個人アカウントIDは記録時に黒塗り）。

1. **退避先 `pgextwin/build-dev` の Repos API リードバック**:
   - `pgextwin/build-dev` のリポジトリメタデータを取得し、`id == 1405931353`・`full_name == "pgextwin/build-dev"`・`private == true` を確認する。
2. **退避先 Actions 無効化＆進行中ジョブ確認**:
   - `pgextwin/build-dev` の Actions Permissions API を読み取り、`enabled == false`（G1一括判断 `#15` 推奨案採用時）および進行中ワークフロー `0` 件を確認する。
3. **旧名解放・匿名非公開確認・昇格待機側確認**:
   - 匿名アクセスで `pgextwin/build-dev` が `404`（Private非露出）であること、`pgextwin/build` に独立リポが残存せず `B-3` 改名可能な状態であること、および `pgextwin/build-clean-candidate`（`id == 1512723678`）が正常待機中であることを確認する。

---

## 4. 合格判定条件（4条件すべて必須）

以下の **4条件すべて** を満たした場合のみ、手順 `B-2` を **合格（`PASS`）** と判定し、次手順 **`B-3`（`1512723678` `pgextwin/build-clean-candidate` → `pgextwin/build` 改名昇格）** へ進みます。

1. **ID・名前・Private一致**: `pgextwin/build-dev` の `id == 1405931353` かつ `private == true` であること
2. **匿名非露出確認**: 未ログイン（匿名）アクセスで `pgextwin/build-dev` が `404`（非公開）であること
3. **退避先Actions停止**: `pgextwin/build-dev` の Actions が承認設定どおり（推奨 `enabled == false`）で、進行中ジョブが `0` 件であること
4. **次手順前提OK**: `pgextwin/build-clean-candidate` の `id == 1512723678`・`private == false` が維持され、`B-3` の改名先 `pgextwin/build` が解放済みであること

---

## 5. 判定が付かない場合のフェイルクローズ扱い

以下のいずれかに該当する場合は **判定不能（`UNRESOLVED`）** とみなし、**即座に停止して手順 `B-3`（新 `pgextwin/build` 改名昇格）へ進みません**。推測で合格と記録することは禁止です。

- 改名・非公開化直後の反映遅延により、`pgextwin/build-dev` の API 応答が一時的に `404` または `5xx`／タイムアウトを返す場合
- Actions 無効化設定の反映待ちで一時的に前状態が返る場合
- **再確認手順**:
  1. **30秒間隔で最大2回** まで上記3点リードバックを再実行する。
  2. 2回再確認しても4条件がすべて揃わない場合は、下記の「切り戻し判定条件」へ移行する。

---

## 6. 切り戻し判定条件（`BR-1..5`［`BR-3` / `BR-5`］・`#1519` 接続）

以下の **いずれか1件でも** 該当した場合は、**即時切り戻し対象（`ROLLBACK_REQUIRED`）** と判定し、手順 `B-3` および後続の `catalog` 系統（`C-1..8`）・`#1632`〜`#1418` を完全停止のうえ、既存の切り戻し手順 **`BR-3` / `BR-5`（`BR-1..5`）** および切り戻し判断シート **`#1519`** に従います。

1. **ID不一致・誤対象操作**: `pgextwin/build-dev` の `id` が `1405931353` でない、または `1512723678`（clean候補）側を誤って変更してしまった場合
2. **非公開化失敗・露出残存**: 2回再確認しても `pgextwin/build-dev` が `private == false`（Publicのまま）または匿名HTTP 200で閲覧可能な場合
3. **恒常API障害・Actions誤稼働**: 2回再確認しても `pgextwin/build-dev` が解決不能、または退避先で Actions が有効のまま意図しないワークフローが稼働し続ける場合

---

## 7. 判定記録テンプレート（記録項目のみ・実値はすべて空欄）

※承認前・未実行のため、実値欄はすべて空欄のままです。手順 `B-2` 実行時に実測値のみを記入してください（機械可読版: `b2-runtime-observation-record-template.json`）。

| 記録項目 | 記入内容（`B-2` 実行時に入力・現在は空欄） |
|---|---|
| 観測日時（UTC / JST） |  |
| G1承認参照（`#1652` / `#1651` 項目 `#15` 確定値） |  |
| `pgextwin/build-dev` API結果（`id` / `full_name` / `private`） |  |
| `pgextwin/build-dev` Actions設定（`enabled`・進行中ジョブ件数） |  |
| 匿名読取HTTPステータス（`pgextwin/build-dev` が `404` であること） |  |
| `pgextwin/build-clean-candidate` 待機確認（`id == 1512723678`・`private == false`） |  |
| 再確認回数（0〜2） |  |
| 最終判定（`PASS` / `UNRESOLVED` / `ROLLBACK_REQUIRED`） |  |
| 切り戻し判断・実行参照（該当時のみ `BR-3` / `BR-5`・`#1519`） |  |
| 記録者・備考 |  |
