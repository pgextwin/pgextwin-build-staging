# 非収録実表示 8/29→29/29（実ページ切替 0/21）オーナー承認提示パック（1枚・日本語）

**ステータス: オーナー承認提示のみ（非収録実表示 承認提示 `0/1 → 1/1`・非収録実表示 `8/29件`・実ページ切替 `0/21件` 維持）**
※優先順重複確認の結果、(1) 公開ドキュメント候補適用／clean本適用は既存ドラフトPR **#1636**（HEAD `8d9b368927c479d72f4246d2f115961ea8fdc401`）で作成済みのためスキップし、未作成の **(2) 非収録実表示（8/29件・実ページ切替 0/21件）** をオーナー一括承認用の1枚物提示パックとして作成しました。実切替・公開・正式収録・マージは一切行っていません。

---

## 1. 承認で何が起きるか（概要）

- **現状**: 本番 `pgextwin/catalog` の非収録（`cli-unsupported`）は **8/29件** のみ表示中。残り **21件**（EN/JA 42表示、最終確認日 `2026-12-21`）は候補側で検証済み（`#1621`）かつ本番 `schemaVersion: 1` 用の直接適用パッチ準備済み（`#1625`、`officialLabel.{en,ja}` 42件補完済み）。
- **承認後に起きること**: 単一正本 `site/data/not-included.json` へ21件パッチを適用し、既存スクリプトで **4面（`site/en/index.html`・`site/ja/index.html`・`README.md`・`README_ja.md`）** へ一括反映することで、**非収録実表示 `8/29 → 29/29件`（実ページ切替 `0/21 → 21/21件`）** を完了します。

---

## 2. 必要な真正入力と切替順序制約

| 項目 | 内容 | 出所・注意 |
|---|---|---|
| 21件直接適用パッチ | `catalog-live-not-included.patch`（全21件の `id`・`displayName`・`officialUrl`・`officialLabel`・`reason`・`lastReviewedOn: 2026-12-21`） | 準備済み（PR `#1625` `e1be9660`） |
| **切替順序制約（`sslutils`）** | 現行本番 `pgextwin/catalog:index.json` に `sslutils` が残存しているため、**Phase B の `index.json` 切替（`sslutils` 除外）と同時適用**が必須 | 他20件は現行 `index.json` と重複 `0` 件 |
| 候補側 EN↔JA リンク修正 | `site/{en,ja}/index.html` の相互 `<nav>` リンク修正2件 | 準備済み（PR `#1621` `ee8d9a3a`） |

---

## 3. 承認後の実行順と所要目安（計 約10〜15分）

| 順 | ステップ | 所要目安 | 実施内容 | 合格条件 |
|---:|---|---:|---|---|
| **1** | **正本 JSON パッチ適用** | 約2分 | Phase B `index.json` 切替と同時に `site/data/not-included.json` へ `#1625` パッチを適用 | `git apply` 成功・`cli-unsupported` が `8 → 29` 件・`sslutils` 重複 `0` |
| **2** | **4面自動生成・同期** | 約3分 | `scripts/build_pages.py` および `scripts/sync_not_included_readme.py --write` を実行 | `site/{en,ja}/index.html`・`README.md`・`README_ja.md` の4面同期完了 |
| **3** | **契約・回帰テスト** | 約3〜5分 | `tests/test_not_included.py`（`notIncludedCliUnsupported` 期待値 `8 → 29` 更新）を実行 | `validate_not_included_config`・README同期検証・全テスト PASS |
| **4** | **公開後4面照合** | 約2〜5分 | 未ログイン状態で EN/JA 29/29件表示・公式HTTPSリンク・非露出項目を確認（`#1629` `S1-3` 連動） | EN/JA とも `29/29` 件表示・重複 `0`・私的メモ/`pg_stat_kcache` 露出 `0` |

---

## 4. 証拠の残し方と中止条件（フェイルクローズ）

- **証拠の残し方（4点・UTCタイムスタンプ付き）**: 適用コミットSHA、`test_not_included.py` ＆ `sync_not_included_readme.py` 終了コード `0` ログ、EN/JA `29/29` 件照合出力、未ログイン公開ページスナップショット。
- **中止条件（1件でも該当したら即停止）**:
  1. `sslutils` が本番 `index.json` に残った状態で `validate_against_catalog` が失敗した場合
  2. `validate_not_included_config`・README同期チェック・`test_not_included.py` が1件でも失敗した場合
  3. 公開4面で `29/29` 件の欠落・重複・EN/JA対訳不整合、または私的メモ／`pg_stat_kcache` の露出が1件でも確認された場合

---

## 5. オーナー承認チェック（2点）

- [ ] **非収録21件の本番切替承認**: Phase B `index.json` 切替と同時に `#1625` パッチを適用し、4面を `8/29 → 29/29件` へ切り替えてよい。
- [ ] **フェイルクローズ承認**: テスト失敗・`sslutils` 順序不整合・件数欠落・非公開情報の露出が出た場合は即停止し、是正まで公開告知・SEOへ進まない。

---

## 6. 参照する既存PR（重複なし）

- **(1) 公開ドキュメント68文書 承認提示（重複回避）**: PR `#1636`（`8d9b368927c479d72f4246d2f115961ea8fdc401`）
- **非収録21件 直接適用入力＆本番パッチ**: PR `#1625`（`e1be9660124bf17e35986b1a54a162ac35dd2d8c`）
- **非収録21件 候補EN/JA確認＆リンク修正**: PR `#1621`（`ee8d9a3af00ba1ef30e28575ea68e86b551d1f5d`）
- **連動承認提示パック**: `#1629`（外部検証 `S1-3`）、`#1630`（G1最終統合）
