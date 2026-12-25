# Cross-Audit & Hardening v2 for PR `#655` (`validate-true-blockers-6-reverify-with-652-653.py`)

PR `#655`（`rehearsal/true-blockers-6-reverify-with-652-653-v1`, HEAD `a5aee207af8b95275a2cf9cac74546562f09514f`）の最終カバレッジ再検証 validator に対する敵対的 false-acceptance クロス監査と、再現した 7 件の実欠陥（`M01`–`M07`）を閉鎖した硬化版 v2 の成果物です。

## 検証サマリ
- **変異試行**: `11` 件（5 カテゴリ）
  - `#655` v1: 正常棄却 `4` / **false-acceptance 再現 `7`（`M01`–`M07`）**
  - **硬化版 v2**: **厳格棄却 `11/11` / 残存 false-acceptance `0`**
- **自己テスト（v2）**: `23/23` PASS（`m01`–`m07` 回帰チェック 7 件を追加）
- **実データ非回帰**: `NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET`, `formalIntegrationAllowed: false`, `deficiencies: []`, `inputImmutabilityVerified: true`（`11/11` 入力ファイル SHA-256 不変）
- **統治ガードレール**: 診断 `296/296` / 失敗修正待ち `0` / 正式収録 `0/296` / `workflow_dispatch: 0` / dot 側 PR 未接触 / オーナー判断未実施

## 修正した 7 件の実欠陥（`M01`–`M07`）
1. `M01`: `#646`/`#650` マトリクスの `closableWithoutExternalOrOwnerAction=true` 反転を拒否。
2. `M02`: `#652` パケットの `nonAssertionGuard` 偽化および `governanceBaseline`（`formalOperations`/`externalOperations`/`repoMutations`/`dotPRsUntouched`）改ざんを拒否。
3. `M03`: `#652`/`#653` `summary.json` の `selfTest` 失敗・0件化を拒否。
4. `M04`: `#652`/`#653` `packetAudit` の選択肢件数・ID・`citedPRsInBody` 欠落を拒否。
5. `M05`: `#646`/`#650` `integratedValidatorChain` の `GO_READY` 等への改ざんを拒否。
6. `M06`: `#653` クロス監査の `targetPR!=652`・`inputImmutabilityVerified=false`・`mutations` 配列内 `v2FalseAcceptance=true` 矛盾を拒否。
7. `M07`: `#650` クロス監査の `targetPR!=646`・`inputImmutabilityVerified=false`・`mutations` 配列空化/不一致を拒否。
