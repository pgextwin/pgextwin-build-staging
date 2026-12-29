# `pg_statsinfo` 正式収録判断用 Evidence Delta 直接入力

- 対象基準: `#1889`（HEAD `1920fafeecad62723ef67717669f2dafab74b56e`）／`#1879`（HEAD `db353003fd45e8a15b736cf6a04c9e7aa1cc768a`）／`#1858`（HEAD `5bdcb426ade9f920ac276d709fb6594115174be8`）／`#1857`（HEAD `ad9393f7fca788703c1bf386ebfa32071e708ab9`）
- 今回の進捗: **`pg_statsinfo` evidence delta `0/1 → 1/1`**（+1件、新規分母・新規ゲート・新規未完了項目の追加なし）
- 親分子・既存正式分子（不変）: `pg_statsinfo` 移植 **`0/1`**（Catalog/CLI 実測 **`0/1`**・正式収録判断 **`0/1`**）、グループB候補 `14/26`・グループB4 `0/5`・グループC1 `0/3`・上流連絡 承認 `24/79`／実送信 `24/79`

## 1. 実証拠照合の結論と訂正点

| 区分 | 現況 | 根拠 PR / HEAD / Run / Artifact | 備考・残論点 |
|---|---|---|---|
| **probe 成功** | **PASS** | `#1858`（HEAD `5bdcb426...`）Run `52392486265`（PG18）／`#1790`（HEAD `e4e47018...`）Run `52352963762`（PG19 実験枠） | 両 Run とも `status=PASS`, `phase=complete`, `cleanup=true` |
| **機能保証実測（`-r Summary` 2スナップショット差分含む）** | **PASS（再 dispatch 不要）** | Run `52392486265` / artifact `18090283787`（PG18 `nativeSummary.status=PASS`, `snapshotIds=[1,2]`, `summaryFieldsMatched=10`, `reporterListRowsMatched=2`, `reporterExit=0`）／Run `52352963762` / artifact `18073578763`（PG19 実験枠 PASS） | `#1879`（HEAD `db353003...`）の dispatch-ready 確認も完了済み。既存成功 Run があるため再 dispatch 不要 |
| **中央接続 ready** | **READY（実測裏付けあり・PG18）** | `#1858`（`packageMemberCount=6`, `placementChecks=18`, `nativeSmokeCompleted=true`）・`#1879`（静的テスト 4/4 PASS）・`#1865`（HEAD `bebe0870...`） | 6 メンバー配置（`lib/pg_statsinfo.dll`, `bin/pg_statsinfod.exe`, `bin/pg_statsinfo.exe`, `share/contrib/*.sql` 3 本）実測済み |
| **Catalog / CLI 実測** | **未完了（`0/1`・dot 担当進行中）** | `#1857`（HEAD `ad9393f7fca788703c1bf386ebfa32071e708ab9`）`execution-input.json`: ローカル静的検証（`applyCheck=true`, `grantUnitTests=6/6 PASS`, `catalogValidate=6/6 PASS`, `sourcePins=33/33 PASS`）済み／**`dotnetCompile=NOT_RUN`, `windowsNative=NOT_RUN`** | dot 担当レーンにつき重複作業を行わず、未完了（`0/1`）として正確に記録 |
| **正式収録判断** | **判断待ち（`0/1`）** | `#1889` / `#1866` | PG18 単枠先行採用範囲・PG19 実験枠採否・Catalog/CLI 契約（`#1857`）・ライセンス/NOTICE のオーナー判断待ち |

### 訂正点（既存 `#1889` との照合差分）

1. **`-r Summary` 2スナップショット差分実測の扱い訂正**: `#1889` の旧 `step5DecisionInputs` では `unconfirmedItems` に `"-r Summary 2スナップショット差分実測 PASS 確認"` が残り `functionalGuaranteeMeasured` も `partial` 扱いでしたが、実 receipt（Run `52392486265` artifact `18090283787`）の照合により **PG18 で `nativeSummary`（`snapshotIds=[1,2]`, `summaryFieldsMatched=10`, `reporterListRowsMatched=2`, `reporterExit=0`）が既に PASS 済み** であることを確定しました。未完了の技術実測は **`#1857` 側の Catalog/CLI Windows ネイティブ実測（`0/1`）のみ** です。
2. **PG18 主証跡と PG19 実験枠の分離**: Run `52352963762`（`#1790`）は PG19 実験枠（`upstreamDeclaredSupport=false`）の証跡であり、PG18 正式候補枠の主証跡は Run `52392486265`（`#1858`）であることを明示しました。

## 2. 安全ガード

- 候補確認・判断入力のみ（`candidateOnly: true`, `formalDecisionsMade: false`, `noNewDenominatorsOrGates: true`, `noDuplicateCatalogCliWork: true`, `noDispatchExecuted: true`）。
- 正式収録・公開・署名・マージ・上流送信・`workflow_dispatch` 実行は一切行っていません。
