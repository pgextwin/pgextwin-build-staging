# 正式収録一括判断 内部入力：`pg_statsinfo`（1件）＋グループC1（3件）

- **作成日**: `2026-12-29`（内部判断入力専用・公開文面なし・新規ゲート/新分母なし）
- **進捗分子**: 内部判断入力 **`0/1 → 1/1`**。親 **`pg_statsinfo` `0/1`**・親 **グループC1 `0/3`** はオーナー判断まで不変。
- **禁止操作**: 正式収録・公開・署名・マージ・上流送信・`catalog`/`build` 変更はいずれも未実施。

## 一覧（4件・判断ポイント）

| 対象 | 枠 | 対象 PG | 主要実測 Run / Receipt | ライセンス・制約注記 | 判断選択肢 |
|---|---|---|---|---|---|
| `pg_statsinfo` | `0/1` | PG18 単枠 | `#1858` Run `52392486265` (`18090283787`) / `#1857` Catalog/CLI Run `52399060195` (`18092643053`) PASS | 監視セット 6 メンバー・PG19 実験枠分離 | 収録する / 見送る |
| `pg_jieba` | C1 `0/3` | PG15–19 | `#1892` Run `52446142742` (`18113062396`) PASS | BSD-3-Clause・同梱辞書 NOTICE | 収録する / 見送る |
| `pg_tokenizer` | C1 `0/3` | PG15–18 | `#1900` Run `52452660026` (`18117770748`) / `#1890` Run `52424611795` (`18105216490`) PASS | Apache-2.0・PG19 非対応（`pgrx =0.16.1`）・`gemma2b`/`wiki_tocken` 除外 | 収録する / 見送る |
| `zhparser` | C1 `0/3` | PG15–19 | `#1891` Run `52446900576` (`18113877085`) PASS | PostgreSQL + SCWS 1.2.3 static NOTICE | 収録する / 見送る |

## `pg_statsinfo`（親 `0/1` 不変）

- **対象 PG**: PG18 ／ **ライセンス**: BSD-style / PostgreSQL-compatible upstream license (6-file monitoring set; NOTICE required)
- **制約注記**: PG18 監視セット単枠先行（lib/pg_statsinfo.dll, bin/pg_statsinfod.exe, bin/pg_statsinfo.exe, share/contrib/pg_statsinfo.sql, pg_statsrepo.sql, pg_statsrepo_alert.sql）。 PG19 実験枠（#1790 Run 52352963762）は対象外分離。
- **実測証跡**:
  - `central-build-and-summary`: `#1858` (`5bdcb426ade9f920ac276d709fb6594115174be8`) — Run `52392486265` / Artifact `18090283787` (`PASS`)
  - `catalog-cli-windows-native`: `#1857` (`83c8779040556184cb5d64d4517274075eeb1493`) — Run `52399060195` / Artifact `18092643053` (`PASS`)
  - `summary-dispatch-ready`: `#1879` (`db353003fd45e8a15b736cf6a04c9e7aa1cc768a`) — Run なし (`READY`)
  - `formal-dispatch-input`: `#1865` (`2927b7aa9d45c3e30835b4ea13d8134335a69e9e`) — Run なし (`READY`)
- **オーナー判断**: 収録する（PG18 単枠先行） / 見送る
- **収録確定後の適用先**: `pgextwin/build`, `pgextwin/catalog`
  1. pgextwin/build で PG18 監視セット（6 メンバー）を正式ビルド・署名・NOTICE 確定する。
  2. pgextwin/catalog へ #1857 契約の監視セット install 定義とレジストリを反映し、site/data/not-included.json から pg_statsinfo を控除する。
  3. tools/site/build_site.py --check 通過後に公開反映する。

## `pg_jieba`（親 `0/3` 不変）

- **対象 PG**: PG15, PG16, PG17, PG18, PG19 ／ **ライセンス**: BSD-3-Clause（同梱辞書 NOTICE 含む）
- **制約注記**: 同梱辞書ファイル群のライセンス／NOTICE 最終承認が必要。
- **実測証跡**:
  - `central-static-k4-functional`: `#1892` (`d7a9d0e67c6fb469136418fb9981b0703db1f90e`) — Run `52446142742` / Artifact `18113062396` (`PASS`)
  - `prior-pg18-functional-contract`: `#1880` (`caf8c4fd74eab55f657698fd409f054481f4509e`) — Run `52416175467` / Artifact `18099364830` (`PASS`)
- **オーナー判断**: 収録する（PG15–19） / 見送る
- **収録確定後の適用先**: `pgextwin/build`, `pgextwin/catalog`
  1. pgextwin/build へ #1892 静的 K4・ZIP 配置契約を移植し、PG15–19 正式ビルド・署名・同梱辞書 NOTICE を確定する。
  2. pgextwin/catalog レジストリへ登録し、tools/site/build_site.py --check 通過後に公開反映する。

## `pg_tokenizer`（親 `0/3` 不変）

- **対象 PG**: PG15, PG16, PG17, PG18 ／ **ライセンス**: Apache-2.0（実配布閉包 NOTICE 確認対象）
- **制約注記**: PG19 非対応（上流 pgrx =0.16.1 固定）。 gemma2b / wiki_tocken モデル除外を維持。 実配布閉包 NOTICE の最終承認が必要。
- **実測証跡**:
  - `central-package-resolver`: `#1900` (`a4d41ea9ad1eb555fb5c60bceb277abb26e72516`) — Run `52452660026` / Artifact `18117770748` (`PASS`)
  - `static-license-pg18`: `#1890` (`50fbc88adc14e6d56971e663917cdbcff9310f7b`) — Run `52424611795` / Artifact `18105216490` (`PASS`)
  - `prior-pg18-contract`: `#1882` (`6ddcbc8da13beda8de0b9125cd1762f547f58a81`) — Run `52416187266` / Artifact `18100058862` (`PASS`)
- **オーナー判断**: 収録する（PG15–18・PG19 非対応注記付き） / 見送る
- **収録確定後の適用先**: `pgextwin/build`, `pgextwin/catalog`
  1. pgextwin/build へ #1900 / #1890 契約を移植し、gemma2b/wiki_tocken 除外維持で PG15–18 正式ビルド・署名・閉包 NOTICE を確定する。
  2. pgextwin/catalog レジストリへ登録（PG19 非対応注記付き）し、tools/site/build_site.py --check 通過後に公開反映する。

## `zhparser`（親 `0/3` 不変）

- **対象 PG**: PG15, PG16, PG17, PG18, PG19 ／ **ライセンス**: PostgreSQL + SCWS 1.2.3 static（SCWS 同梱 NOTICE 含む）
- **制約注記**: SCWS 1.2.3 静的リンク同梱の NOTICE 最終承認が必要。
- **実測証跡**:
  - `central-static-k4-functional`: `#1891` (`8a775a0347810282e1fdad8a2b85ccea26317ccc`) — Run `52446900576` / Artifact `18113877085` (`PASS`)
  - `prior-pg18-functional-contract`: `#1881` (`8c8cbc2a0dc98a5d8ca6d02bbdf7b6ad2de9aed0`) — Run `52420854177` / Artifact `18103420013` (`PASS`)
- **オーナー判断**: 収録する（PG15–19） / 見送る
- **収録確定後の適用先**: `pgextwin/build`, `pgextwin/catalog`
  1. pgextwin/build へ #1891 静的 SCWS・K4 契約を移植し、PG15–19 正式ビルド・署名・SCWS NOTICE を確定する。
  2. pgextwin/catalog レジストリへ登録し、tools/site/build_site.py --check 通過後に公開反映する。
