# 上流連絡 ready 24 件 承認後即送信 実行台帳（選択肢 A 実行用・実送信未実施）

- **進捗位置づけ**: 上流 ready 24 即送信入力 `1/1 件`（上流承認 `0/79 件`・実送信 `0/79 件` 維持）
- **想定シナリオ**: オーナーが「**選択肢 A（推奨：ready 24 件のみ承認）**」を選んだ直後に、Muse がそのまま上から順に実行するための単一台帳です。
- **参照正本**: 最終英文 = staging PR `#1722`（`28070c64ca8513de1f577f808271da1c3a73b641`、1 文字も改変せずそのまま収録）、承認統合 = PR `#1728`（`3c5cf1d3`）、オーナー提示 1 枚物 = PR `#1733`（`ef57efcf`）
- **厳守事項**: 実際の上流送信・投稿・公開・マージ・署名・設定変更は一切行っていません。

---

## 1. 全体件数と本台帳の対象範囲（合計 79 件）

| 区分 | 件数 | 本台帳（選択肢 A）での扱い |
| --- | ---: | --- |
| **ready（貢献・報告型）** | **24 件** | **本台帳の実行対象（送信順 `#01`〜`#24`）** |
| defer（貢献・報告型） | 1 件 | 対象外（件数のみ計上） |
| watch（許可取得型） | 6 件 | 対象外（件数のみ計上） |
| 保留（hold） | 48 件 | 対象外（件数のみ計上・対象名および内容は非公開） |
| **合計** | **79 件** | **承認 `0/79 件`・実送信 `0/79 件`（オーナー承認待ち）** |

---

## 2. 送信順序・バッチ間隔・返信監視・停止条件

### バッチ構成と送信間隔
1. **Batch 1 — パイロット送信（`#01`〜`#03`・計 3 件）**: GitHub Discussions 2 件（`okbob/plpgsql_check`・`pramsey/pgsql-http`）＋代表 GitHub Issue 1 件（`2ndQuadrant/pglogical`）を **3〜5 分以上**の間隔で 1 件ずつ送信。3 件完了後に小休止し、表示崩れ・Bot 誤検知・エラーが無いことを確認してから Batch 2 へ進む。
2. **Batch 2 — GitHub Issues 残件（`#04`〜`#23`・計 20 件）**: 各送信直前に未アーカイブ・Issues 有効・重複スレッド無しを確認し、**3〜5 分以上**の間隔で 1 件ずつ送信する。
3. **Batch 3 — GitLab Work Items（`#24`・計 1 件）**: `dalibo/postgresql_anonymizer` へ送信し、全 24 件完了とする。

### 返信監視ルール
- 送信後 **24 時間**・**72 時間**の節目で各スレッドの返信・リアクションを確認する。
- 上流メンテナから掲載辞退・削除要望・表記修正依頼があった場合は議論せず速やかに尊重し、オーナーへ報告する。
- 技術的な質問を受けた場合は事実に基づき丁寧に回答案を作成し、オーナー確認のうえ返信する。

### 即停止条件（1 件でも該当したら後続送信を直ちに停止しオーナーへ報告）
- HTTP `403` / `429` などのレート制限を検知した場合
- Bot 判定・スパム判定・アカウント警告の兆候を検知した場合
- 上流メンテナから掲載拒否・苦情・不快感の表明を受けた場合
- 対象リポジトリのアーカイブ化・チャネル無効化などの状態変化を検知した場合（当該件をスキップし、異常が続く場合は全体停止）

---

## 3. ready 24 件 送信順序一覧（実行チェック表）

| 順 | バッチ | ID | 対象プロジェクト（拡張） | チャネル | 投稿先 URL | 状態 |
| ---: | --- | --- | --- | --- | --- | --- |
| 01 | batch_1_pilot | `CONTRIBUTION-12` | okbob/plpgsql_check (`plpgsql_check` 2.12.1) | GitHub Discussions | https://github.com/okbob/plpgsql_check/discussions | [ ] 未送信 |
| 02 | batch_1_pilot | `CONTRIBUTION-22` | pramsey/pgsql-http (`http` 1.7.2) | GitHub Discussions | https://github.com/pramsey/pgsql-http/discussions | [ ] 未送信 |
| 03 | batch_1_pilot | `CONTRIBUTION-01` | 2ndQuadrant/pglogical (`pglogical` 2.4.8) | GitHub Issues | https://github.com/2ndQuadrant/pglogical/issues | [ ] 未送信 |
| 04 | batch_2_github_issues | `CONTRIBUTION-02` | alitrack/duckdb_fdw (`duckdb_fdw` 2.0.2) | GitHub Issues | https://github.com/alitrack/duckdb_fdw/issues | [ ] 未送信 |
| 05 | batch_2_github_issues | `CONTRIBUTION-03` | aws/pg_tle (`pg_tle` 1.5.3) | GitHub Issues | https://github.com/aws/pg_tle/issues | [ ] 未送信 |
| 06 | batch_2_github_issues | `CONTRIBUTION-05` | ChenHuajun/pg_roaringbitmap (`roaringbitmap` 1.3.0) | GitHub Issues | https://github.com/ChenHuajun/pg_roaringbitmap/issues | [ ] 未送信 |
| 07 | batch_2_github_issues | `CONTRIBUTION-06` | CrunchyData/pg_incremental (`pg_incremental` 1.6.1) | GitHub Issues | https://github.com/CrunchyData/pg_incremental/issues | [ ] 未送信 |
| 08 | batch_2_github_issues | `CONTRIBUTION-07` | cybertec-postgresql/pg_show_plans (`pg_show_plans` 2.1.8) | GitHub Issues | https://github.com/cybertec-postgresql/pg_show_plans/issues | [ ] 未送信 |
| 09 | batch_2_github_issues | `CONTRIBUTION-08` | cybertec-postgresql/pg_squeeze (`pg_squeeze` 1.9.6) | GitHub Issues | https://github.com/cybertec-postgresql/pg_squeeze/issues | [ ] 未送信 |
| 10 | batch_2_github_issues | `CONTRIBUTION-09` | EnterpriseDB/pg_failover_slots (`pg_failover_slots` 1.2.1) | GitHub Issues | https://github.com/EnterpriseDB/pg_failover_slots/issues | [ ] 未送信 |
| 11 | batch_2_github_issues | `CONTRIBUTION-10` | EnterpriseDB/system_stats (`system_stats` 4.1) | GitHub Issues | https://github.com/EnterpriseDB/system_stats/issues | [ ] 未送信 |
| 12 | batch_2_github_issues | `CONTRIBUTION-11` | HexaCluster/credcheck (`credcheck` 6.0) | GitHub Issues | https://github.com/HexaCluster/credcheck/issues | [ ] 未送信 |
| 13 | batch_2_github_issues | `CONTRIBUTION-13` | ossc-db/pg_store_plans (`pg_store_plans` 1.10) | GitHub Issues | https://github.com/ossc-db/pg_store_plans/issues | [ ] 未送信 |
| 14 | batch_2_github_issues | `CONTRIBUTION-14` | percona/pg_stat_monitor (`pg_stat_monitor` 2.4.1) | GitHub Issues | https://github.com/percona/pg_stat_monitor/issues | [ ] 未送信 |
| 15 | batch_2_github_issues | `CONTRIBUTION-15` | petere/pguint (`pguint` 1.20260630) | GitHub Issues | https://github.com/petere/pguint/issues | [ ] 未送信 |
| 16 | batch_2_github_issues | `CONTRIBUTION-16` | pgaudit/set_user (`set_user` 4.3.0) | GitHub Issues | https://github.com/pgaudit/set_user/issues | [ ] 未送信 |
| 17 | batch_2_github_issues | `CONTRIBUTION-17` | pgq/pgq (`pgq` 3.5.3) | GitHub Issues | https://github.com/pgq/pgq/issues | [ ] 未送信 |
| 18 | batch_2_github_issues | `CONTRIBUTION-18` | postgrespro/pg_variables (`pg_variables` 1.2.1) | GitHub Issues | https://github.com/postgrespro/pg_variables/issues | [ ] 未送信 |
| 19 | batch_2_github_issues | `CONTRIBUTION-19` | postgrespro/rum (`rum` 1.3.15) | GitHub Issues | https://github.com/postgrespro/rum/issues | [ ] 未送信 |
| 20 | batch_2_github_issues | `CONTRIBUTION-20` | powa-team/pg_qualstats (`pg_qualstats` 2.1.4) | GitHub Issues | https://github.com/powa-team/pg_qualstats/issues | [ ] 未送信 |
| 21 | batch_2_github_issues | `CONTRIBUTION-21` | powa-team/powa-archivist (`powa` 5.3.0) | GitHub Issues | https://github.com/powa-team/powa-archivist/issues | [ ] 未送信 |
| 22 | batch_2_github_issues | `CONTRIBUTION-23` | reorg/pg_repack (`pg_repack` 1.5.3) | GitHub Issues | https://github.com/reorg/pg_repack/issues | [ ] 未送信 |
| 23 | batch_2_github_issues | `CONTRIBUTION-24` | RhodiumToad/ip4r (`ip4r` 2.4.3) | GitHub Issues | https://github.com/RhodiumToad/ip4r/issues | [ ] 未送信 |
| 24 | batch_3_gitlab | `CONTRIBUTION-25` | dalibo/postgresql_anonymizer (`anon` 3.4.0) | GitLab Work Items (Public Issue Tracker) | https://gitlab.com/dalibo/postgresql_anonymizer/-/work_items | [ ] 未送信 |

---

## 4. ready 24 件 個別実行台帳（最終英文は PR `#1722` 正本から無改変収録）

### 送信 #01 — `CONTRIBUTION-12` / okbob/plpgsql_check（`plpgsql_check` 2.12.1 / PostgreSQL 15-19）

- **バッチ**: Batch 1: パイロット送信（3 件）
- **チャネル**: GitHub Discussions
- **投稿先 URL**: https://github.com/okbob/plpgsql_check/discussions
- **対象リポジトリ**: https://github.com/okbob/plpgsql_check
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
Unofficial Windows x64 builds & compatibility notes for plpgsql_check (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello plpgsql_check maintainers,

Thank you for maintaining `okbob/plpgsql_check`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `plpgsql_check` (`2.12.1`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/okbob/plpgsql_check

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `plpgsql_check`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #02 — `CONTRIBUTION-22` / pramsey/pgsql-http（`http` 1.7.2 / PostgreSQL 15-19）

- **バッチ**: Batch 1: パイロット送信（3 件）
- **チャネル**: GitHub Discussions
- **投稿先 URL**: https://github.com/pramsey/pgsql-http/discussions
- **対象リポジトリ**: https://github.com/pramsey/pgsql-http
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
Unofficial Windows x64 builds & compatibility notes for pgsql-http / http (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello pgsql-http maintainers,

Thank you for maintaining `pramsey/pgsql-http`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `http` (`pramsey/pgsql-http`) (`1.7.2`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/pramsey/pgsql-http

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `http` (`pramsey/pgsql-http`), please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #03 — `CONTRIBUTION-01` / 2ndQuadrant/pglogical（`pglogical` 2.4.8 / PostgreSQL 15-19）

- **バッチ**: Batch 1: パイロット送信（3 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/2ndQuadrant/pglogical/issues
- **対象リポジトリ**: https://github.com/2ndQuadrant/pglogical
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 送信後に小休止し、パイロット 3 件の表示・反応・エラー有無を確認してから Batch 2 へ進む
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pglogical (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello pglogical maintainers,

Thank you for maintaining `2ndQuadrant/pglogical`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pglogical` (`2.4.8`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/2ndQuadrant/pglogical

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pglogical`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #04 — `CONTRIBUTION-02` / alitrack/duckdb_fdw（`duckdb_fdw` 2.0.2 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/alitrack/duckdb_fdw/issues
- **対象リポジトリ**: https://github.com/alitrack/duckdb_fdw
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for duckdb_fdw (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello duckdb_fdw maintainers,

Thank you for maintaining `alitrack/duckdb_fdw`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `duckdb_fdw` (`2.0.2`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/alitrack/duckdb_fdw

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `duckdb_fdw`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #05 — `CONTRIBUTION-03` / aws/pg_tle（`pg_tle` 1.5.3 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/aws/pg_tle/issues
- **対象リポジトリ**: https://github.com/aws/pg_tle
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_tle (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello pg_tle maintainers,

Thank you for maintaining `aws/pg_tle`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pg_tle` (`1.5.3`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/aws/pg_tle

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pg_tle`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #06 — `CONTRIBUTION-05` / ChenHuajun/pg_roaringbitmap（`roaringbitmap` 1.3.0 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/ChenHuajun/pg_roaringbitmap/issues
- **対象リポジトリ**: https://github.com/ChenHuajun/pg_roaringbitmap
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_roaringbitmap / roaringbitmap (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello pg_roaringbitmap maintainers,

Thank you for maintaining `ChenHuajun/pg_roaringbitmap`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `roaringbitmap` (`ChenHuajun/pg_roaringbitmap`) (`1.3.0`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/ChenHuajun/pg_roaringbitmap

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `roaringbitmap` (`ChenHuajun/pg_roaringbitmap`), please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #07 — `CONTRIBUTION-06` / CrunchyData/pg_incremental（`pg_incremental` 1.6.1 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/CrunchyData/pg_incremental/issues
- **対象リポジトリ**: https://github.com/CrunchyData/pg_incremental
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_incremental (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello pg_incremental maintainers,

Thank you for maintaining `CrunchyData/pg_incremental`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pg_incremental` (`1.6.1`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/CrunchyData/pg_incremental

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pg_incremental`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #08 — `CONTRIBUTION-07` / cybertec-postgresql/pg_show_plans（`pg_show_plans` 2.1.8 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/cybertec-postgresql/pg_show_plans/issues
- **対象リポジトリ**: https://github.com/cybertec-postgresql/pg_show_plans
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_show_plans (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello pg_show_plans maintainers,

Thank you for maintaining `cybertec-postgresql/pg_show_plans`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pg_show_plans` (`2.1.8`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/cybertec-postgresql/pg_show_plans

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pg_show_plans`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #09 — `CONTRIBUTION-08` / cybertec-postgresql/pg_squeeze（`pg_squeeze` 1.9.6 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/cybertec-postgresql/pg_squeeze/issues
- **対象リポジトリ**: https://github.com/cybertec-postgresql/pg_squeeze
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_squeeze (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello pg_squeeze maintainers,

Thank you for maintaining `cybertec-postgresql/pg_squeeze`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pg_squeeze` (`1.9.6`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/cybertec-postgresql/pg_squeeze

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pg_squeeze`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #10 — `CONTRIBUTION-09` / EnterpriseDB/pg_failover_slots（`pg_failover_slots` 1.2.1 / PostgreSQL 15-18）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/EnterpriseDB/pg_failover_slots/issues
- **対象リポジトリ**: https://github.com/EnterpriseDB/pg_failover_slots
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_failover_slots (PostgreSQL 15-18)
```

#### 本文（最終英文・無改変）

```markdown
Hello pg_failover_slots maintainers,

Thank you for maintaining `EnterpriseDB/pg_failover_slots`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pg_failover_slots` (`1.2.1`, PostgreSQL 15-18) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/EnterpriseDB/pg_failover_slots

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pg_failover_slots`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #11 — `CONTRIBUTION-10` / EnterpriseDB/system_stats（`system_stats` 4.1 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/EnterpriseDB/system_stats/issues
- **対象リポジトリ**: https://github.com/EnterpriseDB/system_stats
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for system_stats (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello system_stats maintainers,

Thank you for maintaining `EnterpriseDB/system_stats`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `system_stats` (`4.1`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/EnterpriseDB/system_stats

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `system_stats`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #12 — `CONTRIBUTION-11` / HexaCluster/credcheck（`credcheck` 6.0 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/HexaCluster/credcheck/issues
- **対象リポジトリ**: https://github.com/HexaCluster/credcheck
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for credcheck (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello credcheck maintainers,

Thank you for maintaining `HexaCluster/credcheck`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `credcheck` (`6.0`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/HexaCluster/credcheck

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `credcheck`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #13 — `CONTRIBUTION-13` / ossc-db/pg_store_plans（`pg_store_plans` 1.10 / PostgreSQL 15-18）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/ossc-db/pg_store_plans/issues
- **対象リポジトリ**: https://github.com/ossc-db/pg_store_plans
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_store_plans (PostgreSQL 15-18)
```

#### 本文（最終英文・無改変）

```markdown
Hello pg_store_plans maintainers,

Thank you for maintaining `ossc-db/pg_store_plans`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pg_store_plans` (`1.10`, PostgreSQL 15-18) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/ossc-db/pg_store_plans

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pg_store_plans`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #14 — `CONTRIBUTION-14` / percona/pg_stat_monitor（`pg_stat_monitor` 2.4.1 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/percona/pg_stat_monitor/issues
- **対象リポジトリ**: https://github.com/percona/pg_stat_monitor
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_stat_monitor (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello pg_stat_monitor maintainers,

Thank you for maintaining `percona/pg_stat_monitor`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pg_stat_monitor` (`2.4.1`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/percona/pg_stat_monitor

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pg_stat_monitor`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #15 — `CONTRIBUTION-15` / petere/pguint（`pguint` 1.20260630 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/petere/pguint/issues
- **対象リポジトリ**: https://github.com/petere/pguint
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pguint (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello pguint maintainers,

Thank you for maintaining `petere/pguint`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pguint` (`1.20260630`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/petere/pguint

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pguint`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #16 — `CONTRIBUTION-16` / pgaudit/set_user（`set_user` 4.3.0 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/pgaudit/set_user/issues
- **対象リポジトリ**: https://github.com/pgaudit/set_user
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for set_user (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello set_user maintainers,

Thank you for maintaining `pgaudit/set_user`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `set_user` (`4.3.0`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/pgaudit/set_user

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `set_user`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #17 — `CONTRIBUTION-17` / pgq/pgq（`pgq` 3.5.3 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/pgq/pgq/issues
- **対象リポジトリ**: https://github.com/pgq/pgq
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pgq (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello pgq maintainers,

Thank you for maintaining `pgq/pgq`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pgq` (`3.5.3`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/pgq/pgq

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pgq`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #18 — `CONTRIBUTION-18` / postgrespro/pg_variables（`pg_variables` 1.2.1 / PostgreSQL 15-18）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/postgrespro/pg_variables/issues
- **対象リポジトリ**: https://github.com/postgrespro/pg_variables
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_variables (PostgreSQL 15-18)
```

#### 本文（最終英文・無改変）

```markdown
Hello pg_variables maintainers,

Thank you for maintaining `postgrespro/pg_variables`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pg_variables` (`1.2.1`, PostgreSQL 15-18) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/postgrespro/pg_variables

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pg_variables`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #19 — `CONTRIBUTION-19` / postgrespro/rum（`rum` 1.3.15 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/postgrespro/rum/issues
- **対象リポジトリ**: https://github.com/postgrespro/rum
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for rum (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello rum maintainers,

Thank you for maintaining `postgrespro/rum`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `rum` (`1.3.15`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/postgrespro/rum

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `rum`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #20 — `CONTRIBUTION-20` / powa-team/pg_qualstats（`pg_qualstats` 2.1.4 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/powa-team/pg_qualstats/issues
- **対象リポジトリ**: https://github.com/powa-team/pg_qualstats
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_qualstats (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello pg_qualstats maintainers,

Thank you for maintaining `powa-team/pg_qualstats`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pg_qualstats` (`2.1.4`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/powa-team/pg_qualstats

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pg_qualstats`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #21 — `CONTRIBUTION-21` / powa-team/powa-archivist（`powa` 5.3.0 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/powa-team/powa-archivist/issues
- **対象リポジトリ**: https://github.com/powa-team/powa-archivist
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for powa-archivist / powa (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello powa-archivist maintainers,

Thank you for maintaining `powa-team/powa-archivist`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `powa` (`powa-team/powa-archivist`) (`5.3.0`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/powa-team/powa-archivist

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `powa` (`powa-team/powa-archivist`), please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #22 — `CONTRIBUTION-23` / reorg/pg_repack（`pg_repack` 1.5.3 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/reorg/pg_repack/issues
- **対象リポジトリ**: https://github.com/reorg/pg_repack
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_repack (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello pg_repack maintainers,

Thank you for maintaining `reorg/pg_repack`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pg_repack` (`1.5.3`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/reorg/pg_repack

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pg_repack`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #23 — `CONTRIBUTION-24` / RhodiumToad/ip4r（`ip4r` 2.4.3 / PostgreSQL 15-19）

- **バッチ**: Batch 2: GitHub Issues 残件（20 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/RhodiumToad/ip4r/issues
- **対象リポジトリ**: https://github.com/RhodiumToad/ip4r
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 次件送信まで 3〜5 分以上待機
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for ip4r (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello ip4r maintainers,

Thank you for maintaining `RhodiumToad/ip4r`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `ip4r` (`2.4.3`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/RhodiumToad/ip4r

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `ip4r`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 送信 #24 — `CONTRIBUTION-25` / dalibo/postgresql_anonymizer（`anon` 3.4.0 / PostgreSQL 15-19）

- **バッチ**: Batch 3: GitLab Work Items（1 件）
- **チャネル**: GitLab Work Items (Public Issue Tracker)
- **投稿先 URL**: https://gitlab.com/dalibo/postgresql_anonymizer/-/work_items
- **対象リポジトリ**: https://gitlab.com/dalibo/postgresql_anonymizer
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 全 24 件完了。返信監視フェーズへ移行
- **実行記録**: `- [ ]` 送信完了（投稿 URL・JST 時刻を記録）

#### 件名（最終英文・無改変）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for postgresql_anonymizer / anon (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変）

```markdown
Hello PostgreSQL Anonymizer maintainers,

Thank you for maintaining `dalibo/postgresql_anonymizer`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `anon` (`dalibo/postgresql_anonymizer`) (`3.4.0`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://gitlab.com/dalibo/postgresql_anonymizer

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `anon` (`dalibo/postgresql_anonymizer`), please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```
