# Non-Included 21 Items — EN/JA Display Verification Direct-Input Bundle v1

非収録未表示 **21件 × EN/JA（42項目×言語・84項目×サーフェス）** について、Phase B 切替後にそのまま実行できる EN・JA 表示確認直接入力束です。

- **基準PR**: `#1468`（非収録未表示21件 候補サイト反映 直接入力束、`dc965eb2a7bc`）、`#1466`（公開ドキュメント68文書 EN・JAリンク／表示確認直接入力、`ad0d6966cb4d`）、`#1433`（切替適用ドラフト、`9e062c8a686b`）、`#1412`（EN/JA正本フラグメント、`62e276921e96`）
- **進捗分子**:
  - 非収録 EN・JA表示確認 直接入力: **`0/1 → 1/1`件 ready**
  - 非収録候補反映 直接入力: **`21/21`件維持**（`#1468`）
  - 非収録 実表示: **`8/29`件維持** ／ 実ページ切替: **`0/21`件維持**

## 同梱ファイル（5ファイル）
- `not-included-21-en-ja-display-verification-manifest.json` — 21件×EN/JA公開確認項目（表示名・理由・最終確認日・公式URLのみ）、4サーフェス合格基準、5ファイル Preimage（SHA-256・bytes・git blob）、切り戻し条件
- `verify_not_included_21_en_ja_display.py` — 静的検証 / Preimage照合 / 切替後4サーフェス EN・JA表示自動検証 / オフライン合成検証スクリプト
- `NOT-INCLUDED-21-EN-JA-DISPLAY-VERIFICATION-RUNBOOK.md` — 21件×EN/JA公開確認項目一覧、合格基準、実行手順、切り戻し手順
- `README.md` — 本概要
- `test_not_included_21_en_ja_display_verification.py` — オフライン自動テスト（`unittest`）

## クイック実行
```bash
# オフライン単体試験（6/6 PASS）
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s docs/not-included-21-en-ja-display-verification-direct-input-v1 -p 'test_*.py' -v

# オフライン合成ポスト切替検証（29件・4サーフェス）
PYTHONDONTWRITEBYTECODE=1 python3 docs/not-included-21-en-ja-display-verification-direct-input-v1/verify_not_included_21_en_ja_display.py --self-test-synthetic
```
