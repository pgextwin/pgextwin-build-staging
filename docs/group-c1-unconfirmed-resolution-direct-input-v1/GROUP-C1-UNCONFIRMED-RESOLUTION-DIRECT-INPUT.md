# グループ C1 候補 3 件（`pg_jieba`・`pg_tokenizer`・`zhparser`）正式候補計上に向けた未確定事項 確定入力（0/3 → 3/3, Draft Only）

- **対象**: グループ C1 候補 3 件（`pg_jieba`, `pg_tokenizer`, `zhparser`）
- **進捗**: グループ C1「正式候補計上に向けた未確定事項確定入力」 **`0/3 → 3/3`**（正式収録そのものは `0/3` のまま）
- **既存公開文面正本（重複なし）**: `pgextwin/pgextwin-build-staging#1828`（`rehearsal/group-c1-release-copy-direct-input-v1`, HEAD `e280d2860dce3ea4b90c1dfcc5aa23a009a16694`）
- **安全ガード**: `draftOnly: true` / `published: false` / `merged: false` / `formallyIncluded: false` / `signed: false` / `sendUpstream: false` / `containsPrivateMaster: false`
- **公開範囲**: 公開確認済みの情報および既存 staging 候補 PR（`#1780`, `#1781`, `#1782`, `#1791`, `#1792`, `#1828`）・`pgextwin/catalog` 公開ファイルのみを使用。推測・捏造は禁止し、未確定事項は確定条件・確認先を明示して分離しています。

## 1. 全 3 件共通の確定事項（公開照合済み）

1. **`site/data/not-included.json` からの除外および非収録 30 件（4 分類）の件数変更は不要（確定）**
   - `pgextwin/catalog` `main` の `site/data/not-included.json` および `catalog PR #33`（非収録 30 件）を照合した結果、`pg_jieba`・`pg_tokenizer`・`zhparser` の 3 件はいずれも**元々未掲載**であることを確認しました。
   - したがって、正式収録時に `not-included.json` の削除や非収録 4 分類件数の再計算は発生しません（正式収録側のカタログ総件数のみ、実際に正式収録された件数分だけ加算します）。
2. **`pgextwin/catalog` 適用先スキーマ（確定）**
   - `site/data/package-meta.json`: `packages.<id>` に `hasPatches`, `officialUrl`, `packagePublishedOn`, `upstreamDateKind`, `upstreamUpdatedOn` を設定。
   - `site/data/package-limitations.json`: `packages.<id>` に `en`, `ja` の簡潔な制限文面を設定（制限がある拡張のみ）。

## 2. 各件の確定済み／未確定 対応表

### 2-1. `pg_jieba`（`staging PR #1780` / `#1792` / `#1828` 照合）

| 項目 | 区分 | 内容（確定値 または 未確定・確定条件・確認先） |
| --- | --- | --- |
| 公式リポジトリ (`officialUrl`) | **確定** | `https://github.com/jaiminpan/pg_jieba` |
| 候補ピン上流タグ／コミット | **確定（候補値）** | tag `v2.0.1` / commit `8120aaf1f7ef70c0efbcdf22f0c9884141ad8b8b` / tree `ca729479bf113976ca9636dfc66fc3006b29b3cb`（`pg_jieba.control` `default_version = '1.1.0'`） |
| 同梱サブモジュール (`cppjieba`) | **確定（候補値）** | `yanyiwu/cppjieba` v5.0.0（commit `45809955f5a345886ec3d49cbed3ec68ced70b1c`, tree `3ee1270de4391f34238f82ce1920d5dbf642cebe`） |
| 互換パッチ (`hasPatches`) | **確定** | `true`（Windows 向け 1 行パッチ `extensions/pg_jieba/patches/0001-fix-jieba_lextype-palloc-size.patch`） |
| ライセンス構成 | **確定（候補値）** | 本体 `BSD-3-Clause` ＋ `cppjieba` v5.0.0 (`MIT`) ＋ `limonp` (`MIT`) ＋ 同梱 UTF-8 辞書 (`MIT`) |
| `not-included.json` 除外・件数同期 | **確定** | **不要**（`pgextwin/catalog` `site/data/not-included.json` に元々未掲載） |
| 正式採用バージョン・`packagingRevision` | **未確定** | 確定条件: オーナーによる正式採用版と `packagingRevision`（例: `windows.1`）の最終承認 / 確認先: 正式ビルドワークフロー・オーナー承認記録 |
| 確定対応 PG メジャー範囲 | **未確定** | 候補試験は PG 15–19 success（上流 README は 9.6.3/CentOS 7 のみ明記のため PG 15–19 は候補プローブ扱い）。確定条件: 正式採用枠のオーナー承認 / 確認先: `staging PR #1780`/`#1792` 証跡・オーナー承認 |
| 辞書コーパス来歴の最終配布判断 | **未確定** | `#1792` 時点で辞書コーパス来歴判断は未変更のまま保留。確定条件: 同梱辞書の再配布可否および `THIRD-PARTY-NOTICES.md` の最終承認 / 確認先: オーナー確認・最終配布 ZIP |
| 公開日・アセット・SHA-256・署名 | **未確定** | 確定条件: 正式ビルド・署名完了 / 確認先: `pgextwin/build` 正式リリース・`registry/current.json` |

### 2-2. `pg_tokenizer`（`staging PR #1781` / `#1828` 照合）

| 項目 | 区分 | 内容（確定値 または 未確定・確定条件・確認先） |
| --- | --- | --- |
| 公式リポジトリ (`officialUrl`) | **確定** | `https://github.com/supervc-stack/pg_tokenizer.rs`（旧 `tensorchord/pg_tokenizer.rs`） |
| 候補ピン上流タグ／コミット | **確定（候補値）** | tag `0.1.1` / commit `2a3afc523353eff623b56aa8f911637476eabaf9` / tree `239a33dba4b77d432d29a61d8c8ad6dc78989fb4`（`Apache-2.0`、Rust / `pgrx =0.16.1`） |
| 互換パッチ (`hasPatches`) | **確定** | `true`（`gemma2b` / `wiki_tocken` 除外および Windows `EXEC_BACKEND` 向けパッチ 2 件） |
| PG 19 対応可否 | **確定（現状非対応）** | 上流が `pgrx =0.16.1` 固定かつ `pg19` Cargo feature 不在のため **PG 19 非対応**（候補マトリクスは PG 15–18） |
| Windows 固有制約（組み込みモデル・プリロード） | **確定** | `shared_preload_libraries = 'pg_tokenizer'` 必須。組み込みモデル `gemma2b` と `wiki_tocken` を除外し、`bert_base_uncased` と `llmlingua2` を利用可能（カスタムモデルは `tokenizer_catalog.create_huggingface_model` でローカル登録可） |
| `not-included.json` 除外・件数同期 | **確定** | **不要**（`pgextwin/catalog` `site/data/not-included.json` に元々未掲載） |
| 正式採用バージョン・`packagingRevision` | **未確定** | 確定条件: オーナーによる正式採用版と `packagingRevision` の最終承認 / 確認先: 正式ビルドワークフロー・オーナー承認記録 |
| 確定対応 PG メジャー範囲（PG 15–18 内） | **未確定** | PG 19 非対応は確定。PG 15–18 の全 4 枠を正式収録するかはオーナー承認待ち / 確認先: `staging PR #1781` 実測・オーナー承認 |
| Rust 依存クレート通知・`EXEC_BACKEND` 制約詳細 | **未確定** | 確定条件: 最終配布 ZIP の `THIRD-PARTY-NOTICES.md` および Windows バックエンド単位ロード挙動の最終確認 / 確認先: 正式ビルド成果物 |
| 公開日・アセット・SHA-256・署名 | **未確定** | 確定条件: 正式ビルド・署名完了 / 確認先: `pgextwin/build` 正式リリース・`registry/current.json` |

### 2-3. `zhparser`（`staging PR #1782` / `#1791` / `#1828` 照合）

| 項目 | 区分 | 内容（確定値 または 未確定・確定条件・確認先） |
| --- | --- | --- |
| 公式リポジトリ (`officialUrl`) | **確定** | `https://github.com/amutu/zhparser` |
| 候補ピン上流タグ／コミット | **確定（候補値）** | tag `v2.3`（2025-01-24）/ commit `dd292fd591edbcb7ebee79d3c3cdc969e9cddced` / tree `6219ed2b63cde58fea4c5ef800f72f2d8ef4bd81`（`PostgreSQL License`） |
| 同梱静的ライブラリ (`scws`) | **確定（候補値）** | `hightman/scws` tag `1.2.3` / commit `a04ef5e655213eb6b07fb57761d0eac72c281ad4` / tree `668fac3b12492fb0bfae5f432c856e4c6fa6565e`（`BSD-3-Clause`、静的リンク `libscws.lib` で追加 DLL なし、サブコンポーネント通知 PHP-3.01 / UW 含む） |
| 同梱辞書・ルールファイル | **確定** | `share/tsearch_data/dict.utf8.xdb` および `share/tsearch_data/rules.utf8.ini` |
| `not-included.json` 除外・件数同期 | **確定** | **不要**（`pgextwin/catalog` `site/data/not-included.json` に元々未掲載） |
| 正式採用バージョン・`hasPatches`・`packagingRevision` | **未確定** | 候補では `v2.3`（PG19 は `#1791` の shim 使用。上流 PG19 宣言は未タグ `master` の `2e995c4df672563992b4d7a147b8fa2d0d4cda6c`）。`v2.3`＋shim 採用か将来タグ採用かで `hasPatches` と版が確定 / 確認先: オーナー承認・正式ビルド |
| 確定対応 PG メジャー範囲 | **未確定** | 候補試験は PG 15–19 success。PG 19（shim 適用）を正式採用枠に含めるかはオーナー承認待ち / 確認先: `staging PR #1782`/`#1791`・オーナー承認 |
| SCWS サブコンポーネント通知・辞書来歴の最終確認 | **未確定** | 確定条件: PHP-3.01 / UW 通知および `dict.utf8.xdb` / `rules.utf8.ini` 来歴の最終配布承認と `THIRD-PARTY-NOTICES.md` 同梱確認 / 確認先: オーナー確認・最終配布 ZIP |
| 公開日・アセット・SHA-256・署名 | **未確定** | 確定条件: 正式ビルド・署名完了 / 確認先: `pgextwin/build` 正式リリース・`registry/current.json` |

## 3. 正式収録時にそのまま適用できる EN / JA 確定文面

### 3-1. `site/data/package-limitations.json` 反映用文面（EN / JA）

- **`pg_tokenizer`**（制限あり・そのまま適用可能）:
  - **EN**: `Requires shared_preload_libraries = 'pg_tokenizer'. Built-in gemma2b and wiki_tocken models are excluded (bert_base_uncased and llmlingua2 remain available; custom models can be registered locally via tokenizer_catalog.create_huggingface_model). PostgreSQL 19 is currently unsupported due to the upstream pgrx =0.16.1 pin.`
  - **JA**: `shared_preload_libraries = 'pg_tokenizer' の設定が必要です。組み込みモデルのうち gemma2b と wiki_tocken は除外しています（bert_base_uncased と llmlingua2 は利用可能、カスタムモデルは tokenizer_catalog.create_huggingface_model でローカル登録可）。上流の pgrx =0.16.1 固定により PostgreSQL 19 は現状非対応です。`
- **`pg_jieba` / `zhparser`**:
  - 現時点で機能削減に該当する Windows 固有制限は確認されていないため、`package-limitations.json` への新規エントリ追加は不要（正式ビルド時に制限が判明した場合のみ追記）。

### 3-2. ライセンス・同梱物注記文面（EN / JA、`THIRD-PARTY-NOTICES.md` / カタログ補足用）

- **`pg_jieba`**:
  - **EN**: `Licensed under BSD-3-Clause (jaiminpan/pg_jieba). Bundles cppjieba (v5.0.0, MIT), limonp (MIT), and standard UTF-8 dictionary files (MIT) under share/tsearch_data/, with a minimal Windows compatibility patch.`
  - **JA**: `BSD-3-Clause（jaiminpan/pg_jieba）で提供されます。cppjieba（v5.0.0、MIT）、limonp（MIT）、および標準 UTF-8 辞書ファイル（MIT）を share/tsearch_data/ に同梱し、Windows 向け最小互換パッチを適用しています。`
- **`pg_tokenizer`**:
  - **EN**: `Licensed under Apache-2.0 (supervc-stack/pg_tokenizer.rs, built with pgrx 0.16.1). Windows packaging applies patches to exclude the built-in gemma2b and wiki_tocken models and support Windows EXEC_BACKEND; see bundled THIRD-PARTY-NOTICES.md for Rust crate licenses.`
  - **JA**: `Apache-2.0（supervc-stack/pg_tokenizer.rs、pgrx 0.16.1 でビルド）で提供されます。Windows 向けパッケージでは組み込みモデル gemma2b・wiki_tocken の除外および Windows EXEC_BACKEND 対応パッチを適用しています。Rust 依存クレートのライセンスは同梱の THIRD-PARTY-NOTICES.md を参照してください。`
- **`zhparser`**:
  - **EN**: `Licensed under the PostgreSQL License (amutu/zhparser). Statically links SCWS 1.2.3 (hightman/scws, BSD-3-Clause; includes PHP-3.01 / UW subcomponent notices) with no extra runtime DLL, and bundles dict.utf8.xdb and rules.utf8.ini under share/tsearch_data/.`
  - **JA**: `PostgreSQL License（amutu/zhparser）で提供されます。SCWS 1.2.3（hightman/scws、BSD-3-Clause、PHP-3.01 / UW サブコンポーネント通知を含む）を静的リンクしているため追加の実行時 DLL は不要です。辞書 dict.utf8.xdb とルール rules.utf8.ini を share/tsearch_data/ に同梱します。`

### 3-3. `not-included.json` 除外・件数同期の説明文（EN / JA、PR 説明・運用記録用）

- **EN**: `None of pg_jieba, pg_tokenizer, or zhparser is listed in site/data/not-included.json. No removal from the 30-item 4-category non-included list is required; only the formally included catalog count increases by the number of C1 extensions promoted.`
- **JA**: `pg_jieba・pg_tokenizer・zhparser の 3 拡張機能はいずれも site/data/not-included.json に元々未掲載であるため、非収録 30 件（4 分類）からの除外および非収録件数の変更は不要です。正式収録された件数分のみ、カタログ収録総数を更新します。`

## 4. 適用先ファイルと差し替え手順（`pgextwin/catalog`）

オーナー承認および正式ビルド・署名完了後、`pgextwin/catalog` に対して以下の順序で反映する。

1. **`registry/current.json`（および署名済みカタログフィード）**:
   - 正式ビルド・署名で生成された 3 拡張の確定バージョン・対応 PG メジャー枠・ダウンロード URL・SHA-256・install grant を登録。
2. **`site/data/package-meta.json`**:
   - 各拡張の `officialUrl`（確定値）、`hasPatches`（`pg_jieba: true`, `pg_tokenizer: true`, `zhparser: [要確認]`）、`upstreamDateKind`、`upstreamUpdatedOn`、`packagePublishedOn`（実公開日）を追加。
3. **`site/data/package-limitations.json`**:
   - `packages.pg_tokenizer` に第 3-1 節の EN / JA 文面を追加。
4. **公開文面（`staging PR #1828`）の `[要確認・真正値へ差し替え: ...]` を置換**:
   - 確定した採用版・PG メジャー範囲・公開日を `#1828` の EN/JA 紹介文・告知短文へ差し替え。
5. **Website 再生成と検証**:
   ```bash
   python3 tools/site/build_site.py
   python3 tools/site/build_site.py --check
   python3 -m unittest discover -s tools/site -p 'test_*.py' -v
   ```

## 5. 公開直前チェックリスト

- [ ] 3 拡張それぞれの正式採用バージョン・上流タグ／コミット SHA・`packagingRevision` がオーナー承認済みであること
- [ ] `pg_jieba`・`zhparser` の確定対応 PG メジャー範囲（PG 15–19 のうち正式採用枠）および `pg_tokenizer` の確定枠（PG 15–18、PG 19 非対応）が確定していること
- [ ] `pg_jieba` の辞書コーパス来歴および `zhparser` の SCWS（PHP-3.01 / UW）・辞書来歴、`pg_tokenizer` の Rust クレート通知が最終 ZIP の `LICENSE` / `THIRD-PARTY-NOTICES.md` と一致していること
- [ ] `site/data/package-meta.json` の日付・`hasPatches`・`officialUrl` および `site/data/package-limitations.json`（`pg_tokenizer`）が実態と一致していること
- [ ] `site/data/not-included.json` に 3 拡張が未掲載のままであること（誤削除・件数不整合なし）を確認したこと
- [ ] `python3 tools/site/build_site.py --check` および `tools/site` 全単体テストが PASS していること
- [ ] オーナーの最終承認完了まで、正式収録・公開・署名・マージ・上流送信を行わないこと
