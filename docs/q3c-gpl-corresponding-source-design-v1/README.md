# Q3C 2.0.6 GPL対応ソース提供方式の設計（ZIP / 署名 feed / CLI）

**NO-GO / NO DISPATCH / NO MERGE / NO FORMAL COLLECTION / NO PUBLISH / NO SIGN。**

本ドキュメントは、staging [#579](https://github.com/pgextwin/pgextwin-build-staging/pull/579)（Stage 0–3 実行計画・オーナー判断最小化）で唯一の先行ブロッカーだった **`q3c` 2.0.6（PG15–19、5枠）について「GPL 条件で収録する」旨のオーナー決定が完了した** ことを前提に、pgextwin の全配布形態（**バイナリ ZIP・署名 feed・CLI 取得/検証/導入・Website**）における GPL 対応ソース提供方式・ライセンス表記・NOTICE 体系・6 controls 不一致解消計画を具体設計するものである。

既存 recipe / workflow / adapter は一切変更せず、private 原本・承認 JSON・raw ログ・DLL/SQL は転載しない。診断 296/296・修正待ち 0・正式結合 0/296 を維持する。

---

## 結論サマリ（推奨方式）

1. **確定ライセンス表記**: **`GPL-2.0-or-later`**（`segasai/q3c` v2.0.6 commit `36a237667878cb8e8ece5fe98cc0d703cb056a28` の `COPYING` 原本＋全 C/H ソースヘッダの一次実測で確定）。
2. **対応ソース提供方式の推奨**: **案 A「各バイナリ ZIP 内への対応ソース直接同梱（`SOURCES/q3c-2.0.6-corresponding-source.zip`、`targets: ["zip"]`）」を単独採用**（GPL v2 §3(a) / GPL v3 §6(a) 直接充足）。
   - 実測サイズ: 対応ソース ZIP **1,531,236 B（約 1.46 MiB）**、配布 ZIP 全体 **1,683,036 B（約 1.61 MiB）** — `standard` zipProfile 上限（64 MiB）の **2.51%**。
   - **既存の中央署名パイプライン（`central-extension-attested.yml` / `central-signed-main.yml` / `generate-sbom.ps1` / `fleet-publish-release.py`）、署名 feed スキーマ（`registry-v1` / `feed-v1` / `receipt-v1`）、CLI 1.0（`V1Feed.cs` / `Program.cs` `CheckNoExtras`）を破壊的変更ゼロでそのまま通過**し、対応ソース自体も SLSA Provenance・SPDX SBOM・署名 feed の単一 `sha256` ピンで自動的に暗号保護される。
   - GPL v2 §3(b) の 3 年間書面提供義務（Written Offer）や、CLI 取得経路とソース取得経路の分離・リンク切れリスクを構造的に排除できる。
3. **法的厳格化とクリーン化（Stage 1a で実施）**:
   - **GPL v2 §2(a) 改変表示の補完**: 配布 ZIP 内 `NOTICE` に加え、対応ソース ZIP 内に `WINDOWS-MODIFICATIONS-NOTICE.txt` および `REBUILD-WINDOWS.md` を同梱し、`generated/q3c.c`・`generated/dump.c` 先頭にも改変日時・内容コメントを付与する。
   - **6 controls 不一致と staging 依存の撤去**: `q3c-corresponding-source.py` の `metadata/q3c-rehearsal.json` 依存を `extensions/q3c/corresponding-source.json` へ切り離し、`pg_jis` クリーン方針どおり本番 `pgextwin/build` へ staging/rehearsal 資産を持ち込まない構造に正規化する。

---

## 1. 一次資料に基づくライセンス実測と GPL 遵守要件

### 1.1 上流一次資料の実測（`segasai/q3c` v2.0.6）

[#576](https://github.com/pgextwin/pgextwin-build-staging/pull/576) では「`COPYING` が GPL v2 本文であることだけで正確な SPDX suffix を断定しない」ことが留意点として挙げられていた。上流固定コミットの一次ファイルを全数確認した結果は以下のとおり:

| 対象 | 実測内容 | 確認結果 |
|---|---|---|
| 上流 Pin | `segasai/q3c` tag `v2.0.6` / commit `36a237667878cb8e8ece5fe98cc0d703cb056a28` / tree `04c027b97ee3b8e127907435ed12f69b486401c` | 69 ファイル、submodule/symlink 0 |
| `COPYING` | 17,992 B / SHA-256 `32b1062f7da84967e7019d01ab805935caa7ab7321a7ced0e30ebe75e5df1670` | GNU General Public License Version 2, June 1991 全文 |
| 全 C/H ソースヘッダ | `q3c.c`, `q3cube.c`, `q3c_poly.c`, `prepare.c`, `common.h`, `gen_data.c` | 全 6 ファイルに `Copyright (C) 2004-2026 Sergey Koposov` および *"either version 2 of the License, or (at your option) any later version."* を明記 |
| その他ファイル | `my_bits.h`, `q3c.control`, `scripts/*.sql`, `README.md` | 異種ライセンス・第三者コード混入なし |
| **確定 SPDX 式** | **`GPL-2.0-or-later`** | `COPYING` 本文＋全ソースヘッダの一致により確定 |

### 1.2 結合・ビルドスクリプト・改変点の境界

- **ランタイム結合境界**: `lib/q3c.dll` の Windows PE インポートは PostgreSQL 本体（`postgres.exe`）および Windows 標準 CRT/API のみ（`q3c-rehearsal.py` で検証済み）。サードパーティ DLL や EDB SDK バイナリは一切同梱しない。PostgreSQL License は GPL-2.0-or-later と互換。
- **自前パッケージング／ビルドスクリプト**: pgextwin の自前コード（`extensions/q3c/adapter.ps1`, `exports.json`, `scripts/q3c-coff-def.py`, `scripts/q3c-corresponding-source.py` 等）はプロジェクト方針どおり **PostgreSQL License**（permissive・GPL v2/v3 互換）。対応ソースアーカイブの `windows-build/` へ完全収録する。
- **Windows ビルドにおけるソース改変／生成点**:
  1. `generated/q3c.c`: 上流 `q3c.c` の 22 個の SQL エントリポイント前方宣言に `PGDLLEXPORT ` を前置（MSVC DLL エクスポート用）。
  2. `generated/dump.c`: 上流 `prepare.c` + `q3cube.c` + `q3c_poly.c` から生成された `dump.c`（LF 正規化 SHA-256 `69b5e8810e818647dc7928480c50e449c56a0c6ca717679afb1a8eb04b0ff564`）について `),Q3C_CONST(` 境界へ改行のみを挿入（MSVC 1 行長制限回避、数値・構造不変）。
  3. `generated/q3c-version.h`: `#define Q3C_VERSION "2.0.6"\n`（上流 Makefile の `-DQ3C_VERSION` 相当）。

### 1.3 GPL v2（および v3 選択時）の必須遵守条項と対応マッピング

| 条項 | 要件 | pgextwin における充足設計 |
|---|---|---|
| **GPL v2 §1** | 著作権表示・無保証表示・ライセンス本文（`COPYING`）の原本保持（改変不可） | 配布 ZIP 直下に `LICENSE`（上流 `COPYING` 17,992 B と K4 バイト一致検証）＋ `NOTICE`（著作権・無保証・配布者明記）。対応ソース ZIP 内 `upstream/COPYING` も原本保持。 |
| **GPL v2 §2(a)** | 改変ファイルに「改変した事実」と「改変日」の顕著な通知を付与 | **今回補完**: 対応ソース ZIP 内に `WINDOWS-MODIFICATIONS-NOTICE.txt` を配置し、さらに `generated/q3c.c`・`generated/dump.c` 先頭に改変者（pgextwin）・日付・変更内容のコメントを機械付与する。 |
| **GPL v2 §3(a)**（GPL v3 §6(a) 相当） | 完全かつ機械可読な対応ソースコード（ソース＋ビルド制御スクリプト一式）をバイナリと随伴提供 | **案 A 採用**: 各バイナリ ZIP 内に `SOURCES/q3c-2.0.6-corresponding-source.zip` を同梱。`upstream/`（69 件）＋ `windows-build/`（本番ビルドスクリプト一式）＋ `generated/`（3 件）＋ `WINDOWS-MODIFICATIONS-NOTICE.txt` ＋ `REBUILD-WINDOWS.md` を機械検証付きで収録。 |
| **GPL v2 §3(b)**（回避対象） | 3 年間の書面提供申出（Written Offer） | 案 A により §3(a) で完結させるため、**§3(b) の 3 年間書面提供義務は負わない**。 |

---

## 2. ソース同梱 vs 別取得の選択肢比較と推奨

pgextwin の現行本番パイプライン（`pgextwin/build`・`pgextwin/catalog`・`pgextwin-catalog-staging` CLI 1.0）の実装制約と、Run `50877053095` の実測バイト数に基づき 3 案を比較した。

### 2.1 選択肢比較マトリクス

| 評価軸 | **案 A（推奨・既定）: バイナリ ZIP 内同梱** | 案 B（非推奨）: 別取得のみ（Release 併設＋URL/CLI 別取得） | 案 C（将来大型 GPL 向け閾値ポリシー）: 案 A 標準＋大型のみ将来 `feed/v2` 分離 |
|---|---|---|---|
| **仕組み** | 各 `q3c-v2.0.6-pg{15..19}-windows-x64.zip` 内に `SOURCES/q3c-2.0.6-corresponding-source.zip` を `targets: ["zip"]` で同梱 | バイナリ ZIP は DLL+SQL+LICENSE のみ（~150 KiB）。別途 `q3c-v2.0.6-corresponding-source.zip` を Release アセット化または別 URL で提供 | **q3c 2.0.6 は案 A を単独採用**。将来の別 GPL/AGPL 拡張で対応ソース > 10 MiB または合計 ZIP > 32 MiB の場合のみ companion asset 契約（`feed/v2` 等）を別途検討 |
| **実測サイズ** | 1.61 MiB / PG（ソース 1.46 MiB 含む）。`standard` 上限 64 MiB の **2.51%**。5 PG 計 ~8.05 MiB | バイナリ ~0.15 MiB × 5 ＋ ソース 1.46 MiB = 計 ~2.21 MiB（削減幅 5.8 MiB） | q3c は案 A と同一（1.61 MiB / PG） |
| **GPL v2 §3(a) 充足度** | **最高**。GitHub Release 直接取得・CLI 単体/一括取得・オフライン再配布の全経路でバイナリ取得＝対応ソース同時取得が保証される | **弱〜要注意**。CLI がバイナリのみ取得して URL 記載に留めると取得経路が分離し、オフライン再配布やリンク変更時に欠落リスク。CLI 同時別取得にするには大規模改修が必要 | q3c は案 A と同一（最高） |
| **中央ビルド・署名パイプライン影響** | **変更ゼロ**。`central-extension-attested.yml` / `central-signed-main.yml` の `[[ ${#zips[@]} == 1 ]]`、`generate-sbom.ps1`、`verify-central-attestation-claims.py`、`fleet-publish-release.py`（`expected_assets` 厳格一致）に完全適合 | **破壊的改修が必要**。Release への 2 本目 ZIP 追加、SBOM/SLSA 対象拡張、`fleet-publish-release.py` 契約変更が必須 | q3c は変更ゼロ |
| **署名 feed / CLI 1.0 影響** | **変更ゼロ**。`registry-v1.schema.json` / `feed-v1.schema.json` / `receipt-v1.schema.json`（いずれも `additionalProperties: false`、1 slot = 1 asset）、`V1Feed.cs`、`Program.cs`（`CheckNoExtras`）を一切変更不要 | **破壊的改修が必要**。`feed-v1` / `receipt-v1` / `V1Feed.cs` / `Program.cs` に companion source asset のダウンロード・検証・receipt 記録を追加する必要がある | q3c は変更ゼロ |
| **暗号学的保護** | 対応ソース ZIP がバイナリ ZIP の一部として **SLSA Provenance・SPDX SBOM・`SHA256SUMS.txt`・署名 feed の単一 `sha256` ピンに自動包含**される | 別アセットごとに署名・feed ピン・receipt 検証を二重管理する必要あり | q3c は案 A と同一 |
| **`$PGROOT` 導入影響** | `targets: ["zip"]`（`install` 非対象）により `$PGROOT/lib`・`$PGROOT/share/extension` を汚染しない | 汚染なし | 汚染なし |

### 2.2 推奨決定

- **`q3c` 2.0.6（PG15–19）は案 A（バイナリ ZIP 内 `SOURCES/` 直接同梱）を単独採用する。**
  - 理由: 削減できる容量は 1 PG 版あたり 1.46 MiB（5 版一括でも約 5.8 MiB）に過ぎない一方、案 B は `pgextwin/build` 署名・公開ワークフロー、署名 feed v1 スキーマ、CLI 1.0 検証契約のすべてに破壊的変更を強いる。案 A は既存アーキテクチャの不変条件と 100% 整合しつつ、最も堅牢な GPL v2 §3(a) 充足と暗号学的改ざん検知を最小工数で達成する。
- **将来ポリシー（案 C の閾値規則）**: 今後 pgextwin で他の GPL/LGPL/AGPL 拡張を検討する際の共通基準として、**「対応ソース ≤ 10 MiB かつ配布 ZIP 合計 ≤ 32 MiB（`standard` 上限の半分）なら案 A（ZIP 内 `SOURCES/` 同梱）を既定とし、超過する場合のみ `feed/v2` companion asset 契約を別設計する」** 方針を併せて定義する。

---

## 3. pgextwin 配布形態ごとの具体設計

### 3.1 ZIP パッケージ（`pgextwin/build` 中央配布物）

#### パッケージ内部レイアウト（`q3c-v2.0.6-pg{15..19}-windows-x64.zip`）

| ZIP 内パス | 出所 (`source`) | `targets` | 役割・検証 |
|---|---|---|---|
| `lib/q3c.dll` | `buildOutput` | `["install", "zip"]` | MSVC x64 ビルド成果物（45 エクスポート: `Pg_magic_func` + 22 SQL 関数 + 22 `pg_finfo_*`） |
| `share/extension/q3c.control` | `upstream` | `["install", "zip"]` | 上流 control ファイル（`default_version = '2.0.6'`） |
| `share/extension/q3c--*.sql`（18 本） | `upstream` | `["install", "zip"]` | 上流インストール／アップグレード SQL（1.5.0–2.0.6） |
| `LICENSE` | `license` (`licenses/COPYING`) | `["zip"]` | 上流 `COPYING` 原本（17,992 B、K4 バイト一致必須） |
| `NOTICE` | `license` (`licenses/NOTICE`) | `["zip"]` | GPL-2.0-or-later 通知・無保証・Windows 改変点・`SOURCES/` 所在・再ビルド案内（K4 `origin: "packaging"` ピン検証） |
| `PACKAGE-INFO.txt` | finalizer 生成 | `["zip"]` | 正式パッケージ情報（rehearsal 文言撤去、`License: GPL-2.0-or-later`・`SOURCES/` 同梱明記） |
| `PACKAGE-INFO.json` | finalizer 生成 | `["zip"]` | 既存 `schemaVersion: 1` 準拠（スキーマ変更なし） |
| `UPSTREAM-README.md` | `upstream` (`README.md`) | `["zip"]` | 上流 README 原本 |
| `SOURCES/q3c-2.0.6-corresponding-source.zip` | `buildOutput` | `["zip"]` | 完全対応ソースアーカイブ（決定論的 ZIP・下記構造） |

#### 対応ソースアーカイブ内部レイアウト（`SOURCES/q3c-2.0.6-corresponding-source.zip`）

ルートプレフィックスは `q3c-2.0.6/` とし、以下を決定論的 ZIP（`ZIP_EPOCH = (1980, 1, 1, 0, 0, 0)`、圧縮レベル 9、symlink/ディレクトリエントリ/暗号化フラグ禁止、展開上限 16 MiB・アーカイブ上限 8 MiB）で格納する:

1. `q3c-2.0.6/upstream/...`（69 ファイル）: 上流 commit `36a237667878cb8e8ece5fe98cc0d703cb056a28` の全ファイル（`COPYING` 含む、全件 SHA-256 固定検証）。
2. `q3c-2.0.6/windows-build/...`: 本番 `pgextwin/build` において `q3c.dll` をビルド・検証・パッケージ化するのに必要なスクリプト・定義一式（staging/rehearsal ファイルは一切含めない）。
3. `q3c-2.0.6/generated/q3c-version.h`, `q3c-2.0.6/generated/q3c.c`, `q3c-2.0.6/generated/dump.c`: コンパイルに実際に渡された生成・改変 C/H 入力（`q3c.c`・`dump.c` 先頭に GPL v2 §2(a) 改変コメント付与）。
4. `q3c-2.0.6/WINDOWS-MODIFICATIONS-NOTICE.txt`: GPL v2 §2(a) 改変一覧（対象ファイル・日付・変更内容・元の upstream commit）。
5. `q3c-2.0.6/REBUILD-WINDOWS.md`: MSVC + PostgreSQL Windows x64 SDK を使ったローカル単独再ビルド手順（GitHub Actions 非依存で再現可能）。

#### 信頼ホスト側での独立二重検証

- `extensions/q3c/adapter.ps1`（資格情報隔離された adapter 境界内）が `q3c-corresponding-source.py bundle` で対応ソース ZIP を生成・自己検証する。
- さらに `scripts/invoke-central-build.ps1`（`finalize-package.ps1` 後の信頼ホスト側）で、最終配布物 `dist/q3c-v2.0.6-pg<major>-windows-x64.zip` を開いて `SOURCES/q3c-2.0.6-corresponding-source.zip` を抽出し、`q3c-corresponding-source.py inspect` を独立再実行する（欠落・改ざん・未検証は fail-closed）。

#### GitHub Release 構成（`pgextwin/build`、タグ `q3c/v2.0.6-windows.1`）

既存 53 拡張と完全同一の 21 アセット構成（PG15–19 × 4 アセット［`.zip`, `.spdx.json`, `.slsa.sigstore.json`, `.spdx.sigstore.json`］＋ `SHA256SUMS.txt`）。Release ノート本文には `GPL-2.0-or-later` である旨と、各 ZIP 内 `SOURCES/q3c-2.0.6-corresponding-source.zip` に対応ソース一式を同梱している旨を明記する。

---

### 3.2 署名 feed（`pgextwin/catalog` → `feed/v1/current.json`）および Website

`pgextwin-catalog-staging` の `registry-v1.schema.json` / `feed-v1.schema.json` / `compile_feed.py` は **スキーマ無変更のまま** 以下のように収容する:

- `name`: `"q3c"`
- `displayName`: `"Q3C"`
- `category`: `"extensions"`
- `origin`: `"central"`（provider: `pgextwin/build`）
- `version`: `"2.0.6"`
- `license`: **`"GPL-2.0-or-later"`**（SPDX 標準式で統一）
- `summary`: 機能概要に加え、GPL-2.0-or-later および対応ソース同梱であることを一目で判別可能に記載（例: `"Spherical sky-indexing extension for PostgreSQL (GPL-2.0-or-later; corresponding source bundled in SOURCES/)."`）
- `zipProfile`: `"standard"`（1.61 MiB ≪ 64 MiB）
- `evidenceRefs`: 既存許可 `kind` のみを使用（`"license"` は `COPYING` 原本 SHA-256 `32b1062f...`、`"provenance"` / `"sbom"` は公式署名 Run の成果物）。
- **Website・カタログ SSOT 自動反映（2026-12-23 方針準拠）**:
  - 拡張詳細ページ・一覧カードにライセンス `GPL-2.0-or-later` と「対応ソースは各バイナリ ZIP 内 `SOURCES/` に同梱」の明示ラベルを表示。
  - 上流差分区分（`--parity`）には「Windows MSVC 移植ビルド（`PGDLLEXPORT` 付与・`dump.c` 行長正規化、上流 SQL 22 関数互換・8 件の球面/B-tree 回帰確認済み）」をカタログ正本から自動反映する。

---

### 3.3 CLI 取得・検証・将来 `install`（`pgextwin` CLI 1.0）

| CLI コマンド | 動作と GPL 対応ソースの扱い | スキーマ / コード変更 |
|---|---|---|
| `pgextwin list` / `list --query q3c` | 署名 feed から `license = GPL-2.0-or-later` と `summary`（対応ソース同梱明記）を表示 | **不要** |
| `pgextwin download q3c --pg 16` / `download --all --origin central --pg all --arch x64` | 署名 feed の単一ピンで `pg16/x64/q3c/q3c-v2.0.6-pg16-windows-x64.zip` を取得。**1 回のダウンロードでバイナリ＋`LICENSE`＋`NOTICE`＋完全対応ソース ZIP がローカルへ確定保存**される | **不要** |
| `pgextwin verify <dir>` | `CATALOG-ENVELOPE.json` の Sigstore 検証＋`DOWNLOAD-RECEIPT.json` 照合＋`ExternalOriginalZipIntegrity` による ZIP 構造・CRC32・サイズ・エントリ数・単一 SHA-256 検証＋`CheckNoExtras` 通過（`SOURCES/...` も改ざん検知対象に自動包含） | **不要** |
| `pgextwin install`（CLI 1.0 実装予定機能） | **設計契約**: ① `lib/`・`share/extension/` のみを `$PGROOT` へ配備し、`SOURCES/` は `$PGROOT` に展開しない（不要ファイル汚染防止）。② 取得済み元 ZIP は削除せず保持する（対応ソースを手元に残す）。③ 任意で `LICENSE` と `NOTICE` のみ `$PGROOT/share/doc/extension/q3c/` へ配置すると導入先でもライセンス・対応ソース所在を即確認可能 | 将来 `install` 実装時に `targets` 規約を反映 |

> **検証済み確認**: `ExternalOriginalZipIntegrity.cs` はネストされた `.zip` メンバー（`SOURCES/q3c-2.0.6-corresponding-source.zip`）を通常の通常ファイル（`0o100644`）として正常検証し、パス正規化・CRC32・単一エントリ上限（64 MiB）・総展開上限（256 MiB）・エントリ数上限（1,000）をすべて余裕をもって満たす。

---

## 4. ライセンス表記・NOTICE の 4 層構成

具体的な文面テンプレートは [`notice-templates.md`](notice-templates.md) に収録した。

1. **Layer 1 — 配布 ZIP 内 `LICENSE`**: 上流 `segasai/q3c` `COPYING`（17,992 B、SHA-256 `32b1062f7da84967e7019d01ab805935caa7ab7321a7ced0e30ebe75e5df1670`）の完全原本。`extension.json` の `license.files`（`verifyAgainstUpstream: true`）で K4 機械検証。
2. **Layer 2 — 配布 ZIP 内 `NOTICE`**: `extensions/q3c/licenses/NOTICE`（`origin: "packaging"` ピン検証）を ZIP 直下 `NOTICE` へ配置。SPDX `GPL-2.0-or-later`、著作権表示、無保証表示、非公式 Windows ビルドである旨、Windows 改変点と日付、`SOURCES/q3c-2.0.6-corresponding-source.zip` の所在と内容、pgextwin ビルドスクリプト（PostgreSQL License）との境界を明記。
3. **Layer 3 — 対応ソース ZIP 内改変通知＋再ビルド手順**: `q3c-2.0.6/WINDOWS-MODIFICATIONS-NOTICE.txt`（GPL v2 §2(a) 改変一覧）、`generated/q3c.c`・`generated/dump.c` 先頭の改変コメント、`q3c-2.0.6/REBUILD-WINDOWS.md`。
4. **Layer 4 — リポジトリ・パッケージメタデータ・カタログ表記**:
   - `pgextwin/build` 直下 `THIRD-PARTY-NOTICES.md` へ `q3c` 行（`COPYING` / `NOTICE`）と GPL 対応ソース同梱方針の注記を追加。
   - `PACKAGE-INFO.txt` から rehearsal 文言（`Unofficial, unsigned rehearsal. Not approved for distribution.`）を撤去し、正式配布用文言へ置換。
   - `pgextwin/catalog` 側で `license: "GPL-2.0-or-later"`、`summary`、`--parity`、Website 拡張ページ表示を統一。

---

## 5. PR #576 / #579 指摘の 6 controls 解消と Stage 1–3 接続計画

PR #576・#579 で特定された 6 controls 不一致（`Q3C_SOURCE_PROFILE_HOLD`）の解消仕様は以下のとおり。いずれも **Stage 1a（クリーンレシピ束の抽出）** で実装し、staging 資産は本番へ持ち込まない。

| # | Control | 現状ギャップ（staging `main` vs `rehearsal/q3c-2.0.6-windows-v2`） | クリーン本番 `pgextwin/build` 向け解消仕様 |
|---|---|---|---|
| 1 | `.gitattributes` | `main` に `q3c` 配下・`scripts/q3c-*.py`・`LICENSE`・`THIRD-PARTY-NOTICES.md` の `-text` 固定が欠落 | `/extensions/q3c/** -text`（必要ファイル個別列挙）、`/scripts/q3c-coff-def.py -text`、`/scripts/q3c-corresponding-source.py -text`、`/LICENSE -text`、`/THIRD-PARTY-NOTICES.md -text` を追加し LF/CRLF 変換を禁止 |
| 2 | Workflow | `rehearsal/q3c-2.0.6-windows-v2` が `fleet-rehearsal.yml`＋`Q3C_MANIFEST_SHA256` 専用構成に依存 | 専用 rehearsal workflow を廃止し、標準の `build-extension.yml` / `central-extension-attested.yml` → `invoke-central-build.ps1` 経路へ統合 |
| 3 | `THIRD-PARTY-NOTICES.md` | `main` にも `q3c` ブランチにも `q3c` 行が存在しない | `q3c` 行（`COPYING`, `NOTICE`）および GPL-2.0-or-later 対応ソース同梱に関する provenance 節を追加 |
| 4 | `extensions/q3c/adapter.ps1` | `scripts/q3c-corresponding-source.py` 経由で `metadata/q3c-rehearsal.json`（staging 専用）を暗黙参照 | `--manifest (Join-Path $PSScriptRoot 'corresponding-source.json')` を明示渡し、`extensions/q3c/extension.json` へ `NOTICE` 配置・正式版 `packageInfo` を反映 |
| 5 | `scripts/invoke-central-build.ps1` | `finalize-package.ps1` 後の信頼ホスト側で対応ソース ZIP の実体・整合性を独立検証するフックがない | `extension.json` に optional な対応ソース検証宣言（例: `packaging.correspondingSource`）または検証フックを設け、`finalize-package.ps1` 直後に `dist/$asset` 内の `SOURCES/*.zip` を `q3c-corresponding-source.py inspect` で独立検証し fail-closed 化 |
| 6 | `scripts/q3c-corresponding-source.py` | `metadata/q3c-rehearsal.json` ハードコード、staging 専用ファイル群（`fleet-rehearsal.yml`, `q3c-rehearsal.py`, `f06-*` 等）を収録、GPL v2 §2(a) の `WINDOWS-MODIFICATIONS-NOTICE.txt` / 生成 C 先頭コメント未出力 | ① `--manifest` 引数化（既定 `extensions/q3c/corresponding-source.json`）、② `correspondingBuildFiles` を本番ファイルのみに正規化、③ `WINDOWS-MODIFICATIONS-NOTICE.txt`＋`REBUILD-WINDOWS.md`＋`generated/q3c.c`・`generated/dump.c` 先頭改変コメント生成・検証を追加、④ `ZIP_EPOCH = (1980, 1, 1, 0, 0, 0)` へ統一 |

### Stage 2 再診断要否の判定（PR #579 最小再Run原則との整合）

- **ケース 1（推奨・法的厳格優先）**: `generated/q3c.c` および `generated/dump.c` の先頭に GPL v2 §2(a) 改変コメントを追加する場合、コンパイル入力 C ファイルのバイト列が変わる（実行意味は不変）。PR #579 の「最終 install member SHA 比較」原則に従い、Stage 2 で最終候補レシピの単一枠〜5 枠再ビルドを実行し、8 件の `sky-regression.sql` 回帰確認＋新しい `lib/q3c.dll` SHA 確定を行う。
- **ケース 2（再Run最小化オプション）**: 改変通知を `WINDOWS-MODIFICATIONS-NOTICE.txt` および配布 ZIP 直下 `NOTICE` のみに留め、`generated/q3c.c`・`generated/dump.c` のバイト列を不変とする場合、既保全 5/5 枠の `lib/q3c.dll` SHA と完全一致する可能性がある。ただし GPL v2 §2(a) の文言（*"cause the modified files to carry prominent notices"*）への文字どおりの厳格適合の観点から、**ケース 1（生成 C ファイル先頭コメント付与＋Stage 2 で最終確認）を推奨**する。

### Stage 3（正式結合準備 → 最終一括オーナー確認）への引き継ぎ事項

- 本設計により PR #579 の先行ブロッカー（① Q3C 1 拡張 5 枠）の設計要件は閉鎖される。
- Stage 1a で上記 6 controls＋`notice-templates.md` を反映したクリーン実装ドラフト PR を作成し、Stage 2 の出力比較・検証を経たうえで、Stage 3 の最終一括確認（org 作り直し・新規 Public `build`/`catalog` 作成・正式収録・署名・公開）へ合流する。
