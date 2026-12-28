# グループC1候補 3件（pg_jieba・pg_tokenizer・zhparser）正式公開用文面 直接入力（0/3 → 3/3, Draft Only）

> **Status**: Draft direct input only — **3 拡張はいずれも候補段階であり、現時点で正式収録・公開・署名・マージ・上流送信は未実施です。** `pgextwin/catalog` `registry/current.json` との照合により、対象 3 件はいずれも未収録（**新規正式収録** 3 件・既収録更新 0 件）であることを確認済みです。既存の公開候補 PR（`#1780`, `#1781`, `#1782`, `#1791`, `#1792`）およびカタログ情報で確認できる事実のみを記載し、正式公開時に確定するバージョン・対応 PG メジャー範囲・公開日・SHA-256 等は**「要確認・真正値へ差し替え」**として分離しています。私的マスタや非公開の準備内容は一切含みません。

## 0. 対象 3 件のサマリー（全件 新規正式収録）

| # | 拡張機能 ID | 区分 | カテゴリ | 候補検証状況（公開確認済み） |
| --- | --- | --- | --- | --- |
| 1 | `pg_jieba` | 新規正式収録 | `text-search` | PG 15〜19 候補試験 success（現時点は候補段階） |
| 2 | `pg_tokenizer` | 新規正式収録 | `text-search` | 候補構成 PG 15〜18（PG 19 は上流 `pgrx =0.16.1` 固定のため現状非対応、`gemma2b`/`wiki_tocken` 除外） |
| 3 | `zhparser` | 新規正式収録 | `text-search` | PG 15〜19 候補試験 success（現時点は候補段階） |

## 1. 各件のカタログ紹介文（EN / JA）と個別収録告知の短文（EN / JA）

### 1-1. `pg_jieba`（新規正式収録候補 / category: `text-search`）
- **区分**: 新規正式収録（`pgextwin/catalog` `registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**:
  A PostgreSQL full-text search tokenizer extension for Chinese text segmentation based on `cppjieba`, bundling standard UTF-8 dictionary files under `share/tsearch_data/`.
- **カタログ紹介文（JA）**:
  `cppjieba` を用いて中国語テキストの分かち書き・全文検索を行う PostgreSQL トークナイザ拡張機能です。標準の UTF-8 辞書ファイルを `share/tsearch_data/` へ同梱します。
- **収録告知の短文（EN）**:
  `pg_jieba` has been added to the pgextwin Windows x64 catalog to provide Chinese full-text search segmentation based on `cppjieba`, with standard UTF-8 dictionaries bundled under `share/tsearch_data/`. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲（候補試験は PG 15–19 success）]`), and SHA-256 checksums are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**:
  `cppjieba` による中国語全文検索トークナイザ拡張機能 `pg_jieba`（標準 UTF-8 辞書同梱）を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲（候補試験は PG 15–19 success）]`）や SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**:
  - 上流: `jaiminpan/pg_jieba`（候補検証版 `v2.0.1`、BSD-3-Clause；`cppjieba` v5.0.0 MIT・`limonp` MIT・辞書データ MIT を同梱、Windows 向け 1 行パッチ `0001-fix-jieba_lextype-palloc-size.patch` 適用）。
  - 公開記録: `staging PR #1780`, `staging PR #1792`, `catalog PR #32`, `pgextwin/catalog` `registry/current.json`（未収録確認）。
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット・`packagingRevision`（要確認・真正値へ差し替え）
  - 正式公開時の確定対応 PostgreSQL メジャーバージョン範囲（候補試験は PG 15–19 success、正式採用枠は要確認）
  - 互換パッチ表記・辞書コーパス来歴および第三者ライセンス通知（`THIRD-PARTY-NOTICES.md`・`package-meta.json`）
  - 正式パッケージ公開日・アセット URL・SHA-256・署名証跡（要確認・真正値へ差し替え）

### 1-2. `pg_tokenizer`（新規正式収録候補 / category: `text-search`）
- **区分**: 新規正式収録（`pgextwin/catalog` `registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**:
  A PostgreSQL full-text search extension for segmenting and tokenizing text (requiring `shared_preload_libraries = 'pg_tokenizer'`). In this Windows build, the upstream built-in `gemma2b` and `wiki_tocken` models are excluded, while `bert_base_uncased` and `llmlingua2` remain available (users can also register custom models locally via `tokenizer_catalog.create_huggingface_model`); PostgreSQL 19 is currently unsupported because upstream pins `pgrx =0.16.1`.
- **カタログ紹介文（JA）**:
  PostgreSQL の全文検索向けにテキストの分かち書き・トークン化を行う拡張機能です（`shared_preload_libraries = 'pg_tokenizer'` が必要）。Windows 向け構成では組み込みモデルのうち `gemma2b` と `wiki_tocken` を除外しており、`bert_base_uncased` と `llmlingua2` を利用できます（必要に応じて `tokenizer_catalog.create_huggingface_model` でローカル登録も可能）。なお、上流が `pgrx =0.16.1` に固定されているため、PostgreSQL 19 は現状非対応です。
- **収録告知の短文（EN）**:
  `pg_tokenizer` has been added to the pgextwin Windows x64 catalog for full-text segmentation and tokenization (`shared_preload_libraries = 'pg_tokenizer'` required; built-in `gemma2b` and `wiki_tocken` models are excluded, while `bert_base_uncased` and `llmlingua2` remain available). Signed packages are provided for `[要確認・真正値へ差し替え: 確定 PG メジャー範囲（候補構成は PG 15–18、PG 19 は上流 pgrx =0.16.1 固定のため現状非対応）]`, with SHA-256 checksums and Windows notes on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**:
  全文検索向けトークナイザ拡張機能 `pg_tokenizer`（`shared_preload_libraries = 'pg_tokenizer'` 必須・組み込みモデル `gemma2b` / `wiki_tocken` 除外、`bert_base_uncased` / `llmlingua2` 利用可能）を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲（候補構成は PG 15–18、PG 19 は上流 pgrx =0.16.1 固定のため現状非対応）]`）、SHA-256 チェックサム、および Windows 環境での注意点はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**:
  - 上流: `supervc-stack/pg_tokenizer.rs`（旧 `tensorchord/pg_tokenizer.rs`、候補検証版 `0.1.1`、Apache-2.0、Rust / `pgrx` `0.16.1`）。
  - 候補試験・制約: PG 19 は上流 `pgrx` 固定のため現状不可（候補構成は PG 15–18）。組み込みモデルの `gemma2b` と `wiki_tocken` は除外済み。Windows `EXEC_BACKEND` 向けパッチ適用。
  - 公開記録: `staging PR #1781`, `catalog PR #32`, `pgextwin/catalog` `registry/current.json`（未収録確認）。
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット・`packagingRevision`（要確認・真正値へ差し替え）
  - 正式公開時の確定対応 PostgreSQL メジャーバージョン範囲（現状 PG 15–18、PG 19 は非対応）
  - `gemma2b` / `wiki_tocken` 除外および Windows バックエンド単位ロードの制限注記（`package-limitations.json` 反映内容）
  - 正式パッケージ公開日・アセット URL・SHA-256・署名証跡（要確認・真正値へ差し替え）

### 1-3. `zhparser`（新規正式収録候補 / category: `text-search`）
- **区分**: 新規正式収録（`pgextwin/catalog` `registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**:
  A PostgreSQL full-text search parser extension for Chinese text segmentation built with statically linked SCWS, bundling `dict.utf8.xdb` and `rules.utf8.ini` under `share/tsearch_data/`.
- **カタログ紹介文（JA）**:
  SCWS を静的リンクして中国語テキストの分かち書き・全文検索を行う PostgreSQL パーサー拡張機能です。辞書 `dict.utf8.xdb` とルール `rules.utf8.ini` を `share/tsearch_data/` へ同梱します。
- **収録告知の短文（EN）**:
  `zhparser` has been added to the pgextwin Windows x64 catalog as a Chinese full-text search parser built with statically linked SCWS and bundled `dict.utf8.xdb` / `rules.utf8.ini` under `share/tsearch_data/`. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲（候補試験は PG 15–19 success）]`), and SHA-256 checksums are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**:
  SCWS を静的リンクした中国語全文検索パーサー拡張機能 `zhparser`（`dict.utf8.xdb`・`rules.utf8.ini` 同梱）を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲（候補試験は PG 15–19 success）]`）や SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**:
  - 上流: `amutu/zhparser`（候補検証版 `v2.3`、PostgreSQL License）＋ `hightman/scws` `1.2.3` 静的リンク（BSD-3-Clause、追加 DLL なし、サブコンポーネント通知 PHP-3.01 / UW 含む）。
  - 公開記録: `staging PR #1782`, `staging PR #1791`, `catalog PR #32`, `pgextwin/catalog` `registry/current.json`（未収録確認）。
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット・`packagingRevision`（要確認・真正値へ差し替え）
  - 正式公開時の確定対応 PostgreSQL メジャーバージョン範囲（候補試験は PG 15–19 success、正式採用枠は要確認）
  - SCWS 1.2.3・PHP-3.01 / UW 通知および辞書ファイル来歴の `THIRD-PARTY-NOTICES.md`・`package-meta.json` 整合
  - 正式パッケージ公開日・アセット URL・SHA-256・署名証跡（要確認・真正値へ差し替え）

## 2. 3 件まとめ告知用短文（GitHub Discussions 一括投稿用テンプレート・各 4 文）

> **注意**: 以下は正式公開が完了したタイミングで、`[要確認・真正値へ差し替え: ...]` を実測の真正値に置換してから投稿するためのテンプレートです（現時点で正式収録済みではありません）。

### English (4 sentences)
We have added three Chinese text-segmentation and tokenization extensions — `pg_jieba`, `pg_tokenizer`, and `zhparser` — to the pgextwin Windows x64 catalog (`[要確認・真正値へ差し替え: release date and exact versions]`). `pg_jieba` and `zhparser` are available for `[要確認・真正値へ差し替え: confirmed PG major versions, e.g. PostgreSQL 15–19]`, while `pg_tokenizer` is available for `[要確認・真正値へ差し替え: confirmed PG major versions, e.g. PostgreSQL 15–18]` (PostgreSQL 19 is currently unsupported due to the upstream `pgrx` version pin, and the built-in `gemma2b` and `wiki_tocken` models are excluded). Each package is distributed through the signed catalog feed with provenance metadata and third-party license notices, and can be inspected and installed with `pgextwin` (`install` runs in dry-run mode by default; add `--apply` to write). Full version details, SHA-256 checksums, and Windows usage notes are published on the catalog page (`https://pgextwin.github.io/catalog/en/`).

### 日本語 (4文)
Windows x64 向け pgextwin カタログに、中国語テキストの分かち書き・トークン化を行う `pg_jieba`・`pg_tokenizer`・`zhparser` の 3 拡張機能を新たに収録しました（`[要確認・真正値へ差し替え: 公開日および確定収録バージョン]`）。対応バージョンは `pg_jieba`・`zhparser` が `[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`、`pg_tokenizer` が `[要確認・真正値へ差し替え: 確定 PG メジャー範囲（PG 19 は上流 pgrx 固定のため現状非対応）]` であり、`pg_tokenizer` では組み込みモデルの `gemma2b` と `wiki_tocken` を除外しています。各パッケージは来歴情報と第三者ライセンス表記を添えて署名付きカタログフィードから配布しており、`pgextwin` CLI（`install` は既定ドライラン、`--apply` 指定時に配置）で確認・導入できます。各拡張の収録バージョン、SHA-256 チェックサム、および Windows 環境での注意点はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。

## 3. 公開直前チェックリスト（正式公開時に差し替える真正値の一覧）

1. **収録バージョン・タグ・コミット（3 拡張すべて）**
   - [ ] `pg_jieba` / `pg_tokenizer` / `zhparser` の正式採用バージョン・`packagingRevision`・上流タグおよびコミット SHA を確定値へ差し替え
2. **対応 PostgreSQL メジャーバージョン範囲**
   - [ ] `pg_jieba`・`zhparser` の正式採用枠（候補試験は PG 15–19 success）を確定し、告知文の `[要確認・真正値へ差し替え: ...]` を置換
   - [ ] `pg_tokenizer` の正式採用枠（PG 15–18、PG 19 は上流 `pgrx` 固定のため対象外）を確定し、告知文を置換
3. **配布アセット・チェックサム・署名証跡**
   - [ ] 各スロットのダウンロード URL、アセット名、SHA-256 ハッシュが `registry/current.json` および署名済みカタログフィードと一致すること
   - [ ] 署名付き install grant および来歴照合（`pgextwin verify` / `pgextwin install` ドライラン）が通過すること
4. **機能制限・ライセンス・辞書データ通知**
   - [ ] `pg_tokenizer` の `gemma2b` / `wiki_tocken` 除外、`shared_preload_libraries` 必須、Windows バックエンド単位ロード、PG 19 非対応が `site/data/package-limitations.json` およびドキュメントへ正確に反映されていること
   - [ ] `pg_jieba`（BSD-3-Clause + `cppjieba`/`limonp`/辞書 MIT）および `zhparser`（PostgreSQL License + SCWS 1.2.3 BSD-3-Clause + PHP-3.01 / UW 通知 + 辞書来歴）の `LICENSE` / `THIRD-PARTY-NOTICES.md` が配布 ZIP と一致すること
   - [ ] `site/data/package-meta.json` の `hasPatches`・`officialUrl`・`upstreamUpdatedOn`・`packagePublishedOn` を真正値へ更新すること
5. **カタログ・Website 整合と最終承認**
   - [ ] `tools/site/build_site.py --check` および関連テストが PASS すること
   - [ ] 告知文の `[要確認・真正値へ差し替え: ...]` がすべて実測の真正値に置換され、未置換プレースホルダが残っていないこと
   - [ ] 正式収録・署名・公開・Discussions 投稿に対するオーナーの明示的な最終承認が完了していること
