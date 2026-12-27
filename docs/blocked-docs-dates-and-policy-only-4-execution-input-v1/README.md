# blocked 54文書のうち `dates_and_policy` 単独4文書 解消直接入力パック（v1）

- **進捗分子**: `dates_and_policy` 単独4文書 解消直接入力 `0/4 → 4/4`文書（6書込枠）
- **現状維持**: `ready 14/68`・`blocked 54/68`・`clean本適用 0/68`・`G1確認 0/1`（値はすべて `null` 維持、実適用・マージ・公開・署名・dispatch・上流送信なし）
- **基準 PR**: `#1428`（blocked 54 解消条件別パック）、`#1431`（G1最終提示）、`#1432`（`github_features` 単独2文書 直接実行入力）、`#1422`（オーナー判断12種）、`#1416`（blocked 54 テンプレート・適用器）

## 同梱ファイル
- `execution-input.json`: 対象4文書・6書込枠の機械可読直接入力（実測 preimage・必要入力 `null`・コマンド・切り戻し）
- `DATES-AND-POLICY-ONLY-4-EXECUTION-PLAN.md`: G1後即実行可能な配置・必要入力・検証・切り戻し手順書
- `test_dates_and_policy_only_4_execution_input.py`: オフライン機械試験

## 試験実行
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/blocked-docs-dates-and-policy-only-4-execution-input-v1/test_dates_and_policy_only_4_execution_input.py
```
