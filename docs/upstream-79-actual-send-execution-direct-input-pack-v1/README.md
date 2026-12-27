# 上流連絡 実送信 実行直接入力パック（79件）

**DRAFT PR ONLY — 実送信 0/79・承認 0/79・正式収録/公開/署名/マージ/dispatch/外部登録なし。**

## 分子の変化
- **上流連絡の実送信 直接入力**: **`0/79 → 79/79`件**（貢献・報告型 25件 ＋ 許可取得型 54件）
- **実送信件数（維持）**: **`0/79`件**（正式公開 → SEO外部施策 6/6 → オーナー個別承認の順序を厳守）
- **送信対象の内訳（水増しなし）**: 送信可能（ゲート通過後） **`24`件** / `defer` **`1`件** / `watch` **`6`件**（既投稿公開watch 4件枠＋非公開watch 2件） / `hold` **`48`件**

## 入力正本と非転記ポリシー
- 承認提示パック **`#1418`**（HEAD `460f6ecaf6b8c32b26138cff6d72290b5f67b07d`）を直接入力とし、`#1419`（SEO 6件）・`#1097`・`#1104` と整合。
- **実宛先URL・メールアドレス・本文の私的内容は一切転記しない**（送信チャネル種別と固定IDのみを記載）。

## ファイル構成
- `README.md` — 概要・分子変化・試験コマンド
- `UPSTREAM-79-ACTUAL-SEND-EXECUTION-PLAN.md` — 79件の送信順序・バッチ/間隔・対象外/再判定条件・証跡項目・返信監視/エスカレーション計画
- `upstream-79-actual-send-execution-manifest.json` — 機械照合用79件実行直接入力マニフェスト
- `test_upstream_79_actual_send_execution_pack.py` — オフライン機械検証テスト

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-79-actual-send-execution-direct-input-pack-v1/test_upstream_79_actual_send_execution_pack.py
```
