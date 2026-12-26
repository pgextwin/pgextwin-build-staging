# NOTICE最終閉包 確定判定バッチ（`pg_show_plans|16..19`・`pg_squeeze|15` 計5枠: ready `31/83 → 36/83`, `+5`）

`pgextwin/private-prep` HEAD `2f31be10fdd3cdfe8a2e34611d7f88e33ea52b10`（入力パック: `#843` HEAD `c9a8daf9d8b476a88114804eecf8029123012c20`、前バッチ: `#848` HEAD `41c253380f98d9e917da1153a65735ff40d43c34` `31/83`）で実行された単一枠 Run 5件の実 artifact（`readback.json` + `unsigned-inner.zip`）を GitHub 上で独立検証し、5/5枠すべてを NOTICE ready 確定直接入力として記録した新規ドラフトPRです。

- **分子変化**: NOTICE ready 確定 **`31/83 → 36/83`（`+5`枠、残47枠）**
- **ガバナンス維持**: formal NOTICE **`0/83`**・正式結合 **`0/296`**（`formalBindingCount=0`）・ドラフトPRのみ（既存PR `#843`・`#846`・`#848` は未編集）

## 5枠 独立実測結果（全5枠 READY）

| Slot | Run ID | Conclusion | Artifact ID | Inner ZIP Bytes | Inner ZIP SHA-256 | 標準 `PACKAGE-INFO.json` | `formalBindingCount` | 判定 |
|---|---|---|---:|---:|---|---|---:|---|
| `pg_show_plans|16` | `51893758762` | `success` | `17890692950` | `15167` | `5fe852311111d16a...` | `true` (`pg_show_plans` / `2.1.8`) | `0` | **READY** |
| `pg_show_plans|17` | `51893924190` | `success` | `17890822386` | `15167` | `816916d195745b94...` | `true` (`pg_show_plans` / `2.1.8`) | `0` | **READY** |
| `pg_show_plans|18` | `51894069932` | `success` | `17889949271` | `15155` | `8275935ba76449bb...` | `true` (`pg_show_plans` / `2.1.8`) | `0` | **READY** |
| `pg_show_plans|19` | `51894184728` | `success` | `17890624360` | `15202` | `929667596d46e28a...` | `true` (`pg_show_plans` / `2.1.8`) | `0` | **READY** |
| `pg_squeeze|15` | `51894302549` | `success` | `17890404346` | `57019` | `2811510a7cbee7f6...` | `true` (`pg_squeeze` / `1.9.6`) | `0` | **READY** |
