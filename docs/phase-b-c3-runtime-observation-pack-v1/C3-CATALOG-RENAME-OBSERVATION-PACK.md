# Phase B 手順 C-3 実行時観測・切り戻し判定 直接入力パック（`catalog-clean-candidate` → `pgextwin/catalog` 改名昇格直後）

**ステータス: 実行時観測・切り戻し判定の直接入力パック作成のみ（Phase B手順C-3実行時観測・切り戻し判定の直接入力パック `0/1 → 1/1`・実Phase B `0/2`・実G1 `0/1`・`registry 0/1` 維持）**
※本資料は、手順 `C-2`（旧 `pgextwin/catalog` 退避＋Pages停止観測：`#1653`）、手順 `C-4`（新 `pgextwin/catalog` Pages有効化観測：`#1655`）、および dot 担当の G1 実コード統合ランナーと重複しない範囲で、**手順 `C-3`（リポジトリID `1512723737`: `pgextwin/catalog-clean-candidate`［Public］→ `pgextwin/catalog`［Public］改名昇格）実施直後**の合格確認・フェイルクローズ・切り戻し判定を現場でそのまま使える平易な日本語へまとめた直接入力シートです。正式収録・公開・署名・マージ・リポジトリ操作・上流送信・外部登録・課金は一切行っていません。

---

## 1. 観測対象

- **対象工程**: Phase B `catalog` 系統切替 手順 **`C-3`**（clean 候補リポジトリの本番名昇格）
- **対象リポジトリ（exact target `#1616` 準拠）**:
  1. **昇格側**: リポジトリID **`1512723737`**（`pgextwin/catalog-clean-candidate`［Public］ → **`pgextwin/catalog`［Public］**）
  2. **退避側（整合確認）**: リポジトリID **`1405939279`**（手順 `C-2` で退避済みの **`pgextwin/catalog-dev`［Private］**）
- **確認する状態**: 名前とリポジトリIDの取り違えがなく、新 `pgextwin/catalog` が Public・`main` ブランチ・正しい HEAD コミットで匿名参照可能な状態になっていること

---

## 2. 観測タイミング

- **前提条件**: 手順 `C-2`（旧 `pgextwin/catalog` の `catalog-dev` 退避および `#1653` `legacy_catalog.existing_pages_stop_observed = true` 確定）が完了していること。
- **実施する時点**: 手順 **`C-3`（`1512723737` の `pgextwin/catalog` への改名昇格）を実施した直後**、かつ手順 **`C-4`（新 `pgextwin/catalog` の GitHub Pages 有効化 `#1655`）へ進む前**。
- **承認前の扱い**: 承認前の実リポジトリ改名・操作は禁止のため、すべての記録項目は空欄（`null`）のまま維持します。

---

## 3. 観測方法（3点リードバック）

手順 `C-3` の実行直後に、以下3点を順に確認します（私的トークンやアカウントIDは記録時に黒塗り）。

1. **新 `pgextwin/catalog` の Repos API リードバック**:
   - `pgextwin/catalog` のリポジトリメタデータを取得し、`id == 1512723737`・`full_name == "pgextwin/catalog"`・`private == false`・`archived == false`・`default_branch == "main"` を確認する。
2. **退避先 `pgextwin/catalog-dev` とのID分離確認**:
   - `pgextwin/catalog-dev` のリポジトリメタデータを取得し、`id == 1405939279`・`private == true` であること（新旧IDの逆転・重複がないこと）を確認する。
3. **匿名参照・`main` HEAD SHA 一致確認**:
   - 未ログイン（匿名）アクセスで `pgextwin/catalog` の公開読取が HTTP 200 であること、および `main` ブランチの HEAD コミットSHAが切替直前の `catalog-clean-candidate` 確定SHAと完全一致することを確認する。

---

## 4. 合格判定条件（4条件すべて必須）

以下の **4条件すべて** を満たした場合のみ、手順 `C-3` を **合格（`PASS`）** と判定し、次手順 **`C-4`（新 `pgextwin/catalog` の Pages 有効化 `#1655`）** へ進みます。

1. **ID・名前・公開区分一致**: `pgextwin/catalog` の `id == 1512723737`、`private == false`、`archived == false` であること
2. **退避側ID分離維持**: `pgextwin/catalog-dev` の `id == 1405939279`、`private == true` であり、ID取り違えが `0` 件であること
3. **ブランチ・HEAD一致**: `pgextwin/catalog` の `default_branch == "main"` であり、HEAD コミットSHAが昇格前の clean 候補確定SHAと完全一致すること
4. **匿名到達性 200**: 匿名でのリポジトリ参照が HTTP 200 で応答し、`C-4` の Pages 有効化へ進める状態であること

---

## 5. 判定が付かない場合のフェイルクローズ扱い

以下のいずれかに該当する場合は **判定不能（`UNRESOLVED`）** とみなし、**即座に停止して手順 `C-4`（Pages有効化 `#1655`）へ進みません**。推測で合格と記録することは禁止です。

- 改名直後の反映遅延により `pgextwin/catalog` が一時的に `404` または `5xx`／ネットワークエラーを返す場合
- リポジトリメタデータまたは `main` HEAD の取得が一時的にタイムアウトした場合
- **再確認手順**:
  1. **30秒間隔で最大2回** まで上記3点リードバックを再実行する。
  2. 2回再確認しても4条件がすべて揃わない場合は、下記の「切り戻し判定条件」へ移行する。

---

## 6. 切り戻し判定条件（`CR-1..6`［`CR-2` / `CR-6`］・`#1519` 接続）

以下の **いずれか1件でも** 該当した場合は、**即時切り戻し対象（`ROLLBACK_REQUIRED`）** と判定し、手順 `C-4` および後続工程（`#1632`〜`#1418`）を完全停止のうえ、既存の切り戻し手順 **`CR-2` / `CR-6`（`CR-1..6`）** および切り戻し判断シート **`#1519`** に従います。

1. **リポジトリID不一致・取り違え**: `pgextwin/catalog` の `id` が `1512723737` でない、または `pgextwin/catalog-dev` の `id` が `1405939279` でない場合
2. **公開区分・状態異常**: 新 `pgextwin/catalog` が `private == true` または `archived == true`、あるいは退避先 `pgextwin/catalog-dev` が `private == false` のまま露出している場合
3. **恒常404・名前衝突・HEAD不一致**: 2回再確認しても `pgextwin/catalog` の名前解決失敗・名前衝突エラーが解消しない、または `main` HEAD SHA が昇格前確定値と不一致の場合

---

## 7. 判定記録テンプレート（記録項目のみ・実値はすべて空欄）

※承認前・未実行のため、実値欄はすべて空欄のままです。手順 `C-3` 実行時に実測値のみを記入してください（機械可読版: `c3-runtime-observation-record-template.json`）。

| 記録項目 | 記入内容（`C-3` 実行時に入力・現在は空欄） |
|---|---|
| 観測日時（UTC / JST） |  |
| 前提確認（`#1653` `C-2` 観測結果参照） |  |
| `pgextwin/catalog` API結果（`id` / `private` / `archived` / `default_branch`） |  |
| `pgextwin/catalog-dev` API結果（`id` / `private`） |  |
| `pgextwin/catalog` `main` HEAD SHA（昇格前確定SHAとの一致有無） |  |
| 匿名読取HTTPステータス・取得時刻 |  |
| 再確認回数（0〜2） |  |
| 最終判定（`PASS` / `UNRESOLVED` / `ROLLBACK_REQUIRED`） |  |
| 切り戻し判断・実行参照（該当時のみ `CR-2` / `CR-6`・`#1519`） |  |
| 記録者・備考 |  |
