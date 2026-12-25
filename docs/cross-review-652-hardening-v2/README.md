# Cross-Audit & Hardening v2 for PR `#652` (`validate-owner-decision-packet.py`)

PR `#652`（`rehearsal/owner-decision-packet-validator-v1`, HEAD `d11992f04c71944d125edc1d2263645930fcdbc1`）の `scripts/validate-owner-decision-packet.py` に対する敵対的 false-acceptance クロス監査と、再現した 8 件の実欠陥（`M01`–`M08`）を閉鎖した硬化版 v2 の成果物です。

## 検証サマリ
- **変異試行**: `12` 件（5 カテゴリ）
  - `#652` v1: 正常棄却 `4` / **false-acceptance 再現 `8`（`M01`–`M08`）**
  - **硬化版 v2**: **厳格棄却 `12/12` / 残存 false-acceptance `0`**
- **自己テスト（v2）**: `23/23` PASS（`m01`–`m08` 回帰チェック 8 件を追加）
- **実データ非回帰**: `PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO`, `formalIntegrationAllowed: false`, `deficiencies: []`, `inputImmutabilityVerified: true`（`12/12` 追跡入力ファイル SHA-256 不変）
- **統治ガードレール**: 診断 `296/296` / 失敗修正待ち `0` / 正式収録 `0/296` / `workflow_dispatch: 0` / dot 側 PR 未接触 / オーナー判断未実施

## 修正した 8 件の実欠陥（`M01`–`M08`）
1. `M01`: `#630` `summary.json` の `overallVerdict` / `actualReadyNoHold==0` / `staticEvidenceValidActualHold==45` 未検査を修正。
2. `M02`: `#650` `cross-review-646-results.json` の `realDataNonRegression.passed`・`v2StrictlyRejected==mutationsTried`、および `#650`/`#631` の `inputImmutabilityVerified` 未検査を修正。
3. `M03`: Markdown 内の `actualApproved: true` / `formalIntegrationAllowed: true` への反転を検出・拒否し、`false` トークンを必須化。
4. `M04`: 空白挿入（「正式 統合 可能」）や別表現（「オーナーの承認を得た」「選択肢 A を選択済み」）による既決/GO 表現回避を正規化スキャンで拒否。
5. `M05`: 主要入力 PR（`#631`・`#646`・`#650`）が `sourceReferences` に記載されるだけで本文 `evidenceRefs` から一切引用されていない見せかけ参照を拒否。
6. `M06`: 全ゼロ等のプレースホルダ `headRefOid` および重複 `evidenceRefs` を拒否。
7. `M07`: 空白付き `optionId`（`" A "`）、重複 `appliesToOptions`、空 `title`、不正 `schema` を拒否。
8. `M08`: `#646` の `governance.formalBinding` 非ゼロおよび `#615` の `formalOperations` 等非ゼロを拒否。
