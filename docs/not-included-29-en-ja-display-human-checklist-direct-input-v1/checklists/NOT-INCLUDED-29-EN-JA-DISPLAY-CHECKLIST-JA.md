# 非収録 29件 — EN/JA 表示確認 人間向け実行チェックリスト（JA）

- **確認実施日時（UTC）**: `{{DISPLAY_VERIFY_EXECUTED_AT_UTC}}`
- **正式切替公開日**: `{{CUTOVER_RELEASE_DATE}}`
- **パッチ適用後コミット SHA**: `{{POST_PATCH_CANDIDATE_COMMIT_SHA}}`
- **確認者サインオフ**: `{{PUBLIC_VERIFY_OPERATOR_SIGN_OFF}}`
- **公開確認対象 URL（Phase B 切替まで `null` 維持）**:
  - EN サイト: `{{PUBLIC_EN_NON_INCLUDED_URL}}`
  - JA サイト: `{{PUBLIC_JA_NON_INCLUDED_URL}}`
  - EN README: `{{PUBLIC_CATALOG_README_EN_URL}}`
  - JA README: `{{PUBLIC_CATALOG_README_JA_URL}}`
- **正本参照**: `#1500`（`4d6a25a1`）、`#1433`（`9e062c8a`）、`#1468`（`dc965eb2`）、`#1474`（`1b2edbb5`）

---

### - [ ] `NI-1`: 全29件の総数照合および重複 `0`・欠落 `0` 確認（既表示8件＋新規21件 = 29件）
- **確認対象**: 4サーフェス（`site/en/index.html`, `site/ja/index.html`, `README.md`, `README_ja.md`）および読み取り専用 `site/data/not-included.json`。
- **手順**: 各サーフェスの `## Non-included` ／ `## 非収録` セクション配下の箇条書き件数を数え、括弧内 `(id)` を下記29件の正本 ID 一覧と 1:1 照合する。
- **期待結果**: 全4サーフェスで厳密に `29` 件（既表示 `8` 件＋新規反映 `21` 件）、重複 ID `0` 件、欠落 ID `0` 件であること。
- **証拠の残し方**: 4サーフェス件数照合出力（`29/29` × 4）および `verify_not_included_21_catalog_patch.py --phase postapply` の PASS ログを保存する。
- **不一致時の扱い**: 公開告知を停止し、`#1500` パッチの適用状態を再確認する（破損時は `git apply -R` で切り戻す）。

### - [ ] `NI-2`: 既表示 8件の無欠損維持確認（EN/JA）
- **確認対象**: 全4サーフェス上の正本既表示 8 ID:
  - `pgroonga`, `pg_lockout`, `pg_prohibit_commands`, `pgagent`, `edb_language_pack`, `asp_bluefin`, `postgresql_minor_updates`, `edb_commercial_tools`
- **手順**: 既表示 8件すべてが EN/JA 両方で公開可能な理由文・公式 HTTPS リンクのまま維持されていることを確認する。
- **期待結果**: 既表示 `8/8` 件が EN/JA 双方で欠落・文字化け・HTML エスケープ崩れなく表示されること。
- **証拠の残し方**: 8/8 件チェック記録および EN/JA 目視確認結果を保存する。
- **不一致時の扱い**: 切替進行を停止し、`#1500` の preimage 状態へ復元してから再適用する。

### - [ ] `NI-3`: 新規反映 21件および `lastReviewedOn`（最終確認日）の EN/JA 一致確認
- **確認対象**: `#1500` で反映する正本 21 ID（全4サーフェス・84反映枠）:
  - `semver`, `pg_uuidv7`, `hll`, `pg_jsonschema`, `periods`, `sqlite_fdw`, `icu_ext`, `pg_hashids`, `sslutils`, `file_textarray_fdw`, `pldotnet`, `timescaledb_toolkit`, `plpgsql_sec`, `pg_statsinfo`, `documentdb`, `citus`, `pg_similarity`, `pg_mooncake`, `pgsodium`, `vectors`, `pg_net`
- **手順**: 全21件について `displayName`・`(id)`・公開可能 `reason`・`lastReviewedOn`（EN: `(Last checked: YYYY-MM-DD)` ／ JA: `（最終確認日: YYYY-MM-DD）`）・`officialUrl`（`https://`）が表示され、EN/JA 間で日付と URL が完全一致することを確認する。
- **期待結果**: 全4サーフェスで `21/21` 件（`84/84` 枠）が表示され、EN/JA 間で `lastReviewedOn` と `officialUrl` が 100% 一致すること。
- **証拠の残し方**: `postapply` 検証出力（`84/84` 枠 PASS）および EN/JA スクリーンショットを保存する。
- **不一致時の扱い**: 公開へ進まず、`#1500` の差分原因を修正して `postapply` を再実行する。

### - [ ] `NI-4`: 公式配布物確認対象 5件の分離および `pg_stat_kcache` 除外確認
- **確認対象**: `## Non-included` ／ `## 非収録` セクションと `## Official builds under observation` ／ `## 公式配布物の確認対象` セクションの境界。
- **手順**: 公式確認対象 5 ID（`timescaledb`, `hypopg`, `pg_qualstats`, `pg_permissions`, `pg_squeeze`）が公式確認対象セクションのみに存在し非収録 29件へ混入していないこと、および `pg_stat_kcache` がページ全体で `0` 件であることを確認する。
- **期待結果**: 非収録 29件への公式確認対象 5件混入 `0` 件、`pg_stat_kcache` 出現 `0` 件であること。
- **証拠の残し方**: セクション限定スキャン／検証器の 0件出力を保存する。
- **不一致時の扱い**: 公開を即時ブロックし、誤分類項目を除去する。

### - [ ] `NI-5`: 公開可能フィールド限定および禁止情報漏洩 `0` 件確認
- **確認対象**: `{{PUBLIC_EN_NON_INCLUDED_URL}}`・`{{PUBLIC_JA_NON_INCLUDED_URL}}`・`{{PUBLIC_CATALOG_README_EN_URL}}`・`{{PUBLIC_CATALOG_README_JA_URL}}` の公開本文。
- **手順**: 4サーフェス全体に対し、未置換 `{{...}}`・`mailto:`／個人メール・私的マスタメモ・旧リポ名（`-dev` / `-staging` / `-clean-candidate`）を走査する。
- **期待結果**: 未置換トークン `0` 件、`mailto:` `0` 件、私的・内部メモ露出 `0` 件であること。
- **証拠の残し方**: 自動スキャン終了コード `0` および検出 `0` 件サマリを保存する。
- **不一致時の扱い**: 公開後進行を即時中止し、漏洩箇所を除去して再検証する。

### - [ ] `NI-6`: 未ログインブラウザ表示および EN/JA 言語切替確認
- **確認対象**: 未ログイン状態の EN/JA サイトページおよびリポジトリ README。
- **手順**: シークレットブラウザで 4 URL すべてを開き、日本語 UTF-8 描画・公式 HTTPS リンク遷移・EN/JA 相互遷移を確認する（非公開プレビュー段階は `noindex` 維持、Phase B 正式公開時のみ解除）。
- **期待結果**: EN/JA ともに HTTP 200 で文字化け・リンク切れなく表示されること。
- **証拠の残し方**: 未ログイン HTTP 200 ログと UTC タイムスタンプ付き EN/JA スクリーンショットを保存する。
- **不一致時の扱い**: 告知・SEO を保留し、Pages／Markdown 描画崩れを解消して再確認する。
