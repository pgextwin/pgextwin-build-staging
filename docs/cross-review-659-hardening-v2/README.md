# Cross-Audit & Hardening v2 for PR `#659` (`validate-true-blockers-6-final-integration-v2.py`)

PR `#659`（`rehearsal/true-blockers-6-final-integration-reverify-v2`, HEAD `a7caf0b46eb9a9d61374f2af4221a5438b1a56ea`）に対する未試験 mutation 経路での敵対的 false-acceptance 交差査読と、再現した 6 件の実欠陥（`M01`–`M06`）を閉鎖した硬化版 v2 の成果物です。

## 検証サマリ
- **変異試行**: `10` 件（5 カテゴリ）
  - `#659` v1: 正常棄却 `4` / **誤受入（FA）再現 `6`（`M01`–`M06`）**
  - **硬化版 v2**: **厳格棄却 `10/10` / 残存 FA `0`**
- **自己テスト（v2）**: `24/24` PASS（`m01`–`m06` 回帰チェック 6 件を追加）
- **実データ非回帰**: `NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_FINAL_INTEGRATED_V2`, `formalIntegrationAllowed: false`, `deficiencies: []`, `inputImmutabilityVerified: true`（`14/14` 入力ファイル SHA-256 不変）
- **統治ガードレール**: 診断 `296/296` / 失敗修正待ち `0` / 正式収録 `0/296` / `workflow_dispatch: 0` / dot 側 PR 未接触 / オーナー判断未実施

## 修正した 6 件の実欠陥（`M01`–`M06`）
1. `M01`: `#652` パケット本体の `options=[]` 空化および不正 `schema` を拒否。
2. `M02`: `#652`/`#653` `summary.json` の `packetAudit.remainingOtherTrueBlockersCount=0` 改ざんを拒否。
3. `M03`: `#655`/`#657` `ownerPacketBridge` の `packetPR=999` / `hardenedValidatorPR=999` 偽装を拒否。
4. `M04`: `#650`/`#653`/`#657` クロス監査の `targetPR` コミット HEAD 全ゼロ偽装を拒否し、実 HEAD 完全一致を強制。
5. `M05`: クロス監査の `countsByCategory` 残存 FA 非ゼロおよび `v1CorrectlyRejected + v1FalseAcceptanceReproduced != mutationsTried` 計算矛盾を拒否。
6. `M06`: 上流 `#646`/`#650` `summary.json` に記録された `#631` `inputFilesSha256` の改ざんを実入力ハッシュ突合で拒否。
