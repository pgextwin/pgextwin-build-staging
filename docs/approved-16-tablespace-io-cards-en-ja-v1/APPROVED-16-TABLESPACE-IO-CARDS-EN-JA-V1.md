# Approved 16 Tablespace, Storage Placement & I/O Isolation Check Cards (EN/JA, 32 Units)
# 正式収録16拡張 テーブルスペース・ファイル配置・I/O分離確認カード（EN/JA 32単位）

- **Status**: `PRE_PUBLICATION_DRAFT` (staging draft only)
- **Author**: GeminiアプリTask担当 (`Gemini App Task`)
- **Branch**: `rehearsal/approved-16-tablespace-io-cards-en-ja-v1`
- **Pivot Note**: Requested theme `障害復旧・フェイルオーバー切替確認カード` overlaps existing PR `#2021` (`1c235adc5144342dccf94950c36e5ab095f5093c`, `rehearsal/approved-16-ha-replication-failover-cards-en-ja-v1`), so this draft switches to the uncovered theme `テーブルスペース・ファイル配置・I/O分離` (0 hits across `#1945`–`#2070`).
- **Counts**: `ready EN 16 / JA 16` (total 32 units), `placeholder 0`
- **Scope Note**: No unverified versions, dates, URLs, contacts, or fixed numeric thresholds are included.

## hll (`2.21`, PG18)

### EN
- **Placement scope**: Rollup tables holding hll sketches can be assigned to dedicated tablespaces when historical sketches grow large relative to hot OLTP tables.
- **I/O isolation**: Isolating heavy hll_union_agg rollup scans on a separate volume helps prevent read bursts from contending with primary transactional indexes.
- **Backup & restore caveat**: Any custom tablespace paths must be mapped consistently during base backups, restores, and standby provisioning on Windows hosts.
- **Operational guidance**: Monitor disk headroom per tablespace and keep tablespace layouts identical between staging and production.
- **Verification items**:
  - Verify pg_tables confirms expected tablespace placement for hll rollup tables.
  - Confirm backup/restore maps custom tablespace paths cleanly.
  - Check disk space monitoring covers every tablespace holding hll data.

### JA
- **配置範囲**: hllスケッチを保持するロールアップ表がホットなOLTP表に比べて肥大化する場合、専用テーブルスペースへ配置できます。
- **I/O分離**: 重いhll_union_agg走査を別ボリュームへ分離することで、主要トランザクション用インデックスとのI/O競合を抑えやすくなります。
- **バックアップ・復元上の注意**: カスタムテーブルスペースのパスは、Windowsホスト上のベースバックアップ・復元・スタンバイ構築で一貫してマップする必要があります。
- **運用指針**: テーブルスペースごとに空き容量を監視し、ステージングと本番で配置構成を統一します。
- **検証項目**:
  - pg_tablesでhllロールアップ表の配置テーブルスペースを確認する。
  - バックアップ／復元時にカスタムテーブルスペースパスが正しく再現されることを確認する。
  - hllデータを含む全テーブルスペースが容量監視対象であることを確認する。

## icu_ext (`1.11.0`, PG18)

### EN
- **Placement scope**: Tables and indexes using ICU collations follow standard PostgreSQL tablespace assignment.
- **I/O isolation**: Placing large ICU-collated indexes on fast storage helps offset wider sort/index key footprints compared with C collation.
- **Backup & restore caveat**: Ensure tablespace directories survive OS upgrades and restore cleanly with matching service-account permissions.
- **Operational guidance**: Review tablespace usage when adding multiple collation-specific expression indexes to wide text tables.
- **Verification items**:
  - Verify ICU-collated indexes reside on expected tablespaces.
  - Confirm service-account ACLs cover all custom tablespace directories.
  - Check disk headroom before rebuilding large ICU indexes.

### JA
- **配置範囲**: ICU照合順序を使うテーブルおよびインデックスは、標準のPostgreSQLテーブルスペース割当に従います。
- **I/O分離**: C照合よりキー幅が大きくなりやすいICU照合インデックスは、高速ストレージ配置でI/O負荷を緩和できます。
- **バックアップ・復元上の注意**: OS更新や復元時にテーブルスペースディレクトリとサービスアカウントACLが正しく維持されることを確認します。
- **運用指針**: 大きなテキスト表へ複数の照合別式インデックスを追加する際は、テーブルスペース使用量を確認します。
- **検証項目**:
  - ICU照合インデックスが想定テーブルスペースにあることを確認する。
  - 全カスタムテーブルスペースにサービスアカウントACLが設定されていることを確認する。
  - 大規模ICUインデックス再構築前に空き容量を確認する。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15–19)

### EN
- **Placement scope**: Foreign tables have no local PostgreSQL tablespace storage; only local staging/materialized tables consume PostgreSQL tablespaces.
- **I/O isolation**: Separate local ETL staging tablespaces and temp_tablespaces from core OLTP volumes when pulling large remote ODBC datasets.
- **Backup & restore caveat**: Custom tablespace mappings affect only local tables; remote ODBC data sources must be backed up independently.
- **Operational guidance**: Monitor both PostgreSQL temp_tablespaces (for non-pushed sorts/hashes) and local staging tablespaces during external sync jobs.
- **Verification items**:
  - Confirm local staging tables for odbc_fdw ETL reside on intended tablespaces.
  - Verify temp_tablespaces has headroom for non-pushed external joins.
  - Check runbooks distinguish local tablespace backups from external DB backups.

### JA
- **配置範囲**: 外部テーブルはPostgreSQL側のテーブルスペースを消費せず、ローカルのステージング／マテリアライズド表のみがテーブルスペースを使用します。
- **I/O分離**: 大量のODBC外部データを取得する際は、ETLステージング用テーブルスペースやtemp_tablespacesをOLTP本体ボリュームから分離します。
- **バックアップ・復元上の注意**: カスタムテーブルスペース対応はローカル表のみが対象であり、外部ODBCデータソースは別途バックアップが必要です。
- **運用指針**: 外部同期ジョブ中はプッシュダウン不可のソート／ハッシュ用temp_tablespacesとローカルステージング領域の双方を監視します。
- **検証項目**:
  - odbc_fdw ETL用ローカルステージング表が想定テーブルスペースにあることを確認する。
  - プッシュダウン不可結合に備えtemp_tablespaces余力があることを確認する。
  - ローカルテーブルスペースと外部DBのバックアップ境界が手順書で明確か確認する。

## pg_graphql (`1.6.3`, PG15–18)

### EN
- **Placement scope**: pg_graphql operates over standard PostgreSQL tables and indexes, inheriting their tablespace placement.
- **I/O isolation**: Keep hot GraphQL-exposed indexes on low-latency storage while offloading historical archive tables to separate tablespaces if needed.
- **Backup & restore caveat**: Restore drills must recreate every custom tablespace path referenced by exposed GraphQL tables.
- **Operational guidance**: Verify ALTER TABLE/INDEX moves update pg_tables/pg_indexes expectations and avoid breaking API performance.
- **Verification items**:
  - Confirm hot tables backing GraphQL endpoints use appropriate storage tiers.
  - Verify backup/restore preserves custom tablespace paths for exposed tables.
  - Check disk alerts monitor all tablespaces serving API reads/writes.

### JA
- **配置範囲**: pg_graphqlは標準PostgreSQLのテーブル／インデックス上で動作し、それらのテーブルスペース配置を引き継ぎます。
- **I/O分離**: 高頻度参照のGraphQL公開インデックスは低遅延ストレージに置き、履歴アーカイブ表は必要に応じ別テーブルスペースへ分離します。
- **バックアップ・復元上の注意**: 復元訓練ではGraphQL公開テーブルが参照する全カスタムテーブルスペースパスを再現する必要があります。
- **運用指針**: テーブル／インデックス移動時はAPI性能への影響と監視対象パス更新を確認します。
- **検証項目**:
  - GraphQL公開対象のホット表が適切なストレージ階層にあることを確認する。
  - バックアップ／復元で公開表のカスタムテーブルスペースパスが維持されることを確認する。
  - API読み書き先の全テーブルスペースが容量監視対象であることを確認する。

## pg_hashids (`1.2.1`, PG18)

### EN
- **Placement scope**: pg_hashids introduces no extension-managed data files or dedicated tablespace requirements.
- **I/O isolation**: Tables using numeric keys encoded via Hashids follow normal heap/index I/O placement.
- **Backup & restore caveat**: No extra tablespace mapping is required specifically for pg_hashids.
- **Operational guidance**: Place primary tables and B-tree indexes according to standard OLTP tablespace policy.
- **Verification items**:
  - Confirm no unexpected auxiliary files are created by pg_hashids.
  - Verify primary tables follow standard cluster tablespace layout.
  - Check routine restore tests preserve table and index locations.

### JA
- **配置範囲**: pg_hashids自体は独自データファイルや専用テーブルスペース要件を持ちません。
- **I/O分離**: Hashids変換対象となる数値キー表は通常のヒープ／インデックスI/O配置に従います。
- **バックアップ・復元上の注意**: pg_hashids固有の追加テーブルスペースマッピングは不要です。
- **運用指針**: 標準のOLTPテーブルスペース方針に従って主要表とB-treeインデックスを配置します。
- **検証項目**:
  - pg_hashidsが不要な付随ファイルを作成しないことを確認する。
  - 主要表が標準テーブルスペース構成に沿っていることを確認する。
  - 定期復元テストでテーブル・インデックス配置が維持されることを確認する。

## pg_jieba (`2.0.1`, PG15–19)

### EN
- **Placement scope**: Large Chinese full-text tsvector tables and GIN indexes can be placed in dedicated tablespaces to separate search I/O from transactional writes; dictionary files stay on the OS extension path.
- **I/O isolation**: Isolating heavy GIN index updates and search scans prevents contention with core OLTP tablespaces.
- **Backup & restore caveat**: Custom tablespace mappings must accompany dictionary-file backups so restored instances remain search-ready.
- **Operational guidance**: Leave extra free space in full-text tablespaces to absorb temporary GIN index rebuild spikes.
- **Verification items**:
  - Verify pg_jieba GIN indexes reside on expected tablespaces.
  - Confirm tablespace free space covers full GIN rebuild overhead.
  - Check dictionary OS files and custom tablespaces are both backed up.

### JA
- **配置範囲**: 大規模中国語全文検索のtsvector表およびGINインデックスは専用テーブルスペースへ分離できます。辞書ファイルはOS拡張パス上に配置されます。
- **I/O分離**: 重いGIN更新や検索走査を分離することで、OLTP本体テーブルスペースとのI/O競合を抑えられます。
- **バックアップ・復元上の注意**: 復元後に即検索可能とするため、カスタムテーブルスペースと辞書ファイル双方のバックアップを整合させます。
- **運用指針**: GIN再構築時の一時的な容量増加を吸収できるよう、全文検索用テーブルスペースに余力を確保します。
- **検証項目**:
  - pg_jiebaのGINインデックスが想定テーブルスペースにあることを確認する。
  - 全GIN再構築に必要な空き容量が確保されていることを確認する。
  - 辞書OSファイルとカスタムテーブルスペースの双方がバックアップ対象か確認する。

## pg_jsonschema (`0.3.4`, PG15–18)

### EN
- **Placement scope**: Validated JSON tables and expression indexes follow standard PostgreSQL tablespace placement.
- **I/O isolation**: Separating wide append-heavy JSON document tables onto dedicated tablespaces isolates TOAST write churn from compact metadata tables.
- **Backup & restore caveat**: Ensure custom tablespace directories are included in base backups and restore path mappings.
- **Operational guidance**: Monitor growth of JSON tablespaces closely when documents trigger heavy TOAST storage.
- **Verification items**:
  - Confirm validated JSON tables sit on intended tablespaces.
  - Verify TOAST and main relation sizes stay within tablespace quotas.
  - Check restore drills recreate all referenced tablespace paths.

### JA
- **配置範囲**: 検証済みJSON表および式インデックスは標準のPostgreSQLテーブルスペース配置に従います。
- **I/O分離**: 追記の多い大容量JSON文書表を専用テーブルスペースへ分けると、TOAST書込負荷を軽量メタデータ表から分離できます。
- **バックアップ・復元上の注意**: ベースバックアップおよび復元パスマッピングにカスタムテーブルスペースを含めます。
- **運用指針**: TOAST格納が増えやすいJSON表のテーブルスペース増加率を継続監視します。
- **検証項目**:
  - 検証済みJSON表が想定テーブルスペースに配置されていることを確認する。
  - 本体＋TOASTサイズがテーブルスペース容量枠内に収まることを確認する。
  - 復元訓練で参照先テーブルスペースパスが再現されることを確認する。

## pg_parquet (`0.6.2`, PG18)

### EN
- **Placement scope**: Imported Parquet data uses standard PostgreSQL tablespaces, whereas external Parquet export/import files reside on OS paths or object storage outside PostgreSQL tablespaces.
- **I/O isolation**: Keep Parquet staging directories on a separate volume from PostgreSQL data/WAL tablespaces so large file writes never starve database storage.
- **Backup & restore caveat**: Do not assume PostgreSQL base backups include external Parquet staging paths; manage file retention and backups separately.
- **Operational guidance**: Monitor free space independently for both PostgreSQL tablespaces and Parquet staging volumes.
- **Verification items**:
  - Confirm Parquet staging paths are isolated from primary PG data/WAL volumes.
  - Verify local import tables land on intended tablespaces.
  - Check external file cleanup prevents staging volume exhaustion.

### JA
- **配置範囲**: 取込済みのParquetデータは標準テーブルスペースを使いますが、入出力用Parquetファイル自体はテーブルスペース外のOSパスやオブジェクトストレージに置かれます。
- **I/O分離**: 大容量ファイル書込がDB領域を圧迫しないよう、Parquetステージング領域をPostgreSQLデータ／WALボリュームから分離します。
- **バックアップ・復元上の注意**: PostgreSQLベースバックアップには外部Parquetステージングパスは含まれないため、ファイル保持・バックアップを別途管理します。
- **運用指針**: PostgreSQLテーブルスペースとParquetステージング領域の空き容量を個別に監視します。
- **検証項目**:
  - Parquetステージングパスが主要PGデータ／WALボリュームと分離されていることを確認する。
  - 取込先ローカル表が想定テーブルスペースにあることを確認する。
  - 一時ファイル清掃によりステージング領域が枯渇しないことを確認する。

## pg_similarity (`1.0`, PG15–19)

### EN
- **Placement scope**: pg_similarity creates no dedicated storage files; underlying text tables use standard tablespaces.
- **I/O isolation**: Heavy batch similarity matching benefits from placing temp_tablespaces on separate storage when sorting/joining wide candidate sets.
- **Backup & restore caveat**: No extra tablespace mapping is required specifically for pg_similarity.
- **Operational guidance**: Review temp_tablespaces capacity ahead of large deduplication runs.
- **Verification items**:
  - Confirm pg_similarity introduces no unmanaged OS data files.
  - Verify temp_tablespaces has sufficient headroom for batch similarity jobs.
  - Check source text tables sit on expected tablespaces.

### JA
- **配置範囲**: pg_similarityは専用ストレージファイルを作成せず、元テキスト表が標準テーブルスペースを使用します。
- **I/O分離**: 大規模なバッチ類似度突合では、ソート／結合用のtemp_tablespacesを別ストレージへ分離すると競合を抑えられます。
- **バックアップ・復元上の注意**: pg_similarity固有の追加テーブルスペースマッピングは不要です。
- **運用指針**: 大規模重複検出バッチ前にtemp_tablespacesの空き容量を確認します。
- **検証項目**:
  - pg_similarityが未管理のOSデータファイルを作らないことを確認する。
  - バッチ類似度ジョブ向けにtemp_tablespaces余力があることを確認する。
  - 元テキスト表が想定テーブルスペースにあることを確認する。

## pg_stat_kcache (`2.3.2`, PG15–19)

### EN
- **Placement scope**: pg_stat_kcache holds telemetry in shared memory and requires no dedicated tablespace.
- **I/O isolation**: It helps identify which queries generate heavy physical reads/writes across volumes, complementing per-tablespace disk metrics.
- **Backup & restore caveat**: No tablespace backup mapping is required for pg_stat_kcache.
- **Operational guidance**: Pair kcache query-level I/O counters with OS per-volume utilization to evaluate tablespace placement changes objectively.
- **Verification items**:
  - Confirm pg_stat_kcache consumes zero user tablespace storage.
  - Verify dashboards combine kcache I/O with per-tablespace free-space metrics.
  - Check monitoring stays intact after unrelated tablespace moves.

### JA
- **配置範囲**: pg_stat_kcacheは共有メモリ上にテレメトリを保持するため、専用テーブルスペースは不要です。
- **I/O分離**: テーブルスペース別ディスク指標と併用することで、ボリューム横断の物理I/O要因クエリを特定できます。
- **バックアップ・復元上の注意**: pg_stat_kcache向けのテーブルスペースバックアップ対応は不要です。
- **運用指針**: テーブルスペース再配置の判断には、kcacheのクエリ別I/OとOSボリューム別使用率を併せて確認します。
- **検証項目**:
  - pg_stat_kcacheがユーザーテーブルスペースを消費しないことを確認する。
  - kcache I/Oとテーブルスペース空き容量を併用確認できることを検証する。
  - 他表のテーブルスペース移動後も監視が継続することを確認する。

## pg_statsinfo (`18.0`, PG18)

### EN
- **Placement scope**: Assign the statsinfo repository tables to a dedicated tablespace (or separate database instance) to isolate historical monitoring writes from application storage.
- **I/O isolation**: Separating periodic snapshot writes and retention deletions prevents background monitoring I/O from interfering with OLTP latency.
- **Backup & restore caveat**: Document whether the statsinfo tablespace is included in primary cluster backups or maintained on a separate lifecycle.
- **Operational guidance**: Monitor disk headroom for the repository tablespace alongside snapshot retention policy.
- **Verification items**:
  - Verify statsinfo repository tables reside on the intended dedicated tablespace.
  - Confirm snapshot retention pruning keeps tablespace usage steady.
  - Check backup procedures match the chosen repository durability policy.

### JA
- **配置範囲**: 履歴監視書込をアプリ領域から分離するため、statsinfoリポジトリ表を専用テーブルスペース（または別DBインスタンス）へ配置します。
- **I/O分離**: 定期スナップショット書込と保持削除を分離し、OLTP応答への干渉を防ぎます。
- **バックアップ・復元上の注意**: statsinfoテーブルスペースを本体バックアップへ含めるか別ライフサイクル管理するかを明文化します。
- **運用指針**: 保持期間ポリシーと併せてリポジトリテーブルスペースの空き容量を監視します。
- **検証項目**:
  - statsinfoリポジトリ表が専用テーブルスペースにあることを確認する。
  - 保持削除でテーブルスペース使用量が安定推移することを確認する。
  - バックアップ手順がリポジトリ耐久性方針と一致していることを確認する。

## pg_tokenizer (`0.1.1`, PG15–18)

### EN
- **Placement scope**: Tables storing token arrays and accompanying search indexes follow standard tablespace placement; external vocabulary/model assets remain on OS paths.
- **I/O isolation**: Place large token-array tables and indexes on dedicated tablespaces if ingestion bursts contend with primary transactional workloads.
- **Backup & restore caveat**: Back up both custom tablespaces and any external tokenizer OS asset directories together.
- **Operational guidance**: Track tablespace growth during bulk corpus re-tokenization and ensure space for index rebuilds.
- **Verification items**:
  - Confirm token-array tables reside on expected tablespaces.
  - Verify external tokenizer asset files are backed up alongside tablespaces.
  - Check free space accommodates peak batch re-tokenization.

### JA
- **配置範囲**: トークン配列表・検索インデックスは標準テーブルスペースに従い、外部語彙／モデル資産はOSパスに配置されます。
- **I/O分離**: 大量投入時のI/O競合が懸念される場合、トークン配列表・インデックスを専用テーブルスペースへ分離します。
- **バックアップ・復元上の注意**: カスタムテーブルスペースと外部トークン化資産ディレクトリの双方をバックアップ対象にします。
- **運用指針**: 一括再トークン化時のテーブルスペース増加を追跡し、インデックス再構築余力を確保します。
- **検証項目**:
  - トークン配列表が想定テーブルスペースにあることを確認する。
  - 外部トークン化資産ファイルもテーブルスペースと併せてバックアップされることを確認する。
  - 一括再トークン化のピーク余力があることを確認する。

## pg_uuidv7 (`1.8.0`, PG15–19)

### EN
- **Placement scope**: pg_uuidv7 creates no separate storage files; UUIDv7-keyed tables and B-tree indexes use normal tablespace placement.
- **I/O isolation**: Hot append-only UUIDv7 primary-key indexes benefit from low-latency tablespace storage.
- **Backup & restore caveat**: No extra tablespace mappings are needed beyond standard table/index layouts.
- **Operational guidance**: Follow normal cluster tablespace policy for primary-key indexes and archive partitions.
- **Verification items**:
  - Confirm pg_uuidv7 adds no unmanaged OS files.
  - Verify hot UUIDv7 primary-key indexes sit on appropriate storage tiers.
  - Check restore drills preserve expected tablespace assignments.

### JA
- **配置範囲**: pg_uuidv7は独自データファイルを持たず、UUIDv7キー表・B-treeインデックスは標準のテーブルスペース配置に従います。
- **I/O分離**: 高追記なUUIDv7主キーインデックスは低遅延ストレージのテーブルスペース配置と相性が良好です。
- **バックアップ・復元上の注意**: 通常のテーブル／インデックス配置以上の追加マッピングは不要です。
- **運用指針**: クラスタ標準のテーブルスペース方針に従い主キーインデックスとアーカイブパーティションを配置します。
- **検証項目**:
  - pg_uuidv7が未管理OSファイルを作成しないことを確認する。
  - ホットなUUIDv7主キーインデックスが適切なストレージ階層にあることを確認する。
  - 復元訓練でテーブルスペース割当が維持されることを確認する。

## sqlite_fdw (`2.5.0`, PG18)

### EN
- **Placement scope**: SQLite database files and WAL/SHM sidecar files sit outside PostgreSQL tablespaces on OS filesystem paths.
- **I/O isolation**: Isolate the SQLite file directory from PostgreSQL data, WAL, and temp_tablespaces volumes when heavy reads/writes occur concurrently.
- **Backup & restore caveat**: PostgreSQL base backups do not capture external SQLite files; coordinate consistent file-level backups separately.
- **Operational guidance**: Monitor disk headroom and service-account ACLs for the SQLite directory independently of pg_tablespace checks.
- **Verification items**:
  - Confirm SQLite files and sidecars reside on a protected directory separate from PG WAL.
  - Verify service-account ACLs remain intact across maintenance.
  - Check backup procedures capture both SQLite files and PostgreSQL tablespaces.

### JA
- **配置範囲**: SQLite本体およびWAL／SHM付随ファイルはPostgreSQLテーブルスペース外のOSパスに配置されます。
- **I/O分離**: 同時負荷が高い場合は、SQLiteディレクトリをPostgreSQLデータ・WAL・temp_tablespacesボリュームから分離します。
- **バックアップ・復元上の注意**: PostgreSQLベースバックアップには外部SQLiteファイルが含まれないため、別途整合バックアップを調整します。
- **運用指針**: pg_tablespace監視とは独立してSQLiteディレクトリの空き容量とサービスアカウントACLを監視します。
- **検証項目**:
  - SQLite本体・付随ファイルがPG WALと分離された保護ディレクトリにあることを確認する。
  - 保守後もサービスアカウントACLが維持されていることを確認する。
  - SQLiteファイルとPostgreSQLテーブルスペース双方のバックアップ手順を確認する。

## vectorscale (`0.9.1`, PG15–18)

### EN
- **Placement scope**: Large vector tables and DiskANN indexes are prime candidates for dedicated tablespaces on fast NVMe/SSD storage.
- **I/O isolation**: Isolating DiskANN index builds and nearest-neighbor scans prevents heavy vector I/O from degrading core OLTP tablespaces.
- **Backup & restore caveat**: Map custom vector tablespace paths consistently on replicas and disaster-recovery hosts, ensuring sufficient disk space for large indexes.
- **Operational guidance**: Plan substantial tablespace headroom to cover DiskANN index rebuilds alongside live indexes.
- **Verification items**:
  - Verify vector tables and DiskANN indexes sit on dedicated appropriate storage.
  - Confirm tablespace free space accommodates concurrent rebuild headroom.
  - Check backup/restore tests recreate custom vector tablespace paths cleanly.

### JA
- **配置範囲**: 大容量ベクトル表およびDiskANNインデックスは、高速SSD／NVMe上の専用テーブルスペース分離が有効です。
- **I/O分離**: DiskANN構築や近傍探索を分離し、重いベクトルI/OがOLTP本体テーブルスペースの応答へ影響するのを防ぎます。
- **バックアップ・復元上の注意**: レプリカやDR先でカスタムベクトルテーブルスペースパスを一貫マッピングし、十分な容量を確保します。
- **運用指針**: 稼働中インデックスと再構築領域の併存を見込んだ余力を確保します。
- **検証項目**:
  - ベクトル表・DiskANNインデックスが適切な専用ストレージにあることを確認する。
  - 再構築時の併存に耐えるテーブルスペース余力があることを確認する。
  - バックアップ／復元テストでカスタムテーブルスペースパスが再現されることを確認する。

## zhparser (`2.3`, PG15–19)

### EN
- **Placement scope**: Place large Chinese tsvector tables and GIN indexes on dedicated tablespaces when separating search I/O from OLTP tables; dictionary files reside on OS extension paths.
- **I/O isolation**: Dedicated search tablespaces keep dictionary-driven re-tokenization and GIN rebuild I/O isolated from transactional workloads.
- **Backup & restore caveat**: Back up both custom tablespace contents and custom dictionary files on OS paths together.
- **Operational guidance**: Maintain spare capacity in full-text tablespaces for temporary GIN index rebuild growth.
- **Verification items**:
  - Verify zhparser GIN indexes reside on intended tablespaces.
  - Confirm tablespace free space covers full GIN rebuild peaks.
  - Check custom dictionary OS files and tablespaces are backed up together.

### JA
- **配置範囲**: 検索I/OをOLTP表から分離する場合、大規模中国語tsvector表・GINインデックスを専用テーブルスペースへ配置します。辞書はOS拡張パス上です。
- **I/O分離**: 専用検索テーブルスペースにより、辞書更新に伴う再トークン化・GIN再構築I/Oをトランザクション負荷から分離します。
- **バックアップ・復元上の注意**: カスタムテーブルスペースとOS上のカスタム辞書ファイルの双方を合わせてバックアップします。
- **運用指針**: GIN再構築時の一時増加を吸収できる余力を全文検索テーブルスペースに確保します。
- **検証項目**:
  - zhparserのGINインデックスが想定テーブルスペースにあることを確認する。
  - 全GIN再構築ピークに耐える空き容量があることを確認する。
  - カスタム辞書ファイルとテーブルスペースが併せてバックアップされていることを確認する。
