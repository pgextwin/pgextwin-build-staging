# Group C1 候補3件（pg_jieba・pg_tokenizer・zhparser）正式収録準備・dispatch可能な入力票（direct input v1）

- **対象拡張（3件）**: `pg_jieba` / `pg_tokenizer` / `zhparser`
- **進捗増分**: C1「正式収録準備・dispatch可能な入力票」 **`0/3 → 3/3`**（各 `0/1 → 1/1`、+3）。正式なグループ C1 候補数（`0/3`）および正式収録・公開（`0/3`）は不変。
- **既存 staging ドラフト PR との非重複・役割分担**:
  - `staging PR #1828`（`rehearsal/group-c1-release-copy-direct-input-v1`, HEAD `e280d2860dce3ea4b90c1dfcc5aa23a009a16694`）: カタログ紹介文・収録告知短文（EN/JA）の正本
  - `staging PR #1860`（`rehearsal/group-c1-unconfirmed-resolution-direct-input-v1`, HEAD `8cb9bf68a8310a1f8272d6758da9781b2e182e33`）: `not-included.json` 照合・`package-limitations.json` / `THIRD-PARTY-NOTICES.md` 文面の正本
  - **本パック（v1）**: `#1828`・`#1860` の文面を再掲せず、既存候補プローブ PR（`#1780/#1792`, `#1781`, `#1782/#1791`）の完全 HEAD・検証済み Run ID・workflow・前提条件を束ねた**後段即 dispatch 可能な入力票**および**未確定事項の段階的解消手順**を提供する。
- **安全ガード**: `draftOnly: true` / `dispatched: false` / `merged: false` / `published: false` / `formallyIncluded: false` / `signed: false` / `upstreamSent: false` / `billed: false` / `repoMutated: false`
- **照合日**: `2026-12-29`（JST）

---

## 1. 後段即 dispatch 可能な入力票サマリ（確定済み証跡）

| 拡張 | 根拠プローブ PR / ブランチ / 完全 HEAD | 候補 workflow | 確認済み `success` Run ID | 候補 PG 枠 | `not-included.json` |
| --- | --- | --- | --- | --- | --- |
| `pg_jieba` | `#1780` (`candidate/pg_jieba-pg18-v1`, `d39473055534863176cbf9ebbf4b31ad9d625166`) / `#1792` (`candidate/pg-jieba-cross-pg-v1`, `f1108a008600a6c5353761414a4fd072eec8b53c`) | `.github/workflows/pg_jieba-candidate.yml` | PG18: `52316716307`（`#1780`）、PG15/16/17/19: `52336549909`, `52337383733`, `52338113759`, `52338420411`（`#1792`） | PG 15–19（候補プローブ） | 未掲載（変更不要） |
| `pg_tokenizer` | `#1781` (`candidate/pg_tokenizer-pg18-v1`, `2cba8f3f7c89061f61befcccb439d75f03ae6907`) | `.github/workflows/pg_tokenizer-candidate.yml` | PG15–18 マトリクス: `52327763873`（`#1781`） | PG 15–18（PG 19 は `pgrx =0.16.1` 固定により非対応確定） | 未掲載（変更不要） |
| `zhparser` | `#1782` (`candidate/zhparser-pg18-v1`, `2c026c66df22a2687802425042375a70486238a9`) / `#1791` (`candidate/zhparser-cross-pg-single-v1`, `c6aa5f8aac5f0e20dd15dafa90020cebed4b331d`) | `.github/workflows/zhparser-candidate.yml` | PG18: `52310653249`（`#1782`）、PG15/16/17/19: `52335680827`, `52336542555`, `52337376566`, `52338106660`（`#1791`） | PG 15–19（PG 19 は `#1791` shim 適用） | 未掲載（変更不要） |

---

## 2. 各拡張の正式収録判定・未確定解消手順と dispatch 入力票

### 2.1 `pg_jieba`（`jaiminpan/pg_jieba` `v2.0.1` / `8120aaf1f7ef70c0efbcdf22f0c9884141ad8b8b`）
- **前提条件（確定）**:
  - `cppjieba` v5.0.0（`45809955f5a345886ec3d49cbed3ec68ced70b1c`）同梱、`hasPatches: true`（`extensions/pg_jieba/patches/0001-fix-jieba_lextype-palloc-size.patch`）。
  - 既存公開文面は `#1828`、ライセンス・`not-included.json` 照合文面は `#1860` を参照。
- **未確定事項の解消手順（順次に確認）**:
  1. **Gate C1-J1（辞書コーパス来歴・配布判断）**: 同梱 UTF-8 辞書（`share/tsearch_data/`）の再配布可否と `THIRD-PARTY-NOTICES.md` 記載内容をオーナーが確認・承認する。
  2. **Gate C1-J2（採用版・`packagingRevision`・対応 PG 枠）**: `v2.0.1`（`control` 既定 `1.1.0`）の表記統一・`packagingRevision`・PG 15–19 の正式採用枠をオーナーが承認する。
  3. **Gate C1-J3（正式ビルド dispatch & カタログ反映）**: 上記承認後のみ `pgextwin/build` へ正式ビルドを投入し、確定した公開日・URL・SHA-256・署名付き install grant を `pgextwin/catalog`（`registry/current.json`・`site/data/package-meta.json`）へ反映する。
- **正式収録判定・dispatch 引き継ぎ短文（EN / JA）**:
  - **EN**: `pg_jieba (v2.0.1, BSD-3-Clause + MIT cppjieba/dictionaries) has verified Windows x64 candidate probes across PG 15–19 (#1780/#1792). Formal build dispatch is gated on owner sign-off for dictionary-corpus redistribution, final PG major range, and packagingRevision.`
  - **JA**: `pg_jieba（v2.0.1、BSD-3-Clause＋MIT cppjieba/辞書）は PG 15–19 の Windows x64 候補プローブ通過済み（#1780/#1792）です。辞書コーパス再配布可否・確定 PG メジャー範囲・packagingRevision のオーナー承認後に正式ビルドへ投入できます。`

### 2.2 `pg_tokenizer`（`supervc-stack/pg_tokenizer.rs` `0.1.1` / `2a3afc523353eff623b56aa8f911637476eabaf9`）
- **前提条件（確定）**:
  - `Apache-2.0`、Rust / `pgrx =0.16.1`、`hasPatches: true`（`gemma2b`/`wiki_tocken` 除外＋Windows `EXEC_BACKEND` パッチ）、`shared_preload_libraries = 'pg_tokenizer'` 必須、**PG 19 非対応確定**。
  - 既存公開文面は `#1828`、`package-limitations.json`（EN/JA）およびライセンス文面は `#1860` を参照。
- **未確定事項の解消手順（順次に確認）**:
  1. **Gate C1-T1（Rust 依存クレート通知・`EXEC_BACKEND` 制約確認）**: 最終配布 ZIP に同梱する Rust クレート一覧の `THIRD-PARTY-NOTICES.md` と Windows バックエンド単位ロード挙動の記載範囲を確定する。
  2. **Gate C1-T2（採用版・`packagingRevision`・PG 15–18 採用枠）**: `0.1.1`・`packagingRevision`・PG 15–18 全 4 枠（PG 19 除外）の正式採用をオーナーが承認する。
  3. **Gate C1-T3（正式ビルド dispatch & カタログ反映）**: 上記承認後のみ `pgextwin/build` へ正式ビルドを投入し、`registry/current.json`・`site/data/package-meta.json`・`site/data/package-limitations.json`（`#1860` 文面）を同時反映する。
- **正式収録判定・dispatch 引き継ぎ短文（EN / JA）**:
  - **EN**: `pg_tokenizer (0.1.1, Apache-2.0, pgrx 0.16.1) has a verified Windows x64 PG 15–18 candidate matrix (#1781; PG 19 unsupported). Formal build dispatch is gated on owner sign-off for bundled Rust crate notices, PG 15–18 scope, and packagingRevision.`
  - **JA**: `pg_tokenizer（0.1.1、Apache-2.0、pgrx 0.16.1）は Windows x64 PG 15–18 マトリクス通過済み（#1781、PG 19 非対応確定）です。Rust クレート通知・PG 15–18 採用枠・packagingRevision のオーナー承認後に正式ビルドへ投入できます。`

### 2.3 `zhparser`（`amutu/zhparser` `v2.3` / `dd292fd591edbcb7ebee79d3c3cdc969e9cddced`）
- **前提条件（確定）**:
  - `PostgreSQL License`、SCWS `1.2.3`（`a04ef5e655213eb6b07fb57761d0eac72c281ad4`, `BSD-3-Clause`、PHP-3.01 / UW 通知含む）を静的リンクし追加実行時 DLL なし、`dict.utf8.xdb` / `rules.utf8.ini` 同梱。
  - 既存公開文面は `#1828`、ライセンス・`not-included.json` 照合文面は `#1860` を参照。
- **未確定事項の解消手順（順次に確認）**:
  1. **Gate C1-Z1（SCWS サブコンポーネント通知・辞書来歴確認）**: PHP-3.01 / UW 通知および `dict.utf8.xdb`・`rules.utf8.ini` 来歴の再配布可否と `THIRD-PARTY-NOTICES.md` 記載をオーナーが承認する。
  2. **Gate C1-Z2（PG 19 shim 採否・`hasPatches`・採用版・`packagingRevision`）**: `v2.3`＋`#1791` PG 19 shim（`hasPatches: true`）を採用するか、PG 15–18 限定または将来タグ待ちにするかをオーナーが決定する。
  3. **Gate C1-Z3（正式ビルド dispatch & カタログ反映）**: 上記承認後のみ `pgextwin/build` へ正式ビルドを投入し、`registry/current.json`・`site/data/package-meta.json` へ反映する。
- **正式収録判定・dispatch 引き継ぎ短文（EN / JA）**:
  - **EN**: `zhparser (v2.3, PostgreSQL License + static SCWS 1.2.3) has verified Windows x64 candidate probes across PG 15–19 (#1782/#1791, using a PG 19 shim). Formal build dispatch is gated on owner sign-off for SCWS/dictionary notices, PG 19 shim adoption (hasPatches), and packagingRevision.`
  - **JA**: `zhparser（v2.3、PostgreSQL License＋静的 SCWS 1.2.3）は PG 15–19 の Windows x64 候補プローブ通過済み（#1782/#1791、PG 19 は shim 適用）です。SCWS／辞書通知・PG 19 shim 採否（hasPatches）・packagingRevision のオーナー承認後に正式ビルドへ投入できます。`

---

## 3. 未確定事項一覧（未確定・確定条件・確認先）

### 3.1 `pg_jieba`
1. **辞書コーパス来歴の最終配布判断および `THIRD-PARTY-NOTICES.md` 同梱確認**
   - 確定条件: 同梱 UTF-8 辞書の再配布可否確認および最終配布 ZIP 内 `THIRD-PARTY-NOTICES.md` の照合承認
   - 確認先: オーナー確認・最終配布 ZIP
2. **正式採用バージョン表記・`packagingRevision`・確定対応 PG メジャー範囲（PG 15–19 内）**
   - 確定条件: `v2.0.1`（control `1.1.0`）表記・`packagingRevision`・PG 15–19 の採用枠に対するオーナー承認
   - 確認先: `staging PR #1780`/`#1792` 証跡・オーナー承認記録
3. **正式パッケージ公開日・アセット URL・SHA-256・署名付き install grant**
   - 確定条件: `pgextwin/build` での正式ビルド・署名・リリース公開完了
   - 確認先: `pgextwin/build` 正式リリース・`registry/current.json`

### 3.2 `pg_tokenizer`
1. **Rust 依存クレート通知および Windows `EXEC_BACKEND` 制約詳細の最終確認**
   - 確定条件: 最終配布 ZIP の `THIRD-PARTY-NOTICES.md` 網羅性および Windows バックエンド単位ロード挙動の注記確認
   - 確認先: 正式ビルド成果物・オーナー確認
2. **正式採用バージョン・`packagingRevision`・確定対応 PG メジャー範囲（PG 15–18 内）**
   - 確定条件: `0.1.1`・`packagingRevision`・PG 15–18 採用枠（PG 19 非対応確定）のオーナー承認
   - 確認先: `staging PR #1781` 実測・オーナー承認記録
3. **正式パッケージ公開日・アセット URL・SHA-256・署名付き install grant**
   - 確定条件: `pgextwin/build` での正式ビルド・署名・リリース公開完了
   - 確認先: `pgextwin/build` 正式リリース・`registry/current.json`

### 3.3 `zhparser`
1. **SCWS サブコンポーネント通知（PHP-3.01 / UW）および辞書来歴の最終配布確認**
   - 確定条件: PHP-3.01 / UW 通知と `dict.utf8.xdb` / `rules.utf8.ini` 来歴の再配布承認および `THIRD-PARTY-NOTICES.md` 同梱確認
   - 確認先: オーナー確認・最終配布 ZIP
2. **PG 19 shim 採否・`hasPatches`・正式採用バージョン・`packagingRevision`・確定対応 PG 範囲**
   - 確定条件: `v2.3`＋`#1791` PG 19 shim 採用か PG 15–18 限定／将来タグ待ちかのオーナー決定と `hasPatches` 確定
   - 確認先: `staging PR #1782`/`#1791` 証跡・オーナー承認記録
3. **正式パッケージ公開日・アセット URL・SHA-256・署名付き install grant**
   - 確定条件: `pgextwin/build` での正式ビルド・署名・リリース公開完了
   - 確認先: `pgextwin/build` 正式リリース・`registry/current.json`
