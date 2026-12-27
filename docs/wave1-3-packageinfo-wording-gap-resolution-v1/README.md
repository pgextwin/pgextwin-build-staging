# Wave 1–3 不足解消 (1/6 -> 2/6): `packageInfo` 文言の不足・不整合解消（最小修正）

Prepared by **Muse**.

## 1. 実ファイル照合で確認した不足・不整合
`scripts/finalize-package.ps1` の必須6ラベル検証と Wave 0 / Wave 1–3 拡張（`plpgsql_check`, `q3c`, `rum`, `pg_partman`, `pg_bigm`）および staging 全53拡張の `extensions/*/extension.json` を実ファイル照合した結果、以下の不足・不整合を確認しました。

1. **`extensions/plpgsql_check/extension.json`（Wave 0）**:
   - `packaging.packageInfo` が `License: BSD 3-Clause; see LICENSE` と誤記されていた（実ファイル `extensions/plpgsql_check/licenses/LICENSE` および `build-clean-candidate` は **MIT**）。
   - 非公式ビルド（unofficial）である旨の明記が欠落していた。
2. **`extensions/pg_partman/extension.json`（Wave 2 / Order 3）**:
   - 同 Wave 1–3 の他3拡張（`q3c`, `rum`, `pg_bigm`）にはすべて非公式ビルドである旨の文言があるが、`pg_partman` だけ欠落していた。
3. **`q3c` / `rum` / `pg_bigm`**:
   - 必須6ラベル・ライセンス行・非公式ビルド文言をすべて満たしていることを確認（`q3c` の staging 欠落自体は `#1288` で解消対象として記録済み）。

## 2. 最小修正内容
- `extensions/plpgsql_check/extension.json`: ライセンス表記を `License:             MIT (see LICENSE)` へ修正し、非公式ビルド注記を末尾に追加。
- `extensions/pg_partman/extension.json`: 非公式ビルド注記を末尾に追加。
- `docs/wave1-3-packageinfo-wording-gap-resolution-v1/packageinfo-wording-gap-audit.json`: Wave 0 / Wave 1–3 および staging 全53拡張の監査結果を記録。
- `docs/wave1-3-packageinfo-wording-gap-resolution-v1/test_packageinfo_wording_gap_resolution.py`: 修正済み実ファイル・実ライセンス本文・必須6ラベル・ゼロ実行統制のオフライン検証テスト（`4/4`）。

## 3. 分子と統制
- **第4手 Wave 1–3 不足解消**: `1/6 -> 2/6`（`+1`: `packageInfo` 文言の不足・不整合解消）
- **重複確認**: `pgextwin/pgextwin-build-staging` open PR 400件（`#1288` まで）で重複なし。
- **統制（ゼロ実行）**: 正式収録・公開・署名・マージ・dispatch・上流実送信・`#930` 再開はいずれも未実施。
