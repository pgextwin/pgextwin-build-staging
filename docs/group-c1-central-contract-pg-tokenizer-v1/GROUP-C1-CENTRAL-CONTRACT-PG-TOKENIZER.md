# グループ C1 中央接続・機能契約候補 直接入力（`pg_tokenizer`）

- **対象進捗**: `C1中央接続候補ready` `2/3 → 3/3`（`#1877` `pg_jieba`・`zhparser` に続き本 PR で `pg_tokenizer` 完了）
- **正式 C1 候補分子**: `0/3`（不変。単一枠 dispatch 成功およびオーナー承認まで動かさない）
- **根拠 PR**: `pgextwin/pgextwin-build-staging#1781`（PG 15–18 Windows x64 候補マトリクス、`gemma2b`/`wiki_tocken` 除外）、`#1860`（C1 未確定解消）、`#1864`（C1 正式収録準備）、`#1867`（機能保証 11 件）、`#1877`（`pg_jieba`＋`zhparser` 中央接続候補形式）
- **非重複範囲**: dot 担当 4 拡張（`vectorscale`・`pg_parquet`・`pg_jsonschema`・`pg_graphql`）、グループ A（旧 1）、`odbc_fdw`（旧 2）、`#1877` 対象 2 拡張、共有 `scripts/`、正式 `extensions/` には一切触れない。
- **安全ガード**: ドラフト PR のみ。dispatch 実行・正式収録・公開・署名・マージ・上流送信は未実施。

---

## 1. 固定版・ソース・PG 枠実測

- **上流**: `https://github.com/supervc-stack/pg_tokenizer.rs`（旧 `tensorchord/pg_tokenizer.rs`）
- **固定タグ / コミット / ツリー**: `0.1.1` / `2a3afc523353eff623b56aa8f911637476eabaf9` / `239a33dba4b77d432d29a61d8c8ad6dc78989fb4`（`control` 版: `0.1.1`）
- **ビルド系**: `pgrx =0.16.1`、`--no-default-features`、有効フィーチャ `pg15` / `pg16` / `pg17` / `pg18`、除外フィーチャ `lindera-ipadic` / `lindera-ipadic-neologd` / `lindera-unidic` / `lindera-ko-dic` / `lindera-cc-cedict`（IPADIC 非同梱）
- **適用パッチ（`#1781`、`hasPatches: true`）**:
  1. `patches/win32-exec-backend-pg-init.patch`: Windows `EXEC_BACKEND` 子プロセス起動時の `_PG_init()` 判定を `!process_shared_preload_libraries_in_progress` へ修正
  2. `patches/drop-gemma2b-wiki-tocken-models.patch`: **オーナー承認済み**の組み込みモデル `gemma2b`（Gemma Terms of Use 承継）・`wiki_tocken`（WikiText-103 来歴未確認）をソースおよびビルド成果物から除外（DLL バイトスキャン検証付き）
- **PG 枠実測（Windows x64、`#1781`）**:
  - **PG 15 / 16 / 17 / 18**: マトリクス候補試験 **PASS**（Run `52327763873`、初回単一枠 dispatch 推奨は PG 18）
  - **PG 19**: **非対応確定**（上流が `pgrx =0.16.1` 固定かつ `pg19` Cargo feature 未定義のため、別途 `pgrx 0.19+` 昇格が必要）

---

## 2. 同梱物・辞書・モデル来歴とライセンス・K4 配置

- **主ライセンス**: `Apache-2.0`（`LICENSE`、upstream blob `f49a4e16e68b128803cc2dcea614603632b04eac`、`verify-license-bytes.py` 厳密照合対象）
- **組み込みモデル（維持分）**:
  - `assets/model/bert_base_uncased.json`（`google-bert/bert-base-uncased`、`Apache-2.0`、`include_bytes!` 同梱）
  - `assets/model/llmlingua2.json`（`microsoft/llmlingua-2-xlm-roberta-large-meetingbank`、`MIT`、既定プリロードモデル、`include_bytes!` 同梱）
  - ※ `gemma2b`・`wiki_tocken` はオーナー承認済み除外を維持。ユーザー独自モデルは `tokenizer_catalog.create_huggingface_model` でローカル登録可能（ネットワーク通信なし）
- **同梱ストップワード・辞書・主要 Rust クレート**:
  - `assets/stopwords`: `lucene_english`（Apache-2.0）、`nltk_english`（Apache-2.0）、`iso_english`（MIT）
  - `jieba-rs 0.7.2`（MIT、`src/data/dict.txt` を `include-flate` 圧縮同梱）
  - `lindera 0.42.2`（MIT、辞書フィーチャ全除外のため IPADIC 非同梱）
  - `rust-stemmers 1.2.0`（`tensorchord/rust-stemmers` rev `51696378e352688b7ffd4fface615370ff5e8768`、`MIT OR BSD-3-Clause`）
  - `tokenizers 0.21.0`（Apache-2.0、`onig`/Oniguruma `BSD-2-Clause`・`esaxx-rs` `MIT/Apache-2.0` 含む）、`tocken 0.1.0`（Apache-2.0）、`pgrx 0.16.1`（MIT）
- **中央配置候補**:
  - `candidate/pg_tokenizer-central-win32/extension.template.json`（`dll-sql` 配置・`licenses/LICENSE` K4 blob 照合・`THIRD-PARTY-NOTICES.md` 配置定義）
  - `candidate/pg_tokenizer-central-win32/adapter.ps1`（中央 4 引数 `$PgRoot`, `$UpstreamDir`, `$BuildOutputDir`, `$PostgreSqlMajor`、PG 19 明示拒否）
  - `candidate/pg_tokenizer-central-win32/tests/test-contract.json`（Test Contract v2、`preload: "shared"`、`schema/test-contract.schema.json` 準拠）
  - `candidate/pg_tokenizer-central-win32/tests/smoke-test.ps1` / `tests/smoke.sql`

---

## 3. 機能保証 SQL（`candidate/pg_tokenizer-central-win32/tests/smoke.sql`）

- `shared_preload_libraries` に `pg_tokenizer` が含まれること、`CREATE EXTENSION pg_tokenizer` および `extversion=0.1.1` を確認
- テキストアナライザ（Unicode 分割・小文字化・NFKD・`nltk_english`・`english_porter2`）、`bert_base_uncased`、`llmlingua2`、`jieba`、`ngram`、カスタム stopwords / synonym、カスタムコーパスモデルを確認
- オーナー承認済み除外モデル `gemma2b` / `wiki_tocken` が `Model not found` で拒否されることを確認
- ユーザー提供インライン `tokenizer.json` による `create_huggingface_model` ローカル登録と `DROP EXTENSION pg_tokenizer CASCADE` を確認

---

## 4. 未検証項目（`pg_tokenizer`）

1. 上流リポジトリに `Cargo.lock` が未コミットであるため、固定生成 `Cargo.lock` に基づく推移的 Rust クレート通知閉包（`THIRD-PARTY-NOTICES.md`）の最終確定とオーナー承認（K4 正式固定前ゲート）
2. 正式採用バージョン（`0.1.1`）・`packagingRevision`・PG 15–18 全 4 枠採用（PG 19 除外）および `site/data/package-limitations.json` 文面（`#1860`）のオーナー承認
3. 中央 `adapter.ps1`＋Test Contract v2（`preload: "shared"`）＋拡張 `smoke.sql`（`DROP EXTENSION`・複数バックエンド `EXEC_BACKEND` 再現性）の Windows 実ランナー単一枠 dispatch 検証
4. 正式パッケージ公開日・アセット URL・SHA-256・署名付き install grant

---

## 5. Muse Preflight・単一枠 Dispatch 直接入力

| 拡張 | 既存候補 Workflow | 根拠 PR | 推奨単一枠 | 入力パラメータ / 条件 | 期待成果物・停止条件 |
| --- | --- | --- | --- | --- | --- |
| `pg_tokenizer` | `.github/workflows/pg_tokenizer-candidate.yml` | `#1781`＋本 PR 中央接続候補 | PG 18（PG 15–18 対象、PG 19 除外） | 単一枠 `pg_major`、レビュー済み 40 桁 commit 照合、`shared_preload_libraries='pg_tokenizer'` | receipt JSON のみ（バイナリ非アップロード）。`gemma2b`/`wiki_tocken` 検出または `smoke.sql` 失敗時は即時停止 |
