# 正式収録対象判断表 直接入力（計16件: B3 4・B4 5・B6残り 3・C1 3・pg_statsinfo 1）

- **対象件数**: 計 **16 件**（グループ B3: `4` / B4: `5` / B6残り: `3` / グループ C1: `3` / `pg_statsinfo`: `1`）
- **進捗増分**: 正式収録対象判断の直接入力 **`0/16 → 16/16`**（各 `0/1 → 1/1`）。正式なグループ B 候補（`14/26`）・グループ C1 候補（`0/3`）・`pg_statsinfo` 移植（`0/1`）・正式収録・公開はすべて不変。
- **除外対象**: グループ A（旧 1）および `odbc_fdw`（旧 2）の新規準備作業は一切含まない。
- **根拠 staging ドラフト PR（全 5 本 `OPEN / isDraft: true` 照合済み）**:
  - `#1861` (`rehearsal/group-b3-unconfirmed-resolution-direct-input-v1`, HEAD `80fb985652a861c4073dc9b4d3e46675110897c7`) — B3 4 件
  - `#1862` (`rehearsal/group-b4-unconfirmed-resolution-direct-input-v1`, HEAD `449b1e8d3a56a7f11004f3f142b16888767a16dc`) — B4 5 件
  - `#1863` (`rehearsal/group-b6-unconfirmed-resolution-direct-input-v1`, HEAD `56d1926e140bbc7a01a95d0efb99c014c7bc4f9f`) — B6 残り 3 件
  - `#1864` (`rehearsal/group-c1-formal-inclusion-dispatch-input-v1`, HEAD `9a553ecafd316ce1eb50f16915f3e944e85f8470`) — C1 3 件
  - `#1865` (`rehearsal/pg-statsinfo-formal-inclusion-dispatch-input-v1`, HEAD `bebe0870e2d5fa115e6f1e7b3fe27e2a174ced8d`) — `pg_statsinfo` 1 件
- **安全ガード**: `draftOnly: true` / `merged: false` / `published: false` / `formallyIncluded: false` / `signed: false` / `upstreamSent: false` / `billed: false`
- **照合日**: `2026-12-29`（JST）

---

## 1. 実数サマリ（16 件内訳）

| 区分 | 件数 | 対象拡張 |
| --- | ---: | --- |
| 候補プローブ実績あり・オーナー判定待ち | **9** | `pg_parquet`, `pg_graphql`, `pg_jsonschema`, `vectorscale`, `wrappers`, `pg_jieba`, `pg_tokenizer`, `zhparser`, `pg_statsinfo` |
| 候補プローブ未実施・着手可（`dispatch_ready: true`） | **2** | `parquet_fdw`, `parquet_s3_fdw` |
| 現行非収録据え置き（`not-included.json` 掲載・`dispatch_ready: false`） | **5** | `pg_mooncake`, `zombodb`, `citus`, `documentdb`, `pg_net` |
| **合計** | **16** | 未検証項目総数: **57 件**（B3: 16 / B4: 17 / B6残り: 9 / C1: 9 / `pg_statsinfo`: 6） |

---

## 2. 正式収録対象判断表（16 件全件・実数ベース）

| # | グループ | 拡張名 | 根拠 PR | 候補実測（PG 15–19） | ライセンス・通知状況 | 未検証項目数 | 機能保証の要否・主な条件 | `not-included.json` 状態 |
| -: | --- | --- | --- | --- | --- | ---: | --- | --- |
| 1 | B3 | `parquet_fdw` | `#1861` | `0/5` 枠（未実施、`dispatch_ready: true`） | `PostgreSQL License`（Arrow/Parquet 依存通知要） | 5 | **要**（MSVC ビルド＋ローカル Parquet 読み取りスモーク＋同梱 DLL 確認） | 未掲載 |
| 2 | B3 | `parquet_s3_fdw` | `#1861` | `0/5` 枠（未実施、`dispatch_ready: true`） | `PostgreSQL-equivalent (Toshiba + adjust)`（Arrow/Parquet＋AWS SDK 通知要） | 5 | **要**（ローカル／S3 経路＋WinHTTP/Schannel TLS スモーク確認） | 未掲載 |
| 3 | B3 | `pg_parquet` | `#1861` | `4/5` 枠 PASS（PG 16–19 ローカル COPY PASS、PG 15 `#1822` 未確認） | `PostgreSQL License`（Rust クレート通知要） | 4 | **要**（PG 15 実測＋クラウドストレージ経路検証または制限注記判断） | 未掲載 |
| 4 | B3 | `pg_mooncake` | `#1861` | `0/5` 枠（`dispatch_ready: false`） | `MIT`（複合構成: Rust `cdylib`＋`pg_duckdb`＋`duckdb_mooncake`） | 2 | **据え置き**（将来昇格時のみ複合構成・ABI 検証要） | `out-of-scope` (`2026-12-21`) |
| 5 | B4 | `pg_graphql` | `#1862` | `4/5` 枠 PASS（PG 15–18 `success`、PG 19 上流未対応） | `Apache-2.0`（`#1784` lock `282/282` 計測、配布閉包未確定） | 4 | **要**（配布閉包ライセンス確定＋PG 19 未対応注記要否） | 未掲載 |
| 6 | B4 | `pg_jsonschema` | `#1862` | `4/5` 枠 PASS（PG 15–18 `success`、PG 19 上流未対応） | `Apache-2.0`（`#1784` lock `269/269` 計測、配布閉包未確定） | 4 | **要**（配布閉包ライセンス確定＋`not-included.json` 同時削除＋PG 19 注記要否） | `in-progress` (`2026-12-21`) |
| 7 | B4 | `vectorscale` | `#1862` | `4/5` 枠 PASS（PG 15–18 `success`、PG 19 上流未対応） | `PostgreSQL`（`#1859` 生成 lock `306/306` 計測、配布閉包未確定） | 3 | **要**（`pgvector` 併用前提＋固定 lock 運用＋配布閉包ライセンス確定） | 未掲載 |
| 8 | B4 | `wrappers` | `#1862` | `3/5` 枠 PASS・`2/5` 枠 `cancelled`（Auth0 FDW 単体: PG 17/18/実験19 PASS、PG 15/16 `cancelled`） | `Apache-2.0`（lock `1010` crates、採用 FDW 閉包棚卸し未実施） | 4 | **要**（正式 FDW feature 範囲確定＋PG 15/16 再実行＋依存監査） | 未掲載 |
| 9 | B4 | `zombodb` | `#1862` | `0/5` 枠（上流アーカイブ済み・PG 13–15 固定） | `Apache-2.0`（lock `322` crates） | 2 | **据え置き**（PG 15 限定非収録方針のため現状対象外） | `out-of-scope` (`2026-12-28`) |
| 10 | B6残 | `citus` | `#1863` | `0/5` 枠（`dispatch_ready: false`） | `AGPL-3.0`（現行収録方針と相違） | 3 | **据え置き**（AGPL-3.0 方針改定＋大規模 Windows 移植成立が前提） | `ineligible-by-terms` (`2026-12-28`) |
| 11 | B6残 | `documentdb` | `#1863` | `0/5` 枠（`dispatch_ready: false`） | `MIT`（3 コンポーネント複合構成） | 3 | **据え置き**（単一拡張化または複合配布方針承認が前提） | `out-of-scope` (`2026-12-28`) |
| 12 | B6残 | `pg_net` | `#1863` | `0/5` 枠（`dispatch_ready: false`） | `Apache-2.0`（＋`curl` 通知） | 3 | **据え置き**（`epoll`/`kqueue` の Windows イベントループ実装が前提） | `out-of-scope` (`2026-12-28`) |
| 13 | C1 | `pg_jieba` | `#1864` | `5/5` 枠 PASS（PG 15–19、`#1780/#1792` 計 5 runs `success`） | `BSD-3-Clause`（＋MIT `cppjieba` v5.0.0・`limonp`・UTF-8 辞書） | 3 | **要**（辞書コーパス再配布可否＋PG 15–19 採用枠承認） | 未掲載 |
| 14 | C1 | `pg_tokenizer` | `#1864` | `4/5` 枠 PASS（PG 15–18 マトリクス `#1781` `success`、PG 19 非対応確定） | `Apache-2.0`（＋Rust クレート通知） | 3 | **要**（`gemma2b`/`wiki_tocken` 除外・`shared_preload_libraries`・`EXEC_BACKEND` 制約明記） | 未掲載 |
| 15 | C1 | `zhparser` | `#1864` | `5/5` 枠 PASS（PG 15–19、`#1782/#1791` 計 5 runs `success`、PG 19 は shim 適用） | `PostgreSQL`（＋静的 SCWS 1.2.3 `BSD-3-Clause`・PHP-3.01/UW 通知） | 3 | **要**（SCWS／辞書通知確認＋PG 19 shim 採否・`hasPatches` 確定） | 未掲載 |
| 16 | 監視 | `pg_statsinfo` | `#1865` | PG 18 中央 Build `1/1` PASS（`#1858` Run `52392486265`）＋`#1790` 単枠 5 runs PASS（PG 15–17 中央契約未実施・PG 19 実験枠・`#1857` CLI Windows 未実測） | 上流 `ossc-db/pg_statsinfo` ハッシュ固定済み（最終 ZIP 照合待ち） | 6 | **要**（6 ペイロード CLI 契約 Windows 実測＋常駐デーモン／OS 統計制限表記確定＋`not-included.json` 同時削除） | `in-progress` (`2026-12-21`) |

---

## 3. 横断的な未検証項目（判断保留の理由）

以下は 16 件のすべてまたは複数件に共通して未検証であり、本表では推測で補完せず「未検証」として分離している。

1. **最終配布 ZIP の署名・SHA-256・アセット URL・公開日・install grant**（16/16 件で未確定。正式ビルド・署名・リリース完了後にのみ確定可能）
2. **Rust 静的リンク拡張の配布閉包（actual distributed closure）ベースライセンス確定**（`pg_parquet`・`pg_graphql`・`pg_jsonschema`・`vectorscale`・`wrappers`・`pg_tokenizer` の 6 件。`#1784`/`#1859` は lock 全体計測であり、最終配布 DLL 閉包の OR ライセンス選択・`THIRD-PARTY-NOTICES.md` は未確定）
3. **未実施／未完了の候補プローブ枠**（`parquet_fdw` 5 枠・`parquet_s3_fdw` 5 枠・`pg_parquet` PG 15 `#1822`・`wrappers` PG 15 `#1852` / PG 16 `#1851` `cancelled`・`pg_statsinfo` Catalog/CLI `#1857` `cli-contract-fixtures.yml` Windows 実測）
4. **オーナー方針・採用枠判断**（`wrappers` 有効 FDW 範囲、`pg_jieba` 辞書コーパス来歴、`zhparser` PG 19 shim 採否、`pg_statsinfo` PG 18 先行 vs PG 15–17/19・`pg_stats_reporter` 扱い・機能制限表記、据え置き 5 件の非収録継続確認）
