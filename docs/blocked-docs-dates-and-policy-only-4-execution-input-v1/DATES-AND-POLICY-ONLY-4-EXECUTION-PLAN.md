# `dates_and_policy` 単独4文書 解消直接入力パック（G1後即実行用）

- **対象範囲**: blocked 54文書のうち `dates_and_policy` 単独所属の **4文書（2組の EN/JA ペア、計6書込枠）**
- **基準**: `#1428` (`b64a7398`) / `#1431` (`8a312dfb`) / `#1432` (`59605e41`) / `#1422` (`c83a8e9f`) / `#1416` (`975c090b`)
- **現状維持**: `ready 14/68`・`blocked 54/68`・`clean本適用 0/68`・対象2トークンは **`null` 維持**（捏造なし）

## 1. 対象4文書・6書込枠と実測 preimage

| # | docId | lang | 必要トークン | 適用先リポ | 適用先パス | 操作 | 実測 preimage（2026-12-27 JST） | `#1416` テンプレート SHA-256（先頭12桁） |
|---:|---|---|---|---|---|---|---|---|
| 1 | `terms-en` | en | `{{EFFECTIVE_DATE}}` | `pgextwin/catalog-clean-candidate` | `site/en/docs/terms.md` | create | `ABSENT` (`0d3ccb8b`) | `5ed81878c715` (2,693B) |
| 2 | `terms-ja` | ja | `{{EFFECTIVE_DATE}}` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/terms.md` | create | `ABSENT` (`0d3ccb8b`) | `51aa5d730ed7` (3,033B) |
| 3 | `deprecation-en` | en | `{{DEPRECATION_NOTICE_WINDOW}}` | `pgextwin/build-clean-candidate` | `docs/DEPRECATION.md` | create | `ABSENT` (`7c040213`) | `cd361fc986e9` (2,440B) |
| 4 | `deprecation-en` | en | `{{DEPRECATION_NOTICE_WINDOW}}` | `pgextwin/catalog-clean-candidate` | `docs/DEPRECATION.md` | create | `ABSENT` (`0d3ccb8b`) | `cd361fc986e9` (2,440B) |
| 5 | `deprecation-ja` | ja | `{{DEPRECATION_NOTICE_WINDOW}}` | `pgextwin/build-clean-candidate` | `docs/DEPRECATION_ja.md` | create | `ABSENT` (`7c040213`) | `ea3a1dd09da1` (2,817B) |
| 6 | `deprecation-ja` | ja | `{{DEPRECATION_NOTICE_WINDOW}}` | `pgextwin/catalog-clean-candidate` | `docs/DEPRECATION_ja.md` | create | `ABSENT` (`0d3ccb8b`) | `ea3a1dd09da1` (2,817B) |

- 同一群の他3トークン（`{{RELEASE_DATE}}` / `{{REVIEW_DATE}}` / `{{SECURITY_RESPONSE_SLA}}`）は本4文書では未使用。
- `dates_and_policy` を含む他10件の複数群文書（`release-notes-en/ja`, `security-en/ja`, `privacy-en/ja`, `changelog-en/ja`, `docs-hub-en/ja`）は他条件群が未充足のため本パックの対象外。

## 2. 必要入力（すべて現在 `null`）

| トークン | `#1422` 番号 | 現在値 | 形式 | 解消対象 |
|---|---:|---|---|---|
| `{{EFFECTIVE_DATE}}` | #2 | `null` | `YYYY-MM-DD`（オーナー承認日） | `terms-en`, `terms-ja`（2文書・2枠） |
| `{{DEPRECATION_NOTICE_WINDOW}}` | #4 | `null` | オーナー承認済み告知期間表記（EN/JA整合） | `deprecation-en`, `deprecation-ja`（2文書・4枠） |

## 3. G1後即実行手順・検証・中止条件

1. G1オーナー確認（`#1431`）および `#1422` の承認ログで確定値を受領し、対象トークンのみを含む隔離 `values.json` を作成する（他トークンは `null`/未記載）。
2. `build-clean-candidate` / `catalog-clean-candidate` の最新 `main` HEAD を記録し、対象6パスがすべて未存在（`create`）であることを再確認する。
3. `#1416` の `--check-templates`・単体試験・`--allow-partial --dry-run` を実行し、対象4文書・6書込枠のみが展開され残存 `{{...}}` が0件であることを確認する。
4. 実行承認後にローカルチェックアウトへ `--apply` し、対象6パスのみの差分・残存 `{{...}}` 0件・EN/JA対訳リンク・相互リンク・他blocked文書の非混入を検証する。
5. 承認未取得・`null` 残存・既存ファイル競合・他blocked文書混入のいずれかが発生した場合は即中止する。

## 4. 切り戻し手順

- **コミット前**: 対象6パスの新規作成ファイルのみを削除し、記録済み `main` HEAD を維持する。
- **承認済みコミット後**: 該当ドキュメント専用コミットのみを `git revert` で打ち消し、対象6パスがすべて未存在（`ABSENT`）に戻ったことを確認する（`force push`・リポ削除・可視性変更は一切行わない）。
