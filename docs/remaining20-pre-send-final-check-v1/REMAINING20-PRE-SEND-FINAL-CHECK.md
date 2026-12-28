# 残り 20 件（2026-12-29 午前中送信予定）送信前最終確認入力（実送信未実施）

- **進捗位置づけ**: `残り20件送信前確認入力 1/1 件`（本パック自体では実送信・実投稿・公開・マージ・署名を行っていません）
- **対象件数**: **20 件**（GitHub Issues `19 件` ＋ GitLab Work Items `1 件`）
  - 除外: パイロット 3 件（`CONTRIBUTION-12` / `CONTRIBUTION-22` / `CONTRIBUTION-01`：送信済み扱い）＋ `pg_stat_monitor` 1 件（`CONTRIBUTION-14`：Percona Forum カテゴリ 69 別枠）
  - 合計整合: `3 + 1 + 20 = 24 件`（`ready 24`）。`hold 48 件` は件数のみ計上（対象名・内容は一切非掲載）。
- **照合正本**: 最終英文 = PR `#1722`（`28070c64ca8513de1f577f808271da1c3a73b641`）、送信順序台帳 = PR `#1737`（`ba05e3c90e410ef05935ca3cafdda6b1a772cced`）。**全 20 件の件名・本文が一字も改変されていないことを SHA-256 で確認済み**。
- **送信予定枠**: `2026-12-29` 午前中（JST）、間隔 **3〜5 分以上**（20 件所要目安: 約 60〜100 分）。

---

## 1. パイロット反応確認ゲート・停止条件・重複送信防止チェック

### パイロット反応確認と停止条件（1 件でも該当したら開始しない／即停止）
1. 送信開始前ゲート: パイロット 3 件（plpgsql_check / pgsql-http / pglogical）で自動ロック・スパム判定・投稿削除・メンテナからの拒否／苦情が 0 件であることを確認してから開始する。
2. HTTP 403 / 429 等のレート制限を 1 件でも検知した場合は即停止する。
3. GitHub / GitLab 側の Bot 判定・スパム判定・アカウント警告を 1 件でも検知した場合は即停止する。
4. 上流メンテナから掲載拒否・苦情・不快感の表明を受けた場合は即停止し、議論せず速やかに尊重してオーナーへ報告する。
5. 送信直前チェックでリポジトリのアーカイブ化または Issues/Work Items 無効化を検知した場合は当該件をスキップし、同様の異常が続く場合は全体停止する。

### 重複送信防止チェック
- [ ] 各送信直前に、対象リポジトリで `pgextwin` および対象拡張名＋`windows` を検索し、同一内容の既存スレッドが無いことを確認する。
- [ ] 送信済みパイロット 3 件（`CONTRIBUTION-12` / `CONTRIBUTION-22` / `CONTRIBUTION-01`）および別枠の `pg_stat_monitor`（`CONTRIBUTION-14` / Forum カテゴリ 69）が本 20 件に含まれていないことを確認済み。
- [ ] 1 リポジトリあたり 1 件のみ新規起票し、同一リポジトリへの二重送信・クロスポストを行わない。
- [ ] 各送信後に投稿 URL と JST 時刻を即座に下表へ記録し、次件との間隔を 3〜5 分以上空ける。

---

## 2. 宛先・形式・無改変照合表 ＋ 送信後記録欄（20 件）

| Day2順 | 台帳順 | ID | 対象プロジェクト（拡張） | 投稿形式 | 宛先 URL | 件名 SHA-256（先頭12） | 本文 SHA-256（先頭12） | 事前重複確認 | 投稿 URL | 投稿時刻（JST） | 24h監視 |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | #04 | `CONTRIBUTION-02` | alitrack/duckdb_fdw (`duckdb_fdw` 2.0.2) | GitHub Issues | https://github.com/alitrack/duckdb_fdw/issues | `21dde607136b` | `ce2030424d6d` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 02 | #05 | `CONTRIBUTION-03` | aws/pg_tle (`pg_tle` 1.5.3) | GitHub Issues | https://github.com/aws/pg_tle/issues | `6e8814129afa` | `876bc16d3f90` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 03 | #06 | `CONTRIBUTION-05` | ChenHuajun/pg_roaringbitmap (`roaringbitmap` 1.3.0) | GitHub Issues | https://github.com/ChenHuajun/pg_roaringbitmap/issues | `926b14771490` | `cb6e16a6efe0` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 04 | #07 | `CONTRIBUTION-06` | CrunchyData/pg_incremental (`pg_incremental` 1.6.1) | GitHub Issues | https://github.com/CrunchyData/pg_incremental/issues | `5e26d1d45099` | `c89e372d1265` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 05 | #08 | `CONTRIBUTION-07` | cybertec-postgresql/pg_show_plans (`pg_show_plans` 2.1.8) | GitHub Issues | https://github.com/cybertec-postgresql/pg_show_plans/issues | `5dec6b14a0a3` | `52ad688225ff` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 06 | #09 | `CONTRIBUTION-08` | cybertec-postgresql/pg_squeeze (`pg_squeeze` 1.9.6) | GitHub Issues | https://github.com/cybertec-postgresql/pg_squeeze/issues | `2d32434eb56f` | `2521795fb64f` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 07 | #10 | `CONTRIBUTION-09` | EnterpriseDB/pg_failover_slots (`pg_failover_slots` 1.2.1) | GitHub Issues | https://github.com/EnterpriseDB/pg_failover_slots/issues | `6049fd94e461` | `bc3a21a4ec74` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 08 | #11 | `CONTRIBUTION-10` | EnterpriseDB/system_stats (`system_stats` 4.1) | GitHub Issues | https://github.com/EnterpriseDB/system_stats/issues | `b646bfadef9e` | `da104e6e3c1c` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 09 | #12 | `CONTRIBUTION-11` | HexaCluster/credcheck (`credcheck` 6.0) | GitHub Issues | https://github.com/HexaCluster/credcheck/issues | `0fe4900d944c` | `41d6750088ba` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 10 | #13 | `CONTRIBUTION-13` | ossc-db/pg_store_plans (`pg_store_plans` 1.10) | GitHub Issues | https://github.com/ossc-db/pg_store_plans/issues | `c03b4f5f896f` | `f13cac548df8` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 11 | #14 | `CONTRIBUTION-15` | petere/pguint (`pguint` 1.20260630) | GitHub Issues | https://github.com/petere/pguint/issues | `2fe157fc06aa` | `47c2de5fd025` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 12 | #15 | `CONTRIBUTION-16` | pgaudit/set_user (`set_user` 4.3.0) | GitHub Issues | https://github.com/pgaudit/set_user/issues | `9b38f7e0293c` | `982bd0a327a8` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 13 | #16 | `CONTRIBUTION-17` | pgq/pgq (`pgq` 3.5.3) | GitHub Issues | https://github.com/pgq/pgq/issues | `99593d4f7b6c` | `3a05a49eef39` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 14 | #17 | `CONTRIBUTION-18` | postgrespro/pg_variables (`pg_variables` 1.2.1) | GitHub Issues | https://github.com/postgrespro/pg_variables/issues | `fce2ede82751` | `ad377d7590eb` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 15 | #18 | `CONTRIBUTION-19` | postgrespro/rum (`rum` 1.3.15) | GitHub Issues | https://github.com/postgrespro/rum/issues | `12dd94c03bdc` | `fb695c02c6ca` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 16 | #19 | `CONTRIBUTION-20` | powa-team/pg_qualstats (`pg_qualstats` 2.1.4) | GitHub Issues | https://github.com/powa-team/pg_qualstats/issues | `f2699ce3bd60` | `4bfd21aff7e0` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 17 | #20 | `CONTRIBUTION-21` | powa-team/powa-archivist (`powa` 5.3.0) | GitHub Issues | https://github.com/powa-team/powa-archivist/issues | `b230aa95969b` | `84a415b0778f` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 18 | #21 | `CONTRIBUTION-23` | reorg/pg_repack (`pg_repack` 1.5.3) | GitHub Issues | https://github.com/reorg/pg_repack/issues | `3a837bf6b5a3` | `4479c72bf54d` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 19 | #22 | `CONTRIBUTION-24` | RhodiumToad/ip4r (`ip4r` 2.4.3) | GitHub Issues | https://github.com/RhodiumToad/ip4r/issues | `c10a3af20f10` | `a07217f0cbd1` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |
| 20 | #23 | `CONTRIBUTION-25` | dalibo/postgresql_anonymizer (`anon` 3.4.0) | GitLab Work Items (Public Issue Tracker) | https://gitlab.com/dalibo/postgresql_anonymizer/-/work_items | `d94a47f99ff0` | `8d89cd276662` | `[ ]` | `[未送信]` | `[未送信]` | `[ ]` |

---

## 3. 残り 20 件 最終英文（PR `#1722` / `#1737` 完全一致・verbatim 無改変）

### Day2 #01（台帳 #04）`CONTRIBUTION-02` — alitrack/duckdb_fdw（GitHub Issues）

- **宛先 URL**: https://github.com/alitrack/duckdb_fdw/issues
- **SHA-256 検証**: `subject=21dde607136b9bb95587e0dc331df07c21c9f39c2a10511eaab01477461bcd7f` / `body=ce2030424d6db001242e0cdafc928946896a74f35447e0c0482150e18b9bcb97`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for duckdb_fdw (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #02（台帳 #05）`CONTRIBUTION-03` — aws/pg_tle（GitHub Issues）

- **宛先 URL**: https://github.com/aws/pg_tle/issues
- **SHA-256 検証**: `subject=6e8814129afa247d24f6b7a8170db02da958745b329f210bd417dcc82b0f0208` / `body=876bc16d3f90ddcbc25b4402804d3642fcac0189afb87a6c7a3bcaee2c3e5d94`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_tle (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #03（台帳 #06）`CONTRIBUTION-05` — ChenHuajun/pg_roaringbitmap（GitHub Issues）

- **宛先 URL**: https://github.com/ChenHuajun/pg_roaringbitmap/issues
- **SHA-256 検証**: `subject=926b147714903ffea923c1d3c4a4c45f09cc63e8d08d875292849775f35bf92e` / `body=cb6e16a6efe0307783b3bd55bf84cea7d4b1820e4701a4fca285123c4cbcb547`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_roaringbitmap / roaringbitmap (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #04（台帳 #07）`CONTRIBUTION-06` — CrunchyData/pg_incremental（GitHub Issues）

- **宛先 URL**: https://github.com/CrunchyData/pg_incremental/issues
- **SHA-256 検証**: `subject=5e26d1d45099158ba97a33bd4e650b4da85aecd5ed57da4deeb56d55bd093331` / `body=c89e372d126548e80fcc7f20f4a8aedfa5aa6156883f950423f358f8ae682ef1`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_incremental (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #05（台帳 #08）`CONTRIBUTION-07` — cybertec-postgresql/pg_show_plans（GitHub Issues）

- **宛先 URL**: https://github.com/cybertec-postgresql/pg_show_plans/issues
- **SHA-256 検証**: `subject=5dec6b14a0a3bdf3fb3f1241ba76e861a434750fb798f0eb26baf1f632fa7aa3` / `body=52ad688225ffe8e02533889229e52206b5eaa16721e247fe598edc20c728b710`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_show_plans (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #06（台帳 #09）`CONTRIBUTION-08` — cybertec-postgresql/pg_squeeze（GitHub Issues）

- **宛先 URL**: https://github.com/cybertec-postgresql/pg_squeeze/issues
- **SHA-256 検証**: `subject=2d32434eb56fe6fc0cec9f9e530bdc0ca0ca692fc498a38d635255b4bb06ec47` / `body=2521795fb64f338be31fce878c477f3ffca7bf8b7912be89889a5d7f3e58912f`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_squeeze (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #07（台帳 #10）`CONTRIBUTION-09` — EnterpriseDB/pg_failover_slots（GitHub Issues）

- **宛先 URL**: https://github.com/EnterpriseDB/pg_failover_slots/issues
- **SHA-256 検証**: `subject=6049fd94e461a92a8b29791c82ae64c43c27c63bff866cf7fc8b4ea2f3e46375` / `body=bc3a21a4ec748e6aa07c1029adbcd58fbe35dcb08dfff8f6468164750a27caaf`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_failover_slots (PostgreSQL 15-18)
```

#### 本文（verbatim）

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

### Day2 #08（台帳 #11）`CONTRIBUTION-10` — EnterpriseDB/system_stats（GitHub Issues）

- **宛先 URL**: https://github.com/EnterpriseDB/system_stats/issues
- **SHA-256 検証**: `subject=b646bfadef9e15de1d12e14ffd6319a21cc71446e973bd03fed11dd0d1e8f44b` / `body=da104e6e3c1c33c83e24025ad666c588c63cd8569b0c7a09d759be538fadf0c8`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for system_stats (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #09（台帳 #12）`CONTRIBUTION-11` — HexaCluster/credcheck（GitHub Issues）

- **宛先 URL**: https://github.com/HexaCluster/credcheck/issues
- **SHA-256 検証**: `subject=0fe4900d944c6d122e68ce9261732f05eae4f6741a6b0ec20dacd7646c07adec` / `body=41d6750088bade320f69a443c8067e7b6d9423aea5554ba8f8340dff3fc58dd1`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for credcheck (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #10（台帳 #13）`CONTRIBUTION-13` — ossc-db/pg_store_plans（GitHub Issues）

- **宛先 URL**: https://github.com/ossc-db/pg_store_plans/issues
- **SHA-256 検証**: `subject=c03b4f5f896f31588f7579c5205db5b9f134404eb4e600e2cec6c161cc8b843f` / `body=f13cac548df8f8d6ab70b65f7060b459ac0249cafc08e8753a4ccd7499b66439`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_store_plans (PostgreSQL 15-18)
```

#### 本文（verbatim）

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

### Day2 #11（台帳 #14）`CONTRIBUTION-15` — petere/pguint（GitHub Issues）

- **宛先 URL**: https://github.com/petere/pguint/issues
- **SHA-256 検証**: `subject=2fe157fc06aa55f236ae8e770b52ea8974cd0bc0adc926d839efd043548f1aae` / `body=47c2de5fd025f76baac6f8ee01c4b4d7de881138d10ffda13c3fbdca94df3336`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pguint (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #12（台帳 #15）`CONTRIBUTION-16` — pgaudit/set_user（GitHub Issues）

- **宛先 URL**: https://github.com/pgaudit/set_user/issues
- **SHA-256 検証**: `subject=9b38f7e0293c5d0c230ad568fb08ad4e09dca127fdf22c7417f2d68254182ca6` / `body=982bd0a327a85c2a232636698b19e877c07de2267a5e342fb0e377d4e0e3f7f4`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for set_user (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #13（台帳 #16）`CONTRIBUTION-17` — pgq/pgq（GitHub Issues）

- **宛先 URL**: https://github.com/pgq/pgq/issues
- **SHA-256 検証**: `subject=99593d4f7b6cae3c7607cd2fdab7e3574fd48bc8ea59e194d0d4ff56f099ee5c` / `body=3a05a49eef391e53367227c275a2f0085ef8c2d38fb878c70b129c82e4e634b7`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pgq (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #14（台帳 #17）`CONTRIBUTION-18` — postgrespro/pg_variables（GitHub Issues）

- **宛先 URL**: https://github.com/postgrespro/pg_variables/issues
- **SHA-256 検証**: `subject=fce2ede8275153e7ef8cb3ff50c33703ec84d7becc8505e5946f5801775f4543` / `body=ad377d7590eb88798dba945a6694389552e082d9ce8343ac648d02bd6ac3e8a3`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_variables (PostgreSQL 15-18)
```

#### 本文（verbatim）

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

### Day2 #15（台帳 #18）`CONTRIBUTION-19` — postgrespro/rum（GitHub Issues）

- **宛先 URL**: https://github.com/postgrespro/rum/issues
- **SHA-256 検証**: `subject=12dd94c03bdce520963aca3c26c6256daaec88f2f6d3f57414ef634116b72b40` / `body=fb695c02c6cae4e0060b8f51fd6a817ee68468b5597c44daedcec0e82ab40919`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for rum (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #16（台帳 #19）`CONTRIBUTION-20` — powa-team/pg_qualstats（GitHub Issues）

- **宛先 URL**: https://github.com/powa-team/pg_qualstats/issues
- **SHA-256 検証**: `subject=f2699ce3bd6092e318d0a0e3ea103fffc29b0fd4552411a52db8e59efdb3a8ed` / `body=4bfd21aff7e07b0ce073b9adc6688ab728d1272f9e91f6e81e6c147c3218664f`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_qualstats (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #17（台帳 #20）`CONTRIBUTION-21` — powa-team/powa-archivist（GitHub Issues）

- **宛先 URL**: https://github.com/powa-team/powa-archivist/issues
- **SHA-256 検証**: `subject=b230aa95969b2eba8dc12e041276df1dafa5ab157454ffc0bb108a149adb1db2` / `body=84a415b0778f4fbc91815714d4057d846438410b66712a4604d4c46605977c37`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for powa-archivist / powa (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #18（台帳 #21）`CONTRIBUTION-23` — reorg/pg_repack（GitHub Issues）

- **宛先 URL**: https://github.com/reorg/pg_repack/issues
- **SHA-256 検証**: `subject=3a837bf6b5a35c272cc3fa9e258f1462f1811e96b8337b0d9db6b006c402b985` / `body=4479c72bf54dd83d1aed5387dd89bcb76f683e2f41a9e39cc9d8df58365c1e4a`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_repack (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #19（台帳 #22）`CONTRIBUTION-24` — RhodiumToad/ip4r（GitHub Issues）

- **宛先 URL**: https://github.com/RhodiumToad/ip4r/issues
- **SHA-256 検証**: `subject=c10a3af20f105a850d819cb6df1848ed2c981ad52ae82d6381e7d2a48a84e77a` / `body=a07217f0cbd11210a6c56bbbcc9a65105a902ffcb31f6e813a1a4617fc1c28f6`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for ip4r (PostgreSQL 15-19)
```

#### 本文（verbatim）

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

### Day2 #20（台帳 #23）`CONTRIBUTION-25` — dalibo/postgresql_anonymizer（GitLab Work Items (Public Issue Tracker)）

- **宛先 URL**: https://gitlab.com/dalibo/postgresql_anonymizer/-/work_items
- **SHA-256 検証**: `subject=d94a47f99ff0a2d2884cd6991255d84bd1634f67049b3daac4b453a22efeda0c` / `body=8d89cd2766621ec0dc3c900429f350f6d454158b1fd44fa11f3c1b66178af2d0`

#### 件名（verbatim）

```text
[Info] Unofficial Windows x64 builds & compatibility notes for postgresql_anonymizer / anon (PostgreSQL 15-19)
```

#### 本文（verbatim）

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
