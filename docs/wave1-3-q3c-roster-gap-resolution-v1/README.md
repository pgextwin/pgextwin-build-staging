# Wave 1–3 不足解消 (0/6 -> 1/6): `q3c` (v2.0.6, PG 15–19 / 5枠) Roster 不足解消ドラフト入力

Prepared by **Muse**.

## 1. 実ファイル照合で確認した `q3c` Roster 不足
- **正本候補 (`pgextwin/build-clean-candidate` @ `aadcc6230ae7fe091911a60e540c5bc1b0620034`)**:
  - `extensions/q3c/extension.json`: `segasai/q3c` `v2.0.6` (`36a237667878cb8e8ece5fe98cc0d703cb056a28`), PG `15, 16, 17, 18, 19`（5枠）, `x64`, `dll-sql`, `GPL-2.0-or-later`, `SOURCES/q3c-2.0.6-corresponding-source.zip` が定義済み。
  - `extensions/q3c/tests/test-contract.json`: `contractVersion: 2`, 機能シナリオ2件（`q3c-spherical-distance-and-wrap`, `q3c-expression-index-parity`）。
- **不足箇所（すべて実ファイルで確認）**:
  1. `pgextwin/pgextwin-build-staging` (`main`, 53拡張): `extensions/q3c/` が欠落（Wave 0 `plpgsql_check` および Wave 1–3 他拡張 `rum`, `pg_partman`, `pg_bigm` は存在するが `q3c` のみ不在）。
  2. `pgextwin/build` (`main` @ `854efcd52d2b10c0478fd1290a7a6b87874f744a`, 53拡張): `extensions/q3c/` が欠落。
  3. `pgextwin/catalog` (`main` @ `69cebbe314d2f0ae44406d215c6184c30ded020b`): `index.json`（53件）・`identities/`（64件）・`packages/`（53件）のいずれにも `q3c` が欠落（`rum`, `pg_partman`, `pg_bigm`, `plpgsql_check` は `identities/` に登録済み）。

## 2. 最小修正内容（ドラフト）
- `q3c-roster-gap-audit.json`: 3リポジトリの実ファイル差分、`index.json` 辞書順挿入位置（`powa` と `roaringbitmap` の間: `53 -> 54`）、5枠（`q3c|15`〜`q3c|19`）と実ファイルピンを記録。
- `q3c-catalog-identity-draft.json`: `pgextwin/catalog/schema/identity.schema.json` 準拠の `identities/q3c.json` 最小ドラフト（未発行リリースURLの捏造なし、実在する上流URLのみ記載）。
- `test_q3c_roster_gap_resolution.py`: スキーマ適合・5枠完全性・辞書順挿入・未発行URL非混入・ゼロ実行統制のオフライン検証テスト（`4/4`）。

## 3. 分子と統制
- **第4手 Wave 1–3 不足解消**: `0/6 -> 1/6`（`+1`: `q3c` roster不足解消）
- **重複確認**: `pgextwin-build-staging` open PR 400件（`#1287` まで）・`pgextwin/catalog`（0件）・`pgextwin-catalog-staging`（0件）を確認し、重複なし。
- **統制（ゼロ実行）**: 正式収録・公開・署名・マージ・dispatch・上流実送信・`#930` 再開はいずれも未実施。
