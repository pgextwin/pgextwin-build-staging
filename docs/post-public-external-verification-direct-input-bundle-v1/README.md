# 公開直後外部検証 直接入力束（`0/1 → 1/1`件）

## 概要

Phase B 一括切替・公開直後に第三者視点（未ログイン・クリーン環境）で実行する **公開直後外部検証** の3内訳について、実施手順・合否基準・証跡の残し方・中止／切り戻し条件を1つにまとめた直接入力束です。

- **分子の進捗**:
  - 公開直後外部検証 直接入力: **`0/1 → 1/1` 件 ready**
  - 実検証: **`0/1` 維持**（未実施）
  - clean本適用: **`0/68` 文書維持**／非収録実表示: **`8/29` 件維持**／Phase B実切替: **`0/2` 維持**
- **3内訳（重複0・欠落0・計15ステップ）**:
  1. `UNAUTH_SITE_AND_README` — 未ログインでの site／README 確認（`S1-1`〜`S1-5`）
  2. `RELEASE_AND_SIGNED_FEED` — Release／feed 確認（`S2-1`〜`S2-5`）
  3. `WINDOWS_FRESH_INSTALL_E2E` — Windows 新規 install E2E 確認（`S3-1`〜`S3-5`）
- **維持 `null` トークン**: **14種**（68文書台帳由来11種＋外部検証実行時記録枠3種、すべて `UNINJECTED_NULL` / 捏造なし）

## 収録ファイル

- `post-public-external-verification-manifest.json` — 3内訳の機械定義、合否基準、証跡仕様、中止・切り戻し条件、14種 `null` トークン台帳、ガバナンス状態
- `POST-PUBLIC-EXTERNAL-VERIFICATION-RUNBOOK.md` — 人向けの日本語運用手順書
- `verify_post_public_external_verification.py` — オフライン検証スクリプト
- `test_post_public_external_verification.py` — オフライン単体試験（6ケース）
- `README.md` — 本書

## 実行検証

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_post_public_external_verification.py
PYTHONDONTWRITEBYTECODE=1 python3 verify_post_public_external_verification.py
```
