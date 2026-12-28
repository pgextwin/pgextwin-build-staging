# 上流連絡 ready 24 件 パイロット送信台帳（オーナー決定 2026-12-28 20:41 JST 反映・実送信未実施）

- **進捗位置づけ**: `ready24パイロット送信入力 1/1 件`（実送信 `0/24 件`・上流承認 `0/79 件` 維持）
- **オーナー決定（2026-12-28 20:41 JST）**:
  1. まず **パイロット 3 件** を送信して反応を確認し、問題なければ **翌日に残り 20 件** を送信する中間案を採用。
  2. **`percona/pg_stat_monitor`（`CONTRIBUTION-14`）1 件** は宛先選択が未確定のため、確定まで送らない（本台帳では**保留**として明示）。
- **参照正本**: 最終英文 = staging PR `#1722`（`28070c64ca8513de1f577f808271da1c3a73b641`、1 文字も改変せず無改変収録）、前版台帳 = PR `#1736`（`abbdfb61`）。
- **厳守事項**: 実送信・投稿・公開・マージ・署名・設定変更は一切行っていません。

---

## 1. 件数内訳（全体 79 件 / ready 24 件）

| 区分 | 件数 | 本台帳での扱い |
| --- | ---: | --- |
| **Day 1: パイロット送信（ready）** | **3 件** | 優先送信（送信順 `#01`〜`#03`） |
| **Day 2: 翌日送信（ready）** | **20 件** | パイロット反応確認後、問題なければ翌日送信（送信順 `#04`〜`#23`：GitHub Issues 19 件＋GitLab 1 件） |
| **保留: 宛先未確定（ready 内）** | **1 件** | **`percona/pg_stat_monitor`（`CONTRIBUTION-14`）— 宛先確定まで送信しない** |
| *ready 小計* | *24 件* | `3 + 20 + 1 = 24 件` |
| defer（対象外） | 1 件 | 対象外（件数のみ計上） |
| watch（対象外） | 6 件 | 対象外（件数のみ計上） |
| hold 48（対象外） | 48 件 | 対象外（件数のみ計上・対象名および内容は非公開） |
| **合計** | **79 件** | **実送信 `0/79 件`** |

---

## 2. パイロット 3 件の選定結果と選定理由

> **注記（既存スレッド返信型の有無）**: `ready 24 件` の内訳は「新規 GitHub Discussions 2 件・新規 GitHub Issues 21 件（うち `pg_stat_monitor` 1 件は保留）・新規 GitLab Work Items 1 件」であり、**既存スレッド返信型は 0 件**です（既存スレッド返信型は対象外の `watch` 区分に属します）。そのため本台帳では、Issue トラッカーへの通知負荷が低い **GitHub Discussions 2 件を最優先**し、翌日の Issue 送信に向けた形式検証として **代表 GitHub Issue 1 件**を加えた計 3 件をパイロットに選定しています。

| 順 | ID | 対象プロジェクト | チャネル | 選定理由 |
| ---: | --- | --- | --- | --- |
| 01 | `CONTRIBUTION-12` | okbob/plpgsql_check (`plpgsql_check`) | GitHub Discussions | 低リスク最優先: GitHub Discussions チャネル（バグ報告用 Issue トラッカーを消費せず、情報共有・フィードバックに適した場）であるため 1 件目に選定。 |
| 02 | `CONTRIBUTION-22` | pramsey/pgsql-http (`http`) | GitHub Discussions | 低リスク最優先: GitHub Discussions チャネル（Issue トラッカー非圧迫・情報共有向き）であるため 2 件目に選定。 |
| 03 | `CONTRIBUTION-01` | 2ndQuadrant/pglogical (`pglogical`) | GitHub Issues | 代表 GitHub Issue 検証枠: PR #1728/#1736 の既存パイロット設計と整合し、GitHub Issues 形式の投稿表示・リンク展開・反応傾向を翌日の残 19 Issue 送信前に 1 件だけ先行検証するために選定。 |

---

## 3. 反応確認の観測項目と停止条件（Day 1 → Day 2 移行ゲート）

### 反応確認の観測項目（Day 1 送信後・翌日送信前まで継続確認）
- [ ] 投稿直後の表示崩れ・Markdown 表記崩れ・リンク切れの有無（URL の HTTP 200 到達確認）
- [ ] GitHub / GitLab 側の自動モデレーション・Bot 判定・スパム判定・即時ロック／削除の有無
- [ ] HTTP `403` / `429` 等のレート制限応答やアカウント警告通知の有無
- [ ] 上流メンテナからの返信内容（歓迎・質問・表記修正依頼・掲載辞退・懸念表明）
- [ ] コミュニティからのリアクションや Issue / Discussion のクローズ理由

### 停止条件（1 件でも該当したら即停止し、翌日送信へ進まない）
- HTTP `403` / `429` 等のレート制限を 1 件でも検知した場合
- Bot 判定・スパム判定・投稿削除・アカウント制限の兆候を 1 件でも検知した場合
- 上流メンテナから掲載拒否・苦情・不快感の表明を受けた場合（議論せず速やかに尊重しオーナーへ報告）
- パイロット 3 件のうち 1 件でも自動ロック・規約違反指摘・想定外のクローズが発生した場合
- 送信直前チェックで対象リポジトリのアーカイブ化・チャネル無効化を検知した場合（当該件をスキップし、異常が続く場合は全体停止）

### 送信間隔
- Day 1 パイロット 3 件: **3〜5 分以上**の間隔で 1 件ずつ送信。
- Day 2 翌日 20 件: パイロット観測で停止条件 0 件を確認後にのみ開始し、**3〜5 分以上**の間隔で 1 件ずつ送信。

---

## 4. 送信順序一覧（Day 1: 3 件 → Day 2: 20 件 ＋ 保留: 1 件）

| 順 | フェーズ | ID | 対象プロジェクト（拡張） | チャネル | 投稿先 URL | 状態 |
| ---: | --- | --- | --- | --- | --- | --- |
| 01 | day1_pilot | `CONTRIBUTION-12` | okbob/plpgsql_check (`plpgsql_check` 2.12.1) | GitHub Discussions | https://github.com/okbob/plpgsql_check/discussions | [ ] 未送信 |
| 02 | day1_pilot | `CONTRIBUTION-22` | pramsey/pgsql-http (`http` 1.7.2) | GitHub Discussions | https://github.com/pramsey/pgsql-http/discussions | [ ] 未送信 |
| 03 | day1_pilot | `CONTRIBUTION-01` | 2ndQuadrant/pglogical (`pglogical` 2.4.8) | GitHub Issues | https://github.com/2ndQuadrant/pglogical/issues | [ ] 未送信 |
| 04 | day2_github_issues | `CONTRIBUTION-02` | alitrack/duckdb_fdw (`duckdb_fdw` 2.0.2) | GitHub Issues | https://github.com/alitrack/duckdb_fdw/issues | [ ] 未送信 |
| 05 | day2_github_issues | `CONTRIBUTION-03` | aws/pg_tle (`pg_tle` 1.5.3) | GitHub Issues | https://github.com/aws/pg_tle/issues | [ ] 未送信 |
| 06 | day2_github_issues | `CONTRIBUTION-05` | ChenHuajun/pg_roaringbitmap (`roaringbitmap` 1.3.0) | GitHub Issues | https://github.com/ChenHuajun/pg_roaringbitmap/issues | [ ] 未送信 |
| 07 | day2_github_issues | `CONTRIBUTION-06` | CrunchyData/pg_incremental (`pg_incremental` 1.6.1) | GitHub Issues | https://github.com/CrunchyData/pg_incremental/issues | [ ] 未送信 |
| 08 | day2_github_issues | `CONTRIBUTION-07` | cybertec-postgresql/pg_show_plans (`pg_show_plans` 2.1.8) | GitHub Issues | https://github.com/cybertec-postgresql/pg_show_plans/issues | [ ] 未送信 |
| 09 | day2_github_issues | `CONTRIBUTION-08` | cybertec-postgresql/pg_squeeze (`pg_squeeze` 1.9.6) | GitHub Issues | https://github.com/cybertec-postgresql/pg_squeeze/issues | [ ] 未送信 |
| 10 | day2_github_issues | `CONTRIBUTION-09` | EnterpriseDB/pg_failover_slots (`pg_failover_slots` 1.2.1) | GitHub Issues | https://github.com/EnterpriseDB/pg_failover_slots/issues | [ ] 未送信 |
| 11 | day2_github_issues | `CONTRIBUTION-10` | EnterpriseDB/system_stats (`system_stats` 4.1) | GitHub Issues | https://github.com/EnterpriseDB/system_stats/issues | [ ] 未送信 |
| 12 | day2_github_issues | `CONTRIBUTION-11` | HexaCluster/credcheck (`credcheck` 6.0) | GitHub Issues | https://github.com/HexaCluster/credcheck/issues | [ ] 未送信 |
| 13 | day2_github_issues | `CONTRIBUTION-13` | ossc-db/pg_store_plans (`pg_store_plans` 1.10) | GitHub Issues | https://github.com/ossc-db/pg_store_plans/issues | [ ] 未送信 |
| 14 | day2_github_issues | `CONTRIBUTION-15` | petere/pguint (`pguint` 1.20260630) | GitHub Issues | https://github.com/petere/pguint/issues | [ ] 未送信 |
| 15 | day2_github_issues | `CONTRIBUTION-16` | pgaudit/set_user (`set_user` 4.3.0) | GitHub Issues | https://github.com/pgaudit/set_user/issues | [ ] 未送信 |
| 16 | day2_github_issues | `CONTRIBUTION-17` | pgq/pgq (`pgq` 3.5.3) | GitHub Issues | https://github.com/pgq/pgq/issues | [ ] 未送信 |
| 17 | day2_github_issues | `CONTRIBUTION-18` | postgrespro/pg_variables (`pg_variables` 1.2.1) | GitHub Issues | https://github.com/postgrespro/pg_variables/issues | [ ] 未送信 |
| 18 | day2_github_issues | `CONTRIBUTION-19` | postgrespro/rum (`rum` 1.3.15) | GitHub Issues | https://github.com/postgrespro/rum/issues | [ ] 未送信 |
| 19 | day2_github_issues | `CONTRIBUTION-20` | powa-team/pg_qualstats (`pg_qualstats` 2.1.4) | GitHub Issues | https://github.com/powa-team/pg_qualstats/issues | [ ] 未送信 |
| 20 | day2_github_issues | `CONTRIBUTION-21` | powa-team/powa-archivist (`powa` 5.3.0) | GitHub Issues | https://github.com/powa-team/powa-archivist/issues | [ ] 未送信 |
| 21 | day2_github_issues | `CONTRIBUTION-23` | reorg/pg_repack (`pg_repack` 1.5.3) | GitHub Issues | https://github.com/reorg/pg_repack/issues | [ ] 未送信 |
| 22 | day2_github_issues | `CONTRIBUTION-24` | RhodiumToad/ip4r (`ip4r` 2.4.3) | GitHub Issues | https://github.com/RhodiumToad/ip4r/issues | [ ] 未送信 |
| 23 | day2_gitlab | `CONTRIBUTION-25` | dalibo/postgresql_anonymizer (`anon` 3.4.0) | GitLab Work Items (Public Issue Tracker) | https://gitlab.com/dalibo/postgresql_anonymizer/-/work_items | [ ] 未送信 |
| 保留 | `hold_destination_pending` | `CONTRIBUTION-14` | percona/pg_stat_monitor (`pg_stat_monitor` 2.4.1) | GitHub Issues | https://github.com/percona/pg_stat_monitor/issues | **保留（宛先未確定）** |

---

## 5. 個別実行台帳（最終英文は PR `#1722` 正本から無改変収録）

### 送信 #01 — `CONTRIBUTION-12` / okbob/plpgsql_check（`plpgsql_check` 2.12.1 / PostgreSQL 15-19）

- **フェーズ**: Day 1: パイロット送信（3 件）
- **チャネル**: GitHub Discussions
- **投稿先 URL**: https://github.com/okbob/plpgsql_check/discussions
- **対象リポジトリ**: https://github.com/okbob/plpgsql_check
- **パイロット選定理由**: 低リスク最優先: GitHub Discussions チャネル（バグ報告用 Issue トラッカーを消費せず、情報共有・フィードバックに適した場）であるため 1 件目に選定。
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

- **フェーズ**: Day 1: パイロット送信（3 件）
- **チャネル**: GitHub Discussions
- **投稿先 URL**: https://github.com/pramsey/pgsql-http/discussions
- **対象リポジトリ**: https://github.com/pramsey/pgsql-http
- **パイロット選定理由**: 低リスク最優先: GitHub Discussions チャネル（Issue トラッカー非圧迫・情報共有向き）であるため 2 件目に選定。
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

- **フェーズ**: Day 1: パイロット送信（3 件）
- **チャネル**: GitHub Issues
- **投稿先 URL**: https://github.com/2ndQuadrant/pglogical/issues
- **対象リポジトリ**: https://github.com/2ndQuadrant/pglogical
- **パイロット選定理由**: 代表 GitHub Issue 検証枠: PR #1728/#1736 の既存パイロット設計と整合し、GitHub Issues 形式の投稿表示・リンク展開・反応傾向を翌日の残 19 Issue 送信前に 1 件だけ先行検証するために選定。
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: Day 1 パイロット 3 件完了。最低 24 時間（翌日まで）反応確認・観測を実施し、停止条件に該当しなければ Day 2 へ進む。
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

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

### 送信 #14 — `CONTRIBUTION-15` / petere/pguint（`pguint` 1.20260630 / PostgreSQL 15-19）

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

### 送信 #15 — `CONTRIBUTION-16` / pgaudit/set_user（`set_user` 4.3.0 / PostgreSQL 15-19）

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

### 送信 #16 — `CONTRIBUTION-17` / pgq/pgq（`pgq` 3.5.3 / PostgreSQL 15-19）

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

### 送信 #17 — `CONTRIBUTION-18` / postgrespro/pg_variables（`pg_variables` 1.2.1 / PostgreSQL 15-18）

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

### 送信 #18 — `CONTRIBUTION-19` / postgrespro/rum（`rum` 1.3.15 / PostgreSQL 15-19）

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

### 送信 #19 — `CONTRIBUTION-20` / powa-team/pg_qualstats（`pg_qualstats` 2.1.4 / PostgreSQL 15-19）

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

### 送信 #20 — `CONTRIBUTION-21` / powa-team/powa-archivist（`powa` 5.3.0 / PostgreSQL 15-19）

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

### 送信 #21 — `CONTRIBUTION-23` / reorg/pg_repack（`pg_repack` 1.5.3 / PostgreSQL 15-19）

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

### 送信 #22 — `CONTRIBUTION-24` / RhodiumToad/ip4r（`ip4r` 2.4.3 / PostgreSQL 15-19）

- **フェーズ**: Day 2: 翌日送信・GitHub Issues（19 件）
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

### 送信 #23 — `CONTRIBUTION-25` / dalibo/postgresql_anonymizer（`anon` 3.4.0 / PostgreSQL 15-19）

- **フェーズ**: Day 2: 翌日送信・GitLab Work Items（1 件）
- **チャネル**: GitLab Work Items (Public Issue Tracker)
- **投稿先 URL**: https://gitlab.com/dalibo/postgresql_anonymizer/-/work_items
- **対象リポジトリ**: https://gitlab.com/dalibo/postgresql_anonymizer
- **送信前チェック**: 送信直前にリポジトリ未アーカイブ・対象チャネル有効・重複スレッド無しを確認
- **送信後の間隔**: 送信対象 23 件完了。24 時間・72 時間の返信監視へ移行（CONTRIBUTION-14 は宛先確定まで保留継続）。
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

---

## 6. 保留案件（宛先確定まで送信しない・1 件）

### 保留 — `CONTRIBUTION-14` / percona/pg_stat_monitor（`pg_stat_monitor` 2.4.1 / PostgreSQL 15-19）

- **ステータス**: **保留（`hold_destination_pending`）— 宛先選択未確定のため確定まで送信しない**
- **保留理由**: オーナー決定（2026-12-28 20:41 JST）: 宛先選択が未確定のため、宛先確定＋再確認まで送信しない。
- **現行候補 URL（未確定）**: https://github.com/percona/pg_stat_monitor/issues
- **対象リポジトリ**: https://github.com/percona/pg_stat_monitor

#### 件名（最終英文・無改変・宛先確定まで不使用）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_stat_monitor (PostgreSQL 15-19)
```

#### 本文（最終英文・無改変・宛先確定まで不使用）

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
