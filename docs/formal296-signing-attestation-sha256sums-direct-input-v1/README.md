# 凍結`095ebfc6` 296枠 署名・GitHub Attestation・SHA256SUMS 検証直接入力パック

**DRAFT ONLY / 正式収録・公開・署名・マージ・dispatch・上流実送信なし / 凍結HEAD `095ebfc6` 変更なし。**

## 分子増加（完了時）
- **凍結`095ebfc6` 296枠 署名・GitHub Artifact Attestation・SHA256SUMS 検証直接入力カバレッジ**: **`0/296 -> 296/296`（`+296`）**
- **未変更の正式・実処理カウント（すべて `0` 維持）**:
  - `formalSignedCount`: `0/296`
  - `formalAttestedCount`: `0/296`
  - `formalPublishedCount`: `0/296`
  - `formalIntegrationCount`: `0/296`
  - `dispatchExecutedCount`: `0/296`
  - `upstreamSentCount`: `0/79`

## 優先順位と重複確認
- **優先①（NOTICE最終個別判定 `6/83 -> (6+n)/83`）**: `n = 0` — `pgextwin/private-prep` の凍結HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` 上の完了ワークフロー実行は `18/18` のままで、残り77枠に関する新たな実ZIP・実receipt・実メンバー照合が存在しないため、捏造せず優先②へ移行した（`#930` NOTICE束縛readyバッチは再開していない）。
- **優先②（`#1113` までの既存ドラフトPRと非重複の最大直接入力）**: `#1087`（catalog-v4組立）、`#1096`（CLIインストール/SQLスモーク）、`#1105`（正式結合前ゲート）、`#1107`（結合後リードバック・ロールバック）、および dot の `#1109`/`#1112`/`#1113`（旧公開アセット28件・旧feed ZIP）のいずれとも重複しない、新296枠の署名・Attestation・SHA256SUMS検証直接入力（`+296`）を整備した。

## 根拠アンカーと内訳
- 凍結HEAD: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f`（`effective-recipes.json` SHA-256: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`）
- 上流参照PR: `#1087`（`70d4cbf4057613ed3d848c4dc4e1c26c605400b8`）、`#1105`（`287f9f10038f507707ff1c0d1b11f8d648201d04`）
- `formal296-signing-attestation-sha256sums.jsonl` SHA-256: `1973e38ef69ffab198244e9eef36f0d86e115ae60360ff3092fd1e20f8bc5d91`
- 署名プロファイル内訳:
  - `GH_ATTESTATION_SHA256SUMS_AND_AUTHENTICODE_IF_PE_PRESENT`: `296` 枠
  - `GH_ATTESTATION_AND_SHA256SUMS_NO_DLL_EXPECTED`: `0` 枠
- NOTICE添付必須: `83` 枠 / SPDX 2.3 SBOM添付必須: `83` 枠 / `HOLD-OWN-01` Policy A ゲート: `4` 枠

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/formal296-signing-attestation-sha256sums-direct-input-v1/test_formal296_signing_attestation_sha256sums.py
```
