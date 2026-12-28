# 構成部品条件グループB（B5 2件）直接入力バンドル

- 対象: `pljava` / `plv8`（2件）
- 進捗対象: `B直接入力 20/26 → 22/26`（B5: `0/2 → 2/2`）
- 状態フラグ: `sent: false` / `approved: false` / `published: false` / `dispatched: false`
- グループ件数（個別名非開示）: A `8` / B `26` / C `12` / D `2` = 計 `48`（本資料で扱うのは B5 の 2 件のみ）
- 上流実測日: `2026-12-28`（GitHub API・各タグの `COPYRIGHT` / `Makefile` / ルート構成を直接参照）

## 1. 一覧・固定バージョン・初回 dispatch 枠

| 拡張 | 上流リポジトリ | 固定タグ | 固定 commit SHA | 拡張ライセンス | 言語ランタイム | 初回 dispatch 枠 | オーナー判断 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `pljava` | `tada/pljava` | `V1_6_10` | `d29f8f902fe85674afee68bd23d26ee1344e189c` | BSD 系（`COPYRIGHT` / Tada AB） | JVM（`jvm.dll` / JDK・JRE） | `PG 17 x64` | 要判断（JVM非同梱参照の確認、PG19 Windows実測の扱い） |
| `plv8` | `plv8/plv8` | `v3.2.5` | `094d10827d4626d0139ab296905fdada8ebe5b74` | PostgreSQL 相当（`COPYRIGHT` / PLV8JS） | V8（JavaScript エンジン） | `PG 17 x64` | 要判断（V8静的リンク同梱可否とビルド時間許容） |

## 2. `pljava`（`tada/pljava` `V1_6_10` / `d29f8f902fe85674afee68bd23d26ee1344e189c`）

- **固定タグ選定理由**: 上流最新安定リリース（`2025-09-29` 公開）。`V100A` タグは安定リリース一覧に含まれないため除外。
- **ビルド系**: Apache Maven（`pom.xml` / `pljava-so` / `pljava-pgxs` / `pljava-packaging`）。
- **JVM ランタイムの同梱・リンク形態**:
  - **方針（推奨）: JVM は非同梱とし、利用者環境の既存 JDK/JRE（`jvm.dll`）を `pljava.libjvm_location` で参照**する。
  - **理由**: JDK/JRE 同梱は ZIP サイズの大幅増大・セキュリティ更新追従負荷・配布元（OpenJDK/Temurin 等）の GPLv2+Classpath Exception 通知および再配布管理が発生するため。
  - **動作条件**:
    - 拡張側は `pljava-so-<ver>.dll`、`pljava-<ver>.jar`、`pljava-api-<ver>.jar`、`pljava.control`、SQL を同梱する。
    - インストール案内・スモークテストでは x64 対応 JDK（`jvm.dll` の絶対パス）を事前条件として明示し、`SET pljava.libjvm_location = '...';` と `CREATE EXTENSION pljava;` の成功を確認する。
- **ライセンス通知の生成・同梱方法**:
  - `COPYRIGHT`（Tada AB / PL/Java）と、`JAVA` 商標表記、Maven 依存 jar のライセンス一覧（`mvn license:aggregate-add-third-party` 等で生成した `THIRD_PARTY_NOTICES.txt`）を配布 ZIP に同梱する。
  - JVM 非同梱時は「JVM 本体は利用者環境提供・別途ライセンス適用」である旨を README / manifest に明記する。
- **Windows 初回 dispatch 単一枠**: `PG 17 x64`（MSVC + Maven + x64 Temurin JDK）。
- **`pljava` の PG19 Windows 実測の扱い**:
  - 現行 `V1_6_10` は `2025-09-29` 公開のため、開発系 PG 19 Windows では PG 内部 API 差分（ヘッダ・シンボル・メモリコンテキスト）によるビルド失敗リスクがある。
  - **扱い方針**: PG 19 Windows は**初回リリース対象外の先行互換測定枠（実験枠）**として切り分け、まず `PG 17 x64` の単枠通過と `jvm.dll` ロード確認を優先する。PG 19 側で差分が見つかった場合は、自前パッチ維持ではなく上流 issue / 次期リリース追従で扱う。
- **オーナー判断（選択肢と推奨）**:
  - **JVM 供給方式**: (a) 非同梱・利用者環境 JDK の `jvm.dll` 参照【推奨】 / (b) Temurin JRE を同梱配布（サイズ・更新負荷増）。
  - **PG 19 Windows 実測**: (a) `PG 17 x64` 先行後に PG 19 を実験枠として別枠測定【推奨】 / (b) 初回から PG 19 を必須枠に含める。

## 3. `plv8`（`plv8/plv8` `v3.2.5` / `094d10827d4626d0139ab296905fdada8ebe5b74`）

- **固定タグ選定理由**: 上流最新タグ（`2026-11-16` 時点の `r4.0` 系と並行して GitHub Releases なしのタグ `v3.2.5` が最新安定系タグ）。
- **ビルド系**: C++17（`Makefile`: `PG_CPPFLAGS` / `PG_LDFLAGS := -std=c++17`）。Windows x64 では MSVC ビルド定義および V8 ビルド（`gn` / `ninja` / `depot_tools`）または事前ビルド済み V8 ライブラリ調達が必要。
- **V8 ランタイムの同梱・リンク形態**:
  - **方針（推奨）: V8 を `plv8` DLL へ静的リンク（単体完結）**する。
  - **理由**: 利用者環境に汎用 V8 ランタイムが常設されることは稀で、`v8.dll` 等の外部配置依存よりも PostgreSQL 拡張として自己完結させる方が導入障壁・ABI 不一致リスクが低い。
  - **条件**: ビルド時間・runner ディスク容量が大きいため、単枠検証で V8 ビルドキャッシュ戦略（artifact キャッシュ or 事前ビルド済み V8 lib の SHA-256 固定）を確定させる。
- **ライセンス通知の生成・同梱方法**:
  - `COPYRIGHT`（PLV8JS Development Group / PostgreSQL 相当ライセンス）に加え、静的リンクされる V8 本体（BSD-3-Clause）および V8 内の第三者部品（ICU / zlib / Abseil 等、`LICENSE.*` 一式）の著作権表示を `THIRD_PARTY_NOTICES.txt` として配布 ZIP へ同梱する。
  - V8 ソースの `tools/checklicenses` またはビルド時インベントリからライセンス一覧を機械抽出し、配布物ハッシュと一緒に記録する。
- **Windows 初回 dispatch 単一枠**: `PG 17 x64`（単枠可否・ビルド時間・DLL サイズ・`CREATE EXTENSION plv8;` と JS 関数実行のスモーク確認）。
- **オーナー判断（選択肢と推奨）**:
  - **V8 リンク形態**: (a) V8 静的リンク（単体完結・導入容易）【推奨】 / (b) V8 動的リンク（DLL 分離同梱・配布物管理複雑化） / (c) 事前ビルド済み V8 バイナリの別途調達・SHA 固定。

## 4. 推奨着手順序

1. `pljava`（`V1_6_10`、JVM 非同梱方針で `PG 17 x64` 単枠検証 → 後続で PG 19 を実験枠測定）
2. `plv8`（`v3.2.5`、V8 供給・キャッシュ方針確定後に `PG 17 x64` 単枠可否検証）
