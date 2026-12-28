# pg_stat_kcache 2.3.2 正式収録向け入力まとめ（候補）

## ステータス・候補参照先

- **状態**: 候補整理段階（正式公開・署名・マージはいずれも未実施）
- **staging ドラフト PR**: `pgextwin/pgextwin-build-staging` PR `#1746`
- **ブランチ**: `candidate/pg-stat-kcache-win32-io-v1`

---

## 1. 上流・ライセンス情報

| 項目 | 値 |
| --- | --- |
| 上流リポジトリ | `powa-team/pg_stat_kcache` |
| バージョン | `2.3.2` |
| タグ | `REL2_3_2` |
| コミット | `1e39814453ab747a3817cfdf4f6f6bd5c0fb9507` |
| ライセンス | PostgreSQL License 形式（Dalibo / PoWA-team） |
| `LICENSE` SHA-256 | `aa013ee4a5531a633a195d666b01794e42207c154775bfdce4a32e62cf472305` |
| `LICENSE` サイズ | 998 bytes |

---

## 2. 拡張定義・変更対象ファイル

- `extensions/pg_stat_kcache/extension.json`
- `extensions/pg_stat_kcache/adapter.ps1`
- `extensions/pg_stat_kcache/patches/pg_stat_kcache-win32-io.patch`
- `extensions/pg_stat_kcache/licenses/LICENSE`
- `extensions/pg_stat_kcache/NOTICE`
- `extensions/pg_stat_kcache/README.md`
- `extensions/pg_stat_kcache/tests/test-contract.json`
- `extensions/pg_stat_kcache/tests/smoke-test.ps1`
- `THIRD-PARTY-NOTICES.md`（行追加）

---

## 3. ビルド・対応環境・監視設定

- **対応 PostgreSQL**（`metadata/postgresql.json` の minor）:
  - `15.20`
  - `16.16`
  - `17.12`
  - `18.7`
  - `19.0`
- **プラットフォーム / ツールチェーン**: Windows x64 / MSVC
- **distribution**: `dll-sql`
- **watch**: `releases`
- **タグパターン**: `^REL(?P<version>[0-9]+_[0-9]+_[0-9]+)$`

---

## 4. 候補 ZIP 構成

### 候補 ZIP 名（5 件）

- `pg_stat_kcache-2.3.2-pg15-windows-x64.zip`
- `pg_stat_kcache-2.3.2-pg16-windows-x64.zip`
- `pg_stat_kcache-2.3.2-pg17-windows-x64.zip`
- `pg_stat_kcache-2.3.2-pg18-windows-x64.zip`
- `pg_stat_kcache-2.3.2-pg19-windows-x64.zip`

### 各 ZIP 内訳（計 28 ファイル）

| パス | 件数 | install 対象 |
| --- | --- | --- |
| `lib/pg_stat_kcache.dll` | 1 | 対象 |
| `share/extension/pg_stat_kcache.control` | 1 | 対象 |
| `share/extension/pg_stat_kcache--*.sql` | 21 | 対象 |
| `LICENSE` | 1 | 対象外 |
| `NOTICE` | 1 | 対象外 |
| `PGEXTWIN-README.md` | 1 | 対象外 |
| `UPSTREAM-README.rst` | 1 | 対象外 |
| `PACKAGE-INFO.txt` | 1 | 対象外 |

- install 対象は `dll` / `control` / `sql` のみ。

---

## 5. 依存関係・利用条件・Windows 固有の制限

### 依存関係・有効化要件

- `pg_stat_statements` 必須（`control` の `requires` に記載）
- `shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache'` の設定と PostgreSQL 再起動が必要
- 有効化コマンド: `CREATE EXTENSION pg_stat_kcache CASCADE`

### Windows 固有の制限

- Windows の `reads` / `writes` は `GetProcessIoCounters` によるプロセス I/O 転送バイト数（OS キャッシュ読み取りを含む）であり、Linux の物理ブロック I/O とは意味が異なるため直接比較不可。
- 以下のカラムは `NULL` となる:
  - `minflts`, `majflts`, `nswaps`, `msgsnds`, `msgrcvs`, `nsignals`, `nvcsws`, `nivcsws`
- PostgreSQL 18+ の `io_method=worker`（既定）では読み取りが AIO ワーカーで実行されるためバックエンドに帰属せず、`exec_reads=0` になり得る（`io_method=sync` では帰属。WAL 書き込みは両方で帰属）。
- `checkpointer` および `background writer` の書き込みは帰属しない。

---

## 6. `registry/current.json` 組み込みに必要な入力

`packages[]` へ追加するエントリ要件は以下のとおり。

### 基本メタデータ・ルーティング

- `name`: `pg_stat_kcache`
- `displayName`: `pg_stat_kcache`
- `category`: `extensions`
- `routes[]`:
  - `pgMajors`: `15`, `16`, `17`, `18`, `19`
  - `providerId`: `pgextwin-build`
  - `priority`: 既存方針に従い決定

### `release` 情報

- `approval`:
  - `status` / `reviewedBy` / `reviewedAt` / `reviewDigest`（正式承認時に確定）
- `assets[]`（5 件: `pgMajor` 15〜19）:
  - 事前確定値:
    - `assetName`: `pg_stat_kcache-2.3.2-pg{15,16,17,18,19}-windows-x64.zip`
    - `pgMajor`: `15` / `16` / `17` / `18` / `19`
    - `architecture`: `x64`
    - `assetKind`: `zip`
    - `zipProfile`: `standard`
  - 正式 Release 作成後に確定する値:
    - `bytes`
    - `sha256`
    - `releaseTag`
    - `releaseId`
    - `assetId`
    - `downloadUrl`
    - `repositoryId`

> **注意**: 候補 ZIP の `bytes` / `sha256` は正式ビルドで再生成されるため、候補値をそのまま流用しないこと。

---

## 7. 署名 feed・install grant 組み込み（正式公開時のみ実施）

- **署名 feed 組み込み**: `registry/current.json` 確定後、正式手順で feed のコンパイルおよび署名を実施する。
- **install grant 組み込み**: 正式 Release asset の provenance / attestation を基に install grant を発行する（候補 ZIP は対象外）。
- いずれも正式公開時の工程であり、本候補では未実施。

---

## 8. 正式収録に向けた確認事項

1. **現行 build ゲートでの再検証**: 正式 build リポジトリへ `extensions/pg_stat_kcache` 一式（および `THIRD-PARTY-NOTICES.md` 更新）を移す際、staging は旧スナップショットのため、現行 build の `validate` / NOTICE producer / SBOM 等の現行ゲートで再検証が必要。
2. **catalog 側の表示・移行**: Windows 固有の制限事項の掲載場所（拡張ページ / CLI 表示）を確認し、非収録ページからの移行を行う。
3. **メタデータの最終確認**: `priority`・`category`・`displayName` の最終値を確定する。
4. **上流へのパッチ還元**: `pg_stat_kcache-win32-io.patch` の上流還元要否・方針は別途判断する（本候補では未送信）。
5. **正式資産ベースの確定**: 候補 ZIP の SHA は正式 Release 資産の SHA と一致しない前提とし、`registry`・署名 `feed`・install `grant` はすべて正式 Release 資産の値および provenance / attestation で確定する。
