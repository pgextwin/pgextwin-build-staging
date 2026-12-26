# NOTICE最終閉包 確定判定バッチ（`hypopg|15..19`・`odbc_fdw|15..16` 計7枠: ready `20/83 → 27/83`, `+7`）

`pgextwin/private-prep` HEAD `2f31be10fdd3cdfe8a2e34611d7f88e33ea52b10`（入力パック: staging PR `#843` HEAD `c9a8daf9d8b476a88114804eecf8029123012c20`）で実行された単一枠 Run 7件の実 artifact（`readback.json` + `unsigned-inner.zip`）を GitHub 上で独立検証し、7/7枠すべてを NOTICE ready 確定直接入力として記録した新規ドラフトPRです。

- **分子変化**: NOTICE ready 確定 **`20/83 → 27/83`（`+7`枠）**（残56枠）
  - 既存内訳: `#840` 15枠（`orafce`/`pg_stat_monitor`/`h3`）+ 別レーン `pgmq|15..19` 5枠 = `20/83` → 本バッチ 7枠加算で **`27/83`**
- **ガバナンス維持**: formal NOTICE **`0/83`**・正式結合 **`0/296`**（`formalBindingCount=0`）・ドラフトPRのみ（既存PR `#840`・`#843` は未編集）

## 7枠 独立実測結果（全7枠 READY）

| Slot | Run ID | Conclusion | Artifact ID | Inner ZIP Bytes | Inner ZIP SHA-256 | 標準 `PACKAGE-INFO.json` | `formalBindingCount` | 判定 |
|---|---|---|---:|---:|---|---|---:|---|
| `hypopg|15` | `51892485674` | `success` | `17890661001` | `40768` | `0c2f2a9edd041dab...` | `true` (`hypopg` / `1.4.6`) | `0` | **READY** |
| `hypopg|16` | `51892623558` | `success` | `17890273258` | `40720` | `43f5986d31ac7e0e...` | `true` (`hypopg` / `1.4.6`) | `0` | **READY** |
| `hypopg|17` | `51892740753` | `success` | `17890531059` | `40527` | `00f4bc86ddfffb2e...` | `true` (`hypopg` / `1.4.6`) | `0` | **READY** |
| `hypopg|18` | `51892867462` | `success` | `17890766439` | `40545` | `1949c8ef3d0a32de...` | `true` (`hypopg` / `1.4.6`) | `0` | **READY** |
| `hypopg|19` | `51892981499` | `success` | `17890067665` | `40609` | `b6b8ee9aa9c85a8b...` | `true` (`hypopg` / `1.4.6`) | `0` | **READY** |
| `odbc_fdw|15` | `51893094654` | `success` | `17889409776` | `25115` | `de30ae54b9b8883f...` | `true` (`odbc_fdw` / `0.5.2.3`) | `0` | **READY** |
| `odbc_fdw|16` | `51893203926` | `success` | `17890931285` | `25118` | `17bf76f5c4babaf7...` | `true` (`odbc_fdw` / `0.5.2.3`) | `0` | **READY** |

## 検証項目（7/7 PASS）

1. 全7 Run の `status=completed`, `conclusion=success`, `head_sha == 2f31be10fdd3cdfe8a2e34611d7f88e33ea52b10`
2. 全7 artifact に `readback.json` および `unsigned-inner.zip` が存在し、`unsigned-inner.zip` の CRC 検証（`zipfile.testzip()`）PASS
3. 全7 ZIP 内 `PACKAGE-INFO.json` に標準 `package.{name,platform,architecture}` および `upstream.{version,commit}` が揃っていることを確認
4. 全7 `readback.json` で `formalBindingCount == 0` を確認
5. 実 ZIP バイト列から `.zip.sha256` 期待内容／SHA-256 および `.spdx.json` ルートハッシュ契約を算出し JSON/CSV に固定
