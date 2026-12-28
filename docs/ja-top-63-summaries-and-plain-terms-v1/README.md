# 日本語トップ 63 拡張説明の日本語化入力 ＋ 内部用語の平易化一覧

`pgextwin/catalog` の日本語トップページ（`site/ja/index.html`）における収録 63 拡張機能の説明文の日本語化直接適用入力と、利用者向け表示における内部用語の平易化一覧です。

## 対象進捗
- 日本語拡張説明の差し替え入力: **63/63 件**（`central-summaries-ja.json`）
- 内部用語の平易化一覧: **1/1 件**（`INTERNAL-TERMS-PLAIN-JA-REPLACEMENT.md`）
- 非収録 29 項目（`site/data/not-included.json`）: **変更なし（0 件変更・既存維持）**
- 照合元コミット: `pgextwin/catalog@main` (`cb0f275a6e00d9f1474246989ea94dcfd1ee63b4`)

## 収録ファイル
- `central-summaries-ja.json`: `site/data/not-included.json` と同じ `{"items": [...]}` / `{"ja": ..., "en": ...}` 構造で作成した 63 拡張機能の日本語説明データ（配置先: `site/data/central-summaries-ja.json`）。`registry/current.json` のスキーマ（`summary: string`, `additionalProperties: false`）や署名付きフィードを変更せずに適用可能。
- `INTERNAL-TERMS-PLAIN-JA-REPLACEMENT.md`: `tools/site/build_site.py`（`COPY["ja"]`・プルダウン UI）および `README_ja.md` に含まれる内部用語 9 項目の平易化対照表、`COPY["ja"]` 差し替え案、`build_site.py` への組み込み手順。
- `test_ja_top_63_summaries_and_plain_terms.py`: 63/63 件 ID 一致・英語原文一致・日本語文字含有・空欄 0・英語のみ残存 0・非収録 29 件無変更・内部用語カバー・機密漏えい 0 を検証する自動テスト。

## テスト実行
```bash
python3 -m unittest discover -s docs/ja-top-63-summaries-and-plain-terms-v1 -p 'test_*.py' -v
```
