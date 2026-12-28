# parquet_fdw・parquet_s3_fdw 候補 probe dispatch 直接入力（0/2 → 2/2, Draft Only）

- **対象拡張（2件）**: `parquet_fdw` / `parquet_s3_fdw`（グループ B3 のうち候補プローブ未実施・`dispatch_ready: true` の 2 件）
- **進捗増分**: `parquet_fdw`・`parquet_s3_fdw` 候補 probe dispatch 直接入力 **`0/2 → 2/2`**（各 `0/1 → 1/1`）。正式収録・公開・正式候補数の分子は不変。
- **根拠 staging ドラフト PR**:
  - `#1861`（B3 未確定事項確定入力, HEAD `80fb985652a861c4073dc9b4d3e46675110897c7`）
  - `#1866`（16 件正式収録対象判断表, HEAD `e240040e97c991710b1c727b538eafd533c10b84`）
  - `#1867`（対象 11 件機能保証直接入力, HEAD `54b0b720dac1d2874f103438fac1906ee0bcda68`）
- **既存 workflow 照合結果**: `pgextwin/pgextwin-build-staging` の `main` およびオープン PR 上に `parquet_fdw`・`parquet_s3_fdw` 用の候補 probe PR / workflow は未登録（`pg_parquet` の `#1775/#1794/#1802/#1817/#1822` のみ存在）。本入力票は、後段の候補 probe PR 実装・workflow 登録・Muse による単枠 `workflow_dispatch` 実行をそのまま繋げるための確定入力である。
- **除外対象**: グループ A（旧 1）・`odbc_fdw`（旧 2）は含めない。
- **安全ガード**: `draftOnly: true` / `dispatched: false` / `merged: false` / `published: false` / `formallyIncluded: false` / `signed: false` / `upstreamSent: false` / `billed: false`
- **照合日**: `2026-12-29`（JST）

---

## 1. 共通 dispatch 契約・安全ガード

- **Runner / 権限**: `windows-2022`、`permissions: contents: read`、`workflow_dispatch` のみ（自動 `push` / マトリクス並列は禁止）。
- **単枠実行順序**: 初回は **`PG 17 x64`** 単枠で MSVC ビルド・スモーク通過を確認し、成功後に `PG 18 → PG 16 → PG 15 → PG 19` の順で 1 枠ずつ個別 dispatch する。
- **成果物制限**: **receipt-only**（JSON レシートのみアップロード。バイナリ DLL・ZIP・生ログ・ソースアーカイブはアップロードしない）。
- **必須入力パラメータ**: `pg_major`（単一選択 `17` 初回、`15`/`16`/`18`/`19` 後続）、`expected_commit`（対象候補 PR の完全 40 桁 HEAD SHA）。

---

## 2. `parquet_fdw` 候補 probe dispatch 入力票

- **上流固定ピン**: `https://github.com/adjust/parquet_fdw` / tag `v0.2.1` / commit `086e567bdb0f2ce33602e9d290172c93e5053988`
- **ライセンス**: `PostgreSQL License`（上流 `LICENSE.md`）＋同梱 Apache Arrow / Parquet DLL の `THIRD-PARTY-NOTICES.md`
- **想定候補 workflow**: `.github/workflows/parquet-fdw-win32-probe.yml`（※ `main` 未登録のため、候補 probe PR 作成＋デフォルトブランチ登録が dispatch 前提）
- **入力パラメータ（初回）**: `pg_major=17`、`expected_commit=<候補 probe PR の確定 HEAD SHA>`
- **ビルド構成**: MSVC x64（C/C++11、`.def` / export 定義）、vcpkg 動的 Apache Arrow / Parquet DLL 同梱
- **期待成果物**: `receipt.json` のみ（`extension`, `pg_major`, `upstream_commit`, `vcpkg_triplet`, `dll_imports_verified`, `create_extension_ok`, `local_parquet_read_ok`, `predicate_pushdown_ok`, `license_files_present`, `scratch_cleaned`）
- **合否判定（PASS 条件）**:
  1. 固定コミット `086e567bdb0f2ce33602e9d290172c93e5053988` のチェックアウトおよび MSVC x64 ビルド・リンク成功（コンパイルエラー 0）
  2. 一時 PG 17 クラスタ上で `CREATE EXTENSION parquet_fdw;` 成功
  3. Windows パス（ドライブレター・`\` 区切り）上のローカル Parquet ファイルに対する `CREATE FOREIGN TABLE` ＋ `SELECT` 読み取り・型変換・述語プッシュダウン成功
  4. 必要な Arrow / Parquet DLL 解決確認および scratch 領域クリーンアップ完了
- **未確認事項の解消条件**:
  - Windows 候補ビルド・スモーク検証完了 → 本 probe の PG 17 初回 PASS および後続 PG 枠 PASS で解消
  - 採用版・`hasPatches`・`packagingRevision`・対応 PG 枠・Arrow/Parquet 通知・正式署名アセット → オーナー承認および正式ビルド完了で解消

---

## 3. `parquet_s3_fdw` 候補 probe dispatch 入力票

- **上流固定ピン**: `https://github.com/pgspider/parquet_s3_fdw` / tag `v1.1.1` / commit `73c5ae540910b1d85378aad4e7133d568648653c`
- **ライセンス**: `PostgreSQL-equivalent (Toshiba + adjust)`（上流 `LICENSE.md`）＋Apache Arrow / Parquet / AWS SDK C++ の `THIRD-PARTY-NOTICES.md`
- **想定候補 workflow**: `.github/workflows/parquet-s3-fdw-win32-probe.yml`（※ `main` 未登録のため、候補 probe PR 作成＋デフォルトブランチ登録が dispatch 前提）
- **入力パラメータ（初回）**: `pg_major=17`、`expected_commit=<候補 probe PR の確定 HEAD SHA>`
- **ビルド構成**: MSVC x64（C/C++17）、vcpkg 動的 Apache Arrow / Parquet ＋ AWS SDK C++（WinHTTP / Schannel TLS バックエンド優先）
- **期待成果物**: `receipt.json` のみ（`extension`, `pg_major`, `upstream_commit`, `vcpkg_triplet`, `tls_backend`, `dll_imports_verified`, `create_extension_ok`, `local_parquet_read_write_ok`, `s3_route_status`, `license_files_present`, `scratch_cleaned`）
- **合否判定（PASS 条件）**:
  1. 固定コミット `73c5ae540910b1d85378aad4e7133d568648653c` のチェックアウトおよび MSVC x64 ビルド・リンク成功（コンパイルエラー 0）
  2. 一時 PG 17 クラスタ上で `CREATE EXTENSION parquet_s3_fdw;` 成功
  3. 上流 `expected/13.12/parquet_s3_fdw_local.out`・`import_local.out` 相当のローカル Parquet 読み取り／書き込みスモーク成功（外部認証不要の閉じたローカル検証）
  4. WinHTTP / Schannel TLS 依存解決確認および scratch 領域クリーンアップ完了
- **未確認事項の解消条件**:
  - Windows 候補ビルド・ローカルスモーク検証完了 → 本 probe の PG 17 初回 PASS および後続 PG 枠 PASS で解消
  - S3 経路検証（`parquet_s3_fdw_post_server.out` 相当）または `package-limitations.json` 制限注記要否 → オーナー判断および追加試験有無で解消
  - 採用版・`hasPatches`・`packagingRevision`・対応 PG 枠・Arrow/Parquet/AWS SDK 通知・正式署名アセット → オーナー承認および正式ビルド完了で解消
