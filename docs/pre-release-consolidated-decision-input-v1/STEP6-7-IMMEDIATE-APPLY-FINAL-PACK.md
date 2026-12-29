# 第6・7手（非収録ページ分類・対応中一覧公開）即適用最終確認パック

- **作成・照合日時**: `2026-12-29 12:41 JST`
- **対象ドラフトPR**: `pgextwin/pgextwin-build-staging#1889`（branch `rehearsal/pre-release-consolidated-decision-input-v1`、`#1889` 既存最終証拠整合 HEAD `53a9176b2cff5a393687d68ced431d0f13c3bd58` からの非重複追加）
- **進捗**: **内部「第6・7手 即適用最終確認」 `0/1 → 1/1`**（実際の公開・Website反映・マージ・正式収録・署名・上流送信・`workflow_dispatch` は未実施）
- **親分子（すべて不変）**: `pg_statsinfo` 移植 `0/1`・グループC1候補 `0/3`・グループB候補 `14/26`・グループA正式収録 `0/3`・`odbc_fdw` 正式収録更新 `0/1`・**非収録ページ分類 `0/1`**・**対応中一覧公開・Website反映 `0/1`**・上流連絡 承認 `24/79`／実送信 `24/79`
- **`vectorscale` 計上判断の維持**: Run `52439587391`（HEAD `4c9ec1ec`）は candidate-level 達成に留まり `formalPackageReady=false` 等のため `counted_in_parent_numerator=false`（親分子未計上）を維持し、本パックでは変更しない。

## 1. 関連ドラフトPR・対象一覧と `#1889` 判断入力の照合結果

| 対象 | リポジトリ / PR | HEAD | 状態・検証結果 | `#1889` との整合 |
|---|---|---|---|---|
| 公開直前一括判断入力 | `pgextwin-build-staging#1889` | `53a9176b2cff5a393687d68ced431d0f13c3bd58` | OPEN Draft / 28/28 PASS / public-safety 0 hits | 基準入力（再整合・再集計なし） |
| 第6手公開文案直接入力 | `pgextwin-build-staging#1850` | `0d9e08cbf4e2d126a78c21e7b871da6518aa2bcd` | OPEN Draft（対応中10＋非収録30件4分類） | 矛盾 0 件（`pgagent` 再確認注記一致） |
| 紹介文119件・UI文言 | `pgextwin/catalog#32` | `cbfd729ddde26f28519a395092b076c4dea29903` | OPEN Draft / `MERGEABLE` / `validate` PASS (`52351756167`) | `#32 → #33` 競合 0 件 |
| 非収録4分類・対応中一覧 | `pgextwin/catalog#33` | `5343284d8fe2379ce7a172a24da6fd3e92e2069f` | OPEN Draft / `MERGEABLE` / `validate` PASS (`52355633942`) | 矛盾 0 件（30件 `10/7/5/8`・`inProgressIds` 10件一致） |

- **実測照合サマリー**:
  - `catalog#33` の `site/data/not-included.json`（30件：`in-progress` 10 / `planned` 7 / `ineligible-by-terms` 5 / `out-of-scope` 8）と `site/data/in-progress-candidate.json`（`sourceStatus=verified`、`inProgressIds` 10件）は集合・順序とも完全一致し、収録済みカタログ（63件）との重複は 0 件。
  - 据え置き5件（`citus` は `ineligible-by-terms`、`documentdb`/`pg_mooncake`/`pg_net`/`zombodb` は `out-of-scope`）は `#1889` D5 と整合。非収録30件外の候補（C1 3件、B3 3件、B4残り3件［`pg_graphql`/`vectorscale`/`wrappers`］、グループA `pg_stat_kcache`）は未収録のまま30件外で整合。
  - **適用時の要確認点（陳腐化防止）**: (1) `pgagent` の `in-progress → out-of-scope` 移行要否、(2) 正式収録確定分 $k$ 件の同時控除と見送り項目の旧「未検証」表現更新要否、(3) `catalog#33` PRタイトル残存注記（`authoritative 10-item mapping pending`）の公開前整理。

## 2. 第6手 非収録ページ分類 即適用分類表（全30件）

根拠が不足する項目や回答待ち項目は推測で確定せず、未確認事項として明示しています。

| 対象 | 分類 | 根拠となる証拠 | 未確認事項 | 判断者確認欄 |
|---|---|---|---|---|
| `pgagent` | 対応中 (`in-progress`) | catalog#33 承認4分類ベースライン（2026-12-28 23:14 JST）; staging#1850; reviewNotes記録あり（上流廃止方針・補助EXE3本審査） | 2026-12-29 00:11 JST 正式収録見送り確定に伴い、一括反映時に in-progress → out-of-scope へ移行するか要最終確認（移行時は 9-k/7/5/9） | `[ ] 確定 / [ ] 変更` |
| `pg_uuidv7` | 対応中 (`in-progress`) | catalog#33 承認ベースライン; #1889 D6（グループA、#1843/#1824 既存実測済、正式収録判断待ち 0/3） | 正式収録判断結果（収録確定時は非収録・対応中一覧から同時控除、見送り時は旧「未検証」表現の更新要否確認） | `[ ] 確定 / [ ] 変更` |
| `hll` | 対応中 (`in-progress`) | catalog#33 承認ベースライン; #1889 D4（グループB既完了14件内、#1829 公開文案入力済、正式収録判断待ち） | 正式収録判断結果（収録確定時は非収録・対応中一覧から同時控除、見送り時は旧「未検証」表現の更新要否確認） | `[ ] 確定 / [ ] 変更` |
| `pg_jsonschema` | 対応中 (`in-progress`) | catalog#33 承認ベースライン; #1889 D3（グループB4、#1896 Run 52438320423 PASS・#1895 HEAD 0dac7ad3 検収反映済、formalPackageReady=false） | 正式収録判断結果・formal package/恒久集約NOTICE確定（収録確定時は site/data/not-included.json 同時削除） | `[ ] 確定 / [ ] 変更` |
| `sqlite_fdw` | 対応中 (`in-progress`) | catalog#33 承認ベースライン; #1889 D4（グループB既完了14件内、#1829 公開文案入力済、正式収録判断待ち） | 正式収録判断結果（収録確定時は非収録・対応中一覧から同時控除、見送り時は旧「未検証」表現の更新要否確認） | `[ ] 確定 / [ ] 変更` |
| `icu_ext` | 対応中 (`in-progress`) | catalog#33 承認ベースライン; #1889 D4（グループB既完了14件内、#1829 公開文案入力済、正式収録判断待ち） | 正式収録判断結果（収録確定時は非収録・対応中一覧から同時控除、見送り時は旧「未検証」表現の更新要否確認） | `[ ] 確定 / [ ] 変更` |
| `pg_hashids` | 対応中 (`in-progress`) | catalog#33 承認ベースライン; #1889 D4（グループB既完了14件内、#1829 公開文案入力済、正式収録判断待ち） | 正式収録判断結果（収録確定時は非収録・対応中一覧から同時控除、見送り時は旧「未検証」表現の更新要否確認） | `[ ] 確定 / [ ] 変更` |
| `pg_statsinfo` | 対応中 (`in-progress`) | catalog#33 承認ベースライン; #1889 D1（#1858 Run 52392486265 PASS・#1879 完了、dot #1857 Catalog/CLI Windows ネイティブ実測 0/1 待ち） | dot #1857 Catalog/CLI Windows ネイティブ実測結果および正式収録判断（PG18単枠先行採否・PG19実験枠分離維持） | `[ ] 確定 / [ ] 変更` |
| `pg_similarity` | 対応中 (`in-progress`) | catalog#33 承認ベースライン; #1889 D6（グループA、#1845/#1824 既存実測済、正式収録判断待ち 0/3） | 正式収録判断結果（収録確定時は非収録・対応中一覧から同時控除、見送り時は旧説明文の更新要否確認） | `[ ] 確定 / [ ] 変更` |
| `pgsodium` | 対応中 (`in-progress`) | catalog#33 承認ベースライン; #1889 D4（グループB既完了14件内、#1829 公開文案入力済、正式収録判断待ち） | 正式収録判断結果（収録確定時は非収録・対応中一覧から同時控除、見送り時は旧「未確認」表現の更新要否確認） | `[ ] 確定 / [ ] 変更` |
| `pgroonga` | 対応予定 (`planned`) | catalog#33 not-included.json（同梱依存物のソース版・ライセンス通知紐付け未確認、次リリース上流対応待ち） | 次リリースでの上流同梱依存物ソース版・ライセンス通知紐付け結果（未確認） | `[ ] 確定 / [ ] 変更` |
| `pg_lockout` | 対応予定 (`planned`) | catalog#33 not-included.json / reviewNotes（CYBERTEC PG17公式ZIP確認済、ライセンス・通知の供給元書面回答待ち） | 供給元書面回答の内容（回答次第で ineligible-by-terms へ移行の可能性あり・未確認） | `[ ] 確定 / [ ] 変更` |
| `pg_prohibit_commands` | 対応予定 (`planned`) | catalog#33 not-included.json / reviewNotes（CYBERTEC PG17公式ZIP確認済、ライセンス・通知の供給元書面回答待ち） | 供給元書面回答の内容（回答次第で ineligible-by-terms へ移行の可能性あり・未確認） | `[ ] 確定 / [ ] 変更` |
| `semver` | 対応予定 (`planned`) | catalog#33 not-included.json（Windows/MSVC 宣言・整数境界の上流修正待ち） | 上流の Windows/MSVC 修正リリース時期・適用結果（未確認） | `[ ] 確定 / [ ] 変更` |
| `sslutils` | 対応予定 (`planned`) | catalog#33 not-included.json（ルートライセンスとCソース表記不一致のため再配布条件を権利者確認中） | 権利者からの再配布条件確認結果（未確認） | `[ ] 確定 / [ ] 変更` |
| `file_textarray_fdw` | 対応予定 (`planned`) | catalog#33 not-included.json（META.json に PostgreSQL License 記載あるが対象版ライセンス本文未確認） | 対象版のライセンス本文および上流確認結果（未確認） | `[ ] 確定 / [ ] 変更` |
| `pldotnet` | 対応予定 (`planned`) | catalog#33 not-included.json（公開RCの上流配布はLinux向けのみでWindowsパッケージ未提供と明記） | 上流 Windows パッケージ提供有無・時期（未確認） | `[ ] 確定 / [ ] 変更` |
| `edb_language_pack` | 条件により収録不可 (`ineligible-by-terms`) | catalog#33 not-included.json / reviewNotes（PG15 3.13-2 / PG16 4.12-2 確認も配布条件・通知未確認、PG17–19 Windows未確認） | 各配布物のライセンス条件・通知および PG17–19 Windows 配布有無（未確認のため条件により収録不可を維持） | `[ ] 確定 / [ ] 変更` |
| `asp_bluefin` | 条件により収録不可 (`ineligible-by-terms`) | catalog#33 not-included.json（1.7.0-1 同梱 EnterpriseDB Limited Use License 2.10 が内部非商用評価限定・再配布不可） | 特段の未確認事項なし（ライセンス条件改定がない限り区分維持） | `[ ] 確定 / [ ] 変更` |
| `timescaledb_toolkit` | 条件により収録不可 (`ineligible-by-terms`) | catalog#33 not-included.json（Timescale License が未改変単体配布と派生物を区別） | 独自Windowsビルド・変更・梱包に対する Timescale License 適用条件の確定（未確認） | `[ ] 確定 / [ ] 変更` |
| `plpgsql_sec` | 条件により収録不可 (`ineligible-by-terms`) | catalog#33 not-included.json（CYBERTEC PG15–18公式Windows ZIP実取得済、適用条件・Community PostgreSQL再配布条件未確認） | 対象バイナリの適用条件および Community PostgreSQL 向け再配布可否（未確認） | `[ ] 確定 / [ ] 変更` |
| `citus` | 条件により収録不可 (`ineligible-by-terms`) | catalog#33 not-included.json; #1889 D5（据え置き5件内、#1863/#1866 調査済、v15.0.0 AGPL-3.0） | D5 オーナー据え置き確定判断待ち（新規準備なし） | `[ ] 確定 / [ ] 変更` |
| `postgresql_minor_updates` | 対象外 (`out-of-scope`) | catalog#33 not-included.json（PostgreSQL サーバー本体・マイナー更新であり拡張機能カタログ対象外） | 特段の未確認事項なし | `[ ] 確定 / [ ] 変更` |
| `edb_commercial_tools` | 対象外 (`out-of-scope`) | catalog#33 not-included.json（PEM・Migration Toolkit 等は拡張機能ではなく登録・アクセス手続きを要する商用ツール） | 特段の未確認事項なし | `[ ] 確定 / [ ] 変更` |
| `periods` | 対象外 (`out-of-scope`) | catalog#33 not-included.json（v1.2.3 は PG18 Linux 検証記載のみ、Windows動作・btree_gist依存・PG19対応未検証） | Windows 動作・btree_gist 依存・PG19 対応の実測（未確認のため対象外維持） | `[ ] 確定 / [ ] 変更` |
| `documentdb` | 対象外 (`out-of-scope`) | catalog#33 not-included.json; #1889 D5（据え置き5件内、#1863/#1866 調査済、v1.3-0 MSVC非対象） | D5 オーナー据え置き確定判断待ち（新規準備なし） | `[ ] 確定 / [ ] 変更` |
| `pg_mooncake` | 対象外 (`out-of-scope`) | catalog#33 not-included.json / reviewNotes; #1889 D5（据え置き5件内、#1861/#1866、Windows連携原本・ABI未確認で着手不可確定） | D5 オーナー据え置き確定判断待ち（新規準備なし・pg_mooncake 据え置き判断 0/1） | `[ ] 確定 / [ ] 変更` |
| `vectors` | 対象外 (`out-of-scope`) | catalog#33 not-included.json（v0.4.0 は Windows ネイティブ非対応、Linux/macOS/FreeBSD 限定） | 特段の未確認事項なし | `[ ] 確定 / [ ] 変更` |
| `pg_net` | 対象外 (`out-of-scope`) | catalog#33 not-included.json; #1889 D5（据え置き5件内、#1863/#1866 調査済、v0.20.5 Linux epoll 依存） | D5 オーナー据え置き確定判断待ち（新規準備なし） | `[ ] 確定 / [ ] 変更` |
| `zombodb` | 対象外 (`out-of-scope`) | catalog#33 not-included.json; #1889 D5（据え置き5件内、#1862/#1866 調査済、上流アーカイブ済・PG12–15のみ） | D5 オーナー据え置き確定判断待ち（新規準備なし・zombodb 据え置き判断 0/1） | `[ ] 確定 / [ ] 変更` |

- **非収録30件外の境界確認**: C1 3件（`pg_jieba`, `pg_tokenizer`, `zhparser`）・B3 3件（`pg_parquet`, `parquet_fdw`, `parquet_s3_fdw`）・B4残り3件（`pg_graphql`, `vectorscale`, `wrappers`）・グループA `pg_stat_kcache` は現在30件外（`odbc_fdw` は収録済み63件内）。オーナーの明示指示がない限り非収録30件へ自動追加しない。

## 3. 第7手 対応中一覧公開・Website反映 即適用最終確認チェックリスト

本チェックリストは公開直前の即適用用確認手順であり、実際の公開・Website反映は行っていません。

### (1) 掲載可否の判定条件
- [ ] オーナー正式収録一括判断（#1889 D1〜D7）が完了し、今回収録確定した k 件が確定していること。
- [ ] site/data/not-included.json（category='in-progress'）と site/data/in-progress-candidate.json（inProgressIds, sourceStatus='verified'）の集合・順序・件数が完全一致していること。
- [ ] 収録済みカタログ（central-preview.json 63件＋今回新規収録確定 k 件）と非収録・対応中一覧の重複が 0 件であること。
- [ ] pgagent（2026-12-29 00:11 JST 見送り確定）の分類（in-progress → out-of-scope 移行有無）がオーナー確認済みであること。
- [ ] 対応中として残る各項目について、今回判断後の実態と矛盾する旧説明文（未検証表記等）が残っていないこと。

### (2) 除外条件
- [ ] 今回バッチで正式収録が確定した拡張機能（対応中一覧および not-included.json から同時控除する）。
- [ ] 既に central-preview.json に収録済みの拡張機能（例: odbc_fdw）。
- [ ] 正式収録見送り確定済みで対象外または条件により収録不可へ移すべき項目（pgagent 等、および据え置き5件 citus/documentdb/pg_mooncake/pg_net/zombodb）。
- [ ] 根拠となる一次証拠や承認記録が存在せず推測でのみ分類された項目（未確認のまま公開一覧へ混入させない）。
- [ ] 非収録30件外の候補（C1 3件、B3 3件、B4残り3件［pg_graphql/vectorscale/wrappers］、グループA pg_stat_kcache）について、オーナーの明示指示なく自動追加しない。

### (3) 公開安全性確認
- [ ] 秘密情報・トークン・秘密鍵・個人メモ・内部パス・未確定プレースホルダ・文字化けが 0 件であること。
- [ ] 未公開の私的やり取り・許可待ちの詳細・内部識別子や作業者向け注記が公開HTML/JSONへ露出していないこと。
- [ ] in-progress-candidate.json の sourceStatus が 'verified' であり、フォールバック文言（missingHeading / missingSource）が生成HTMLへ出力されないこと。
- [ ] catalog#33 の PR タイトル残存注記（authoritative 10-item mapping pending）を公開マージ前に実態に合わせて整理すること。

### (4) 反映手順（公開承認後に実施）
- [ ] 1. オーナー正式収録判断（#1889 D1〜D7）および第6手分類表（全30件・pgagent含む）の確定結果を固定する。
- [ ] 2. pgextwin/catalog#32（紹介文119件・カテゴリ・UI文言）を先に適用（マージ）し、続けて #33（非収録4分類・対応中一覧）を適用する（main → #32 → #33 競合0確認済）。
- [ ] 3. 正式収録確定した k 件を site/data/not-included.json と site/data/in-progress-candidate.json から同時控除し、pgagent の最終分類および見送り項目の説明文を更新する。
- [ ] 4. python3 tools/site/render_in_progress_candidate.py を実行して EN/JA 対応中一覧を生成する。
- [ ] 5. catalog リポジトリの全検証（test_contract.py / test_inventory_consistency.py / test_materialize_current_registry.py / test_build_registry_candidate.py / test_optional_parity_candidate.py / build_site.py --check / test_catalog_summaries_v2.py / test_in_progress_candidate.py / test_not_included_classification.py）が全件 PASS することを確認する。
- [ ] 6. オーナーの最終公開承認を得てから Website 反映・公開を実施する（本パック作成時点では未実施）。

### (5) 差し戻し条件
- [ ] 収録済みカタログと非収録・対応中一覧に 1 件でも重複が発生した場合。
- [ ] not-included.json（in-progress）と in-progress-candidate.json（inProgressIds）の件数・ID集合が不一致、または missingSource フォールバック文言が公開HTMLに出力された場合。
- [ ] build_site.py --check または validate.yml 相当テストのいずれかが 1 件でも FAIL した場合。
- [ ] 公開安全性チェックで禁止語・内部情報・文字化け・意図しない非公開記述が検出された場合。
- [ ] 正式収録判断と異なる分類（例: 収録確定済みの残存、pgagent 等の誤分類）が公開差分に混入した場合。
