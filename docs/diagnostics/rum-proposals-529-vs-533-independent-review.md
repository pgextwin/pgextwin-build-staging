# RUM 1.3.15 2案の独立対比レビュー（staging `#529` vs `#533`）

> **Review / Documentation Only — 正式収録・公開・署名・マージ・CI起動なし。`expected/*.out` 無改変。**
> 依頼元: Muse / 対象リポジトリ: `pgextwin/pgextwin-build-staging`（基準 `origin/main`: `33e169ccceb5b2b73b289deba6874a5f6eaa44ab`）

---

## 1. レビュー対象と結論（Executive Summary）

### 審査対象
- **案A — staging `#529` HEAD `41bce05d3d4b8f4a75f3a89112376e959b7a794b`**（agy再設計）
  - 変更物: `extensions/rum/patches/win32-msvc-compat.patch`（473行）、`extensions/rum/adapter.ps1`（PG15–19へ登録）
  - 方式: `IsBinaryCoercible`＋既知2組のレイアウト例外による汎用ABIチェック、プレースホルダ `RumScanKey`、`xs_recheckorderby = true`＋戻り値型別下界、`WHERE` 非互換時の `GIN_SEARCH_MODE_EVERYTHING`（`recheckOnly`）フォールバック。
- **案B — staging `#533` HEAD `870b76598b955982f119b771f6050da7c6b40c39`**（dot提案＋敵対的レビューNO-GO文書）
  - 変更物: `extensions/rum/patches/rum-composite-exact-recheck.PROPOSAL.patch`（497行、非適用）、`rum-composite-exact-recheck.PROPOSAL.md`、`rum-composite-exact-recheck.ADVERSARIAL.md`
  - 方式: `rum` 拡張カタログ・シンボル・モジュールパス・複合型記述子の厳密照合＋複合型デコード、`orderRecheck` 別配列＋`float_ops` 検証＋`xs_recheckorderby = true`＋`-Infinity` 下界。敵対的レビュー自身は実装済み案（Variant A）を **NO-GO** と判定し、未実装の Variant B（全件 `EVERYTHING` 走査＋全件 `xs_recheck=true`）または Variant C（プランナでの特定パス除外）を次候補としている。
- **固定上流ソース（改変なし確認済み）**: `postgrespro/rum` 1.3.15（commit `d66640112d88572d21dc93ff873cafe3b11c9521`、tar SHA-256 `2f8d691ae675c8caaaefe20b67c14a0c3976b45b7b3b32f1e1f450050094041b`）。`sql/rum_validate.sql`・`expected/rum_validate.out` を含む全 88 テストファイル無改変。

### 結論（選定結果）

- **採用案（実装ベース）**: **`#529`（`41bce05d`）をベース採用**する。
- **ただし無修正での採用は不可（条件付き採用）**: `#529` にはソース精査で明確な欠陥・不足が5点（うち重大3点：`RumFuzzySearchLimit` 未無効化、混合マルチ `ORDER BY`・無 `WHERE` 時の `RumFullScan`/重複TID/無駄な `keyGetOrdering`、sort opfamily 未検証）存在する。**第4節に具体化した最小修正（約60〜80行）を適用し、`#533 ADVERSARIAL.md` の検証ゲート（Windows EDB PG15.20–19.0 実機MSVCビルド＋差分カナリア＋無改変35/35リグレッション）を通過するまでは、正式収録・`adapter.ps1` 本採用・マージはすべて HOLD（NO-GO）**とする。

---

## 2. 4軸の独立対比評価

### 総括比較表

| 評価軸 | `#529` (`41bce05d`, agy再設計) | `#533` (`870b7659`, dot提案 + ADVERSARIAL.md) | 優位 |
|---|---|---|---|
| **1. 意味論保持** | 根本原因（`initScanKey` の型混同UB）を `ORDER BY`/`WHERE` 両面で汎用防御。`matchSortstate != NULL` の FastScan 欠陥も修正済み。ただし **`RumFuzzySearchLimit` 未無効化**、**無WHERE+混合マルチORDER BYでの重複TID出力リスク**、**sort opfamily未検証** の3点が不足。 | `RumFuzzySearchLimit` 無効化・`insertScanItem` 全スロット定数 `-Inf` 短絡・`compareItemPointer=true`・`pg_catalog.float_ops` 検証は優秀。ただし **単一opclass/拡張名ハードコード** で `WHERE` 非互換や `rum_tsvector_hash_ops`+複合型を防御できず、**`matchSortstate != NULL` の FastScan 欠陥（否定 `!bar`+正述語での行欠落）が未修正**。 | **`#529` + 最小修正**（素の `41bce05d` 単独では引き分け〜部分劣位、最小修正で全面優位） |
| **2. ABI** | `IsBinaryCoercible`＋`getBaseType`＋組込34 opclass全監査済みの2例外（`timestamptz->timestamp`, `inet->cidr`）。新規PGインポートは約6シンボルと極小で PG15–19 安定。`sk_subtype == InvalidOid` フォールバックのみ不足。 | カタログ/拡張/`probin == "$libdir/rum"`/Cシンボル照合＋**どこからも参照されない複合型デコード（デッドコード）**により、約14+シンボル・15ヘッダ追加とABI面が過大。非拡張導入や別モジュールパスで破綻。両案とも実機 EDB PG15–19 SDK ビルドは未実施。 | **`#529`** |
| **3. 資源負荷** | 通常パス（34組込opclass）は `SearchSysCache1(PROCOID)`＋OID一致のみでほぼゼロ負荷。フォールバック時は無WHEREで `RumFullScan` 重複・混合ORDER BYで無駄な `keyGetOrdering` が発生（最小修正で解消可能）。共通課題: `iss_ReorderQueue`（`pairingheap`）のオンメモリ滞留。 | **重大な通常パス性能劣化**: 通常の `rum_tsvector_ops` の `ORDER BY` であっても全スキャン・全rescan（LATERAL/Nested Loop含む）ごとに `getExtensionOfObject(TypeRelationId, TSQUERYOID)` を呼び出し、`pg_depend` への `AccessShareLock`＋インデックス走査が発生。フォールバック時も `pg_depend` 走査×5回＋未使用 `PG_DETOAST_DATUM_COPY`。さらに Variant B は全 `WHERE` 選択性を破棄し全表ヒープフェッチ化。 | **`#529`** |
| **4. 実装可能性** | 単一完結パッチ（473行）、PG15–18単独・PG19 `pg19-compat.patch` 併用とも競合ゼロ。不足点も局所的な最小修正で完結。唯一の運用課題は実機未検証段階で `adapter.ps1` を有効化している点。 | 実装パッチ（497行）は自ら NO-GO 判定。提案先の Variant B は性能破綻リスクが大きく、Variant C（プランナフック）は PG15–19 間でパーティション/パラメータ化/Incremental Sort を網羅する必要があり実装・保守コストが過大。一方、NO-GO 統制とカナリア検証仕様は極めて高品質。 | **`#529`（コード）＋`#533`（検証ゲート）** |

---

### 2.1 意味論保持（Semantic Preservation）の詳細監査

固定上流ソース（`src/rumscan.c`, `src/rumget.c`, `src/rumsort.c`, `src/rum_ts_utils.c`, `rum_init.sql`）に対し、代表的 8 クエリパターンを両案で直接トレースした結果を以下に示す。

| # | クエリ／シナリオ | `#529` (`41bce05d`) の挙動 | `#533` (`870b7659` Variant A) の挙動 |
|---|---|---|---|
| 1 | `rum_validate.sql`（PGPRO-1175）<br>`WHERE a @@ 'bar' ORDER BY a <=> ('bar', 0)` | 型不一致検知 → プレースホルダ＋`xs_recheckorderby=true`＋`Float4GetDatum(-inf)` → Executor `IndexNextWithReorder` が `rum_ts_distance_td` を厳密評価。**正常**。 | 拡張・シンボル一致 → `orderRecheck`＋`xs_recheckorderby=true`＋`Float4GetDatum(-inf)` → Executor が厳密評価。**正常**（ただし複合型デコード結果は未使用）。 |
| 2 | 非デフォルト正規化＋`LIMIT 1`＋`rum_fuzzy_search_limit > 0`<br>`ORDER BY a <=> ('bar', 1) LIMIT 1` | **重大欠陥**: `src/rumget.c:778` の `if (RumFuzzySearchLimit > 0)` が未ガードのため、`entry->reduceResult=true` により候補TIDがランダム脱落し、厳密 top-k が破壊される。 | `if (RumFuzzySearchLimit > 0 && so->orderRecheck == NULL)` で正しく無効化。**正常**。 |
| 3 | `WHERE` なし単一複合 `ORDER BY`<br>`SELECT a FROM t ORDER BY a <=> ('bar', 0)` | `checkEmptyEntry=true` かつプレースホルダ追加で `so->nkeys == 2 > 1` となり `scanWithAddInfo=true`（`RumFullScan`）へ遷移。語数倍の重複TIDを `rum_tuplesort` で重複除去するため動作はするが非効率。 | `orderByData` 全体の `initScanKey` をスキップするため `so->nkeys == 1` → `scanWithAddInfo=false` → `collectMatchBitmap` 経路。単一エントリのため動作。 |
| 4 | 混合マルチ `ORDER BY`（`WHERE` あり／なし）<br>`ORDER BY a <=> 'foo'::tsquery, a <=> ('bar', 1)` | **重大欠陥**: 互換側キー（`'foo'`）に対しても `initScanKey` と `keyGetOrdering` を実行し、`rumgettuple` で `item->data` を破棄する。さらに無 `WHERE`（`RumFullScan`）では、posting tree の `orderEntry` が `nextEntryList` で先頭に巻き戻らないため同一TIDに異なる `item->data[0]` が付与され、`rum_tuplesort` で隣接せず**重複行が返るリスク**がある。また `useCurKey` カラム併存時は不要な `elog(ERROR)` を誘発し得る。 | 全 `orderByData` を一括スキップし、`insertScanItem` で全スロットに定数 `-Inf`、`rum_tuplesort_begin_rum` に `compareItemPointer=true` を渡すため、混合マルチ `ORDER BY` でも常に隣接・重複除去され**正常**。 |
| 5 | 否定述語＋正述語＋複合 `ORDER BY`<br>`WHERE a @@ '!bar' AND a @@ 'foo' ORDER BY a <=> ('bar', 0)` | `startScan()` で `if (entry->isPartialMatch || entry->matchSortstate != NULL)` と修正済みのため `RumRegularScan` となり安全。**正常**。 | **重大欠陥**: `startScan()` が未修正。`!bar`（`GIN_SEARCH_MODE_ALL`）で `matchSortstate != NULL, nlist == 0` のエントリが `RumFastScan` に残り、`preConsistentCheck == false` → `entryShift(..., find=true)` → `entryFindItem()` (`rumget.c:1735`) が `entry->nlist == 0` を検出して即 `isFinished = true` とし、**候補行を黙って脱落させる**。 |
| 6 | カスタム降順 sort opfamily の `ORDER BY` | **欠陥**: `rumOrderByLowerBound` が `get_func_rettype` のみ確認し sort opfamily を未検証。降順 opfamily では `-Inf`/`PG_INTxx_MIN` が最大値となり下界契約に違反。 | `get_opfamily_member`＋`get_op_opfamily_sortfamily` で `pg_catalog.float_ops`（`BTREE_AM_OID`, `PG_CATALOG_NAMESPACE`）を検証。**正常**。 |
| 7 | `ORDER BY a <=> (NULL::tsquery, 0)`（0件時／1件以上時）および `a <=> NULL::rum_distance_query` | RUM内で複合型を触らない。0件時はエラーなく0件、1件以上時は Executor の `rum_ts_distance_td` が `NULL query value is not allowed` を送出（Seq Scan+Sort と完全一致）。全体 `NULL` は `SK_ISNULL` プレースホルダ経由で Executor 評価。**正常**。 | `rumProposalDecodeDistance` は `queryIsNull` を記録するだけでエラーにしないため正常複合型では同様だが、不正ヘッダ/ドロップ列時は0件でも早期エラー。また通常 opclass の `SK_ISNULL`/空クエリ `ORDER BY` における上流のスロット欠落バグは未修正。 |
| 8 | 非互換 `WHERE` 述語 / `rum_tsvector_hash_ops`+複合型 / 非拡張導入 | `rumFillRecheckScanKey`（`GIN_SEARCH_MODE_EVERYTHING` + `recheckOnly` → `xs_recheck=true`）で全ケース UB 回避・厳密再評価。`scanGetItemRegular` の `recheckCurItem` 早期 `break` も除去済み。**正常**。 | **防御不能**: `WHERE` 非互換は素通りして型混同 UB クラッシュ。`rum_tsvector_hash_ops`＋複合型や別戦略番号は `elog(ERROR)` または素通りクラッシュ。 |

**重複TIDの `item->recheck` 欠落懸念（`#533 ADVERSARIAL.md` A2）について**:
- `src/rumget.c:2441–2449` の重複TIDスキップは最初の `item->recheck` のみを残す実装になっている。
- しかし、`IndexNextWithReorder` は `EvalOrderByExpressions` のために**すでにすべての候補TIDについて可視ヒープタプルを取得している**（`index_fetch_heap`）。したがって `rumgettuple` で `so->recheckOrderBy && scan->numberOfKeys > 0` のときに `scan->xs_recheck = true` を強制すれば、**追加のヒープフェッチコストゼロ**で、重複マージ時の `recheck` 欠落や不正opclassの述語誤判定を完全に遮断できる（`#533` Variant B のようにインデックス選択性まで捨てる必要はない）。

---

### 2.2 ABI（PostgreSQL 15–19 & Windows MSVC x64）の詳細監査

1. **組込 34 opclass の型適合性監査（`rum_init.sql` 全件確認）**
   - `rum_init.sql` 内の全 34 `CREATE OPERATOR CLASS` について `OPERATOR` 右辺型（`amoprighttype`）と `FUNCTION 3`（`extractQueryFn` 第0引数）・`FUNCTION 9`（`outerOrderingFn` 第1引数）を機械的に全数照合した。
   - 厳密一致しない組込ペアは **`rum_timestamptz_ops`（`timestamptz` → `timestamp`）** と **`rum_cidr_ops`（`inet` → `cidr`）** の2組のみであり、`#529` の `rumArgTypeCompatible`（`IsBinaryCoercible`＋`getBaseType`＋当該2組明示許可）は 34/34 すべてを正確に通常高速パスへ通す。
   - **補足不足（`#529`）**: `skey->sk_subtype == InvalidOid` のとき即 `false` を返すため、防衛的に `skey->sk_func.fn_oid` の第2引数型へフォールバックすべき。また `ANYOID`/`ANYELEMENTOID` は `FunctionCall7Coll` 経由では `fn_expr` が存在しないため、`IsBinaryCoercible` 任せにせず `ANYARRAYOID` 以外の疑似型ターゲットを除外する方が安全。

2. **PostgreSQL C API / MSVC `postgres.lib` インポート面の比較**
   - **`#529` 新規依存**: `IsBinaryCoercible`, `getBaseType`, `get_func_rettype`, `format_type_be`, `SearchSysCache1`, `ReleaseSysCache`（＋`utils/float.h` の `static inline` である `get_float4_infinity`/`get_float8_infinity`）。PG15–19 でシグネチャ変更のない最小限の安定コアAPIのみ。
   - **`#533` 新規依存**: 15ヘッダ追加のうえ `getExtensionOfObject`, `get_extension_oid`, `get_func_signature`, `get_opfamily_member`, `get_op_opfamily_sortfamily`, `get_opcode`, `get_opname`, `SearchSysCache1`, `SysCacheGetAttr`, `ReleaseSysCache`, `lookup_rowtype_tupdesc`, `ReleaseTupleDesc`, `heap_getattr`（背後シンボル `nocachegetattr`/`getmissingattr`）, `pg_detoast_datum_copy`, `text_to_cstring`。
   - **重要発見（`#533` のデッドコード）**: `rumProposalDecodeDistance()` は `lookup_rowtype_tupdesc`・`heap_getattr`・`PG_DETOAST_DATUM_COPY` を呼んで `keys[i].query`・`keys[i].method`・`keys[i].argumentIsNull`・`keys[i].queryIsNull`・`keys[i].compositeType` を格納するが、**パッチ全体を通してこれら5フィールドを読み出すコードが一切存在しない**（`rumget.c` が参照するのは `so->orderRecheck != NULL` と `resultType == FLOAT4OID` のみ）。すなわち、`#533` の複合型デコード実装は実効ゼロのデッドABI依存である。
   - なお、`src/rumget.c` は元から `#if PG_VERSION_NUM >= 120000` で `utils/float.h` をインクルードしており、両案とも `PG_FUNCTION_INFO_V1` エクスポート数（152）および `pg19-compat.patch` とのスタック適用（競合ゼロ）を維持している。
   - **共通の未証明事項**: 両案とも、EDB Windows PG15.20 / 16.16 / 17.12 / 18.7 / 19.0 の実機 SDK ヘッダ・`postgres.lib`・MSVC コンパイラによる実ビルド・リンク・実行はまだ行われていない。

---

### 2.3 資源負荷（Resource Load / Overhead）の詳細監査

1. **通常パス（34組込 opclass）のオーバーヘッド — 決定的な差**
   - **`#529`**: `SearchSysCache1(PROCOID)` と `actualType == expectedType` の即時リターンのみ。テーブルオープンなし、`palloc` なし、ほぼゼロ負荷。
   - **`#533`**: `rumProposalPrepareOrderRecheck` が `scan->numberOfOrderBys > 0` の**すべての通常 `rum_tsvector_ops` スキャンおよび全 rescan（`rumNewScanKey`）**で実行され、`palloc0` → `get_extension_oid("rum", true)` → **`getExtensionOfObject(TypeRelationId, TSQUERYOID)`** を呼ぶ。`getExtensionOfObject` は `pg_depend` テーブルを `AccessShareLock` で開き `DependDependerIndexId` を走査して閉じる処理であり、Nested Loop / `LATERAL`（`loops = 10,000` 等）で通常クエリの性能・ロック競合を著しく悪化させる。フォールバック該当時はこれが1スキャンあたり **5回** 実行され、加えて未使用の `PG_DETOAST_DATUM_COPY` も走る。

2. **フォールバックパス（RUM 側）の負荷**
   - **`#529`（現状 `41bce05d`）**: 無 `WHERE` 時に `RumFullScan`（語数倍の重複TID出力）、混合マルチ `ORDER BY` 時に互換キーの posting list 走査＋`keyGetOrdering` 計算という無駄がある（第4節 修正2で完全解消可能）。
   - **`#533`（Variant A）**: フォールバック時に全 `orderByData` をスキップするため RUM 側ソートは無駄が少ないが、`#533 ADVERSARIAL.md` が推す **Variant B** は `WHERE` 述語のインデックス絞り込みを完全に放棄して `GIN_SEARCH_MODE_EVERYTHING` でテーブル全行を列挙＋ヒープフェッチするため、高選択性 `WHERE` クエリでも $O(\text{全行数})$ のI/O・CPU負荷となる。

3. **フォールバックパス（PostgreSQL Executor 側）の共通リスク**
   - 両案とも定数 `-Infinity` 下界＋`xs_recheckorderby = true` を採用しているため、PostgreSQL の `IndexNextWithReorder` が用いる `iss_ReorderQueue`（`pairingheap` 実装、**オンメモリ専用でディスクスピル不可**）は、スキャン終端まで**一致した可視ヒープタプルを全件メモリに保持**する（`LIMIT 1` でも早期出力不可）。
   - これは `rum_tsvector_norm_ops` のような不正opclass・非インデックス化距離計算の救済フォールバックとしては妥当なトレードオフだが、大規模結果集合での OOM リスクを明示的に文書化し、カナリア計測対象とすべきである（なお `IndexNextWithReorder` は `xs_recheck` による `indexqualorig` フィルタを通過した可視行のみをキューに積むため、`#529` のように `WHERE` のインデックス絞り込みを保持する方が、Variant B よりヒープフェッチ負荷を圧倒的に抑えられる）。

---

### 2.4 実装可能性とガバナンス（Implementability & Governance）

- **`#529` (`41bce05d`)**: 構造が単純・汎用的で保守性が高く、発見された不足点も第4節の最小修正（約60〜80行）ですべて閉じた形で解決できる。唯一の統制上の問題は、実機 MSVC ビルド・カナリア検証の前に `extensions/rum/adapter.ps1` を書き換えて有効化している点であり、検証完了までは `adapter.ps1` の自動適用を分離すべき。
- **`#533` (`870b7659`)**: `.PROPOSAL.patch` 自体を自文書で NO-GO としており、代替案 Variant B は選択性喪失による性能劣化が大きく、Variant C（特定複合 `ORDER BY` パスのみをプランナから除外）は PG15–19 全メジャーのプランナフック（パラメータ化・パーティション・部分インデックス・Incremental Sort 網羅）を要し、実装・保守リスクが過大。一方、`#533` が整備した **NO-GO 統制、カナリア受け入れマトリクス、EDB SDK/ABI 証跡要件**は極めて実用的であり、検証ゲートとしてそのまま採用すべきである。

---

## 3. 採用案選定の根拠（なぜ `#529` ベースか）

1. **根本原因への汎用防御**: 型混同 UB の根本原因（`initScanKey` の引数型不整合）を `IsBinaryCoercible` で直接解決しており、`ORDER BY` だけでなく `WHERE` 述語や `rum_tsvector_hash_ops`・任意カスタム opclass まで一括防御できる（`#533` の拡張名・`"$libdir/rum"`・strategy `2` ハードコードの脆弱性を回避）。
2. **通常パスの性能・ロックリグレッション回避**: `#533` は通常の `rum_tsvector_ops` の全スキャン・全 rescan で `pg_depend` 走査（`getExtensionOfObject`）を発生させるのに対し、`#529` は通常パスへの影響が実質ゼロ。
3. **実バグ修正の先行優位**: `#529` は `startScan()` の `entry->matchSortstate != NULL` FastScan バグ（否定述語等での行欠落）および `SK_ISNULL`/空クエリ `ORDER BY` のスロット欠落バグをすでに修正している（`#533` は未修正）。
4. **最小の PG15–19 MSVC ABI 依存とデッドコード排除**: `#529` は未使用の複合型デコードを持たず、MSVC `postgres.lib` 依存面が半分以下。
5. **最小修正による高い実装可能性**: `#529` の不足点（5点）はすべて局所的な修正で解消でき、選択性を維持したまま `xs_recheck=true` 追加コストゼロで安全性も担保できる。

---

## 4. 採用案（`#529` `41bce05d`）への具体的最小修正

`#529` (`41bce05d`) をカナリア検証可能な候補へ引き上げるための最小修正を以下に具体化する。

### 修正1（必須・重大）: 厳密再評価時の `RumFuzzySearchLimit` 無効化
- **対象**: `src/rum.h`（`RumScanOpaqueData`）、`src/rumscan.c`、`src/rumget.c:startScan()`
- **内容**:
  - `RumScanOpaqueData` に `bool hasRecheckOnly;` を追加（`rumbeginscan` / `freeScanKeys` / `rumNewScanKey` で `false` 初期化、`rumFillRecheckScanKey` で `true` 設定）。
  - `src/rumget.c:778` を以下へ変更し、厳密再評価パスでの候補ランダム脱落を防止する：
    ```c
    if (RumFuzzySearchLimit > 0 && !so->recheckOrderBy && !so->hasRecheckOnly)
    ```

### 修正2（必須・重大）: `so->recheckOrderBy` 時の `ORDER BY` 一括短絡・重複TID防止・無料 `xs_recheck` 強制
- **対象**: `src/rumscan.c:rumNewScanKey()`、`src/rumget.c:insertScanItem()` / `rumgettuple()`
- **内容**:
  1. **`rumNewScanKey` の2パス化**: `orderByData[0..numberOfOrderBys-1]` を先に走査し、いずれか1つでも `(sk_flags & SK_ISNULL) != 0` または `!rumScanKeyCompatible(...)` であれば即 `so->recheckOrderBy = true` とし、全 `orderByData` について `initScanKey` を呼ばずプレースホルダ化（または全スキップ）する。互換キーのみの場合は通常どおり `initScanKey` を実行し、空 `GIN_SEARCH_MODE_DEFAULT` で `so->recheckOrderBy` が後から立った場合も後段の短絡で安全に処理する。
  2. **`RumFullScan` 回避**: `src/rumscan.c` の `if (checkEmptyEntry && so->nkeys > 1)` を `if (checkEmptyEntry && so->nkeys > 1 && !so->recheckOrderBy)` に変更し、無 `WHERE` フォールバック時は `collectMatchBitmap`（`RumRegularScan`、TID重複除去済み）を使用する。
  3. **`insertScanItem` 短絡**: `if (so->recheckOrderBy)` の場合、`keyGetOrdering()` を一切呼ばず全 `i = 0..so->norderbys-1` に `item->data[i] = -get_float8_infinity();` を格納して `rum_tuplesort_putrum()` して即 return する。
  4. **`compareItemPointer` 強制**: `rumgettuple()` の `rum_tuplesort_begin_rum` 呼び出しを `so->recheckOrderBy || so->scanType == RumFullScan` とし、万一の重複TIDも必ず隣接させる。
  5. **無料 `xs_recheck` 強制**: `rumgettuple()` で `scan->xs_recheck = item->recheck || (so->recheckOrderBy && scan->numberOfKeys > 0);` とする。`IndexNextWithReorder` はどうせ可視ヒープタプルを取得するため追加ヒープフェッチなしで全 `WHERE` 述語の厳密再評価と重複マージ時の `recheck` 欠落防止を同時に保証できる。

### 修正3（必須・重大）: `rumOrderByLowerBound()` の sort opfamily 昇順契約検証
- **対象**: `src/rumscan.c:rumOrderByLowerBound()`（ヘッダ追加: `catalog/pg_am.h`, `catalog/pg_namespace.h`, `catalog/pg_opfamily.h`, `utils/rel.h`）
- **内容**:
  - `rumOrderByLowerBound(IndexScanDesc scan, ScanKey skey, Datum *lowerBound, Oid *rettypeOut)` とし、フォールバック経路限定で以下を検証する（通常パスには一切影響しない）：
    1. `opoid = get_opfamily_member(index->rd_opfamily[attidx], index->rd_opcintype[attidx], righttype, skey->sk_strategy)` および `get_opcode(opoid) == skey->sk_func.fn_oid`。
    2. `sortfamily = get_op_opfamily_sortfamily(opoid, index->rd_opfamily[attidx])` を `SearchSysCache1(OPFAMILYOID, ...)` で引き、`opfmethod == BTREE_AM_OID && opfnamespace == PG_CATALOG_NAMESPACE` を確認。
    3. `(opfname, rettype)` が証明済みの昇順下界ペア（第一優先: `("float_ops", FLOAT4OID/FLOAT8OID)`。整数系を許容する場合も `("int2_ops", INT2OID)`, `("int4_ops", INT4OID)`, `("int8_ops", INT8OID)`, `("oid_ops", OIDOID)` に厳格限定）に一致しない場合は `ERRCODE_FEATURE_NOT_SUPPORTED` で明示エラー。

### 修正4（重要）: `sk_subtype == InvalidOid` フォールバックと疑似型ハードニング
- **対象**: `src/rumscan.c:rumScanKeyCompatible()` / `rumArgTypeCompatible()`
- **内容**:
  - `actualType = skey->sk_subtype` が `!OidIsValid(actualType)` の場合、既存インポート済みの `SearchSysCache1(PROCOID, ObjectIdGetDatum(skey->sk_func.fn_oid))` から `pronargs == 2` の `proargtypes.values[1]` を取得（新規シンボル追加ゼロ、`palloc` ゼロ）。
  - `rumArgTypeCompatible()` で `expectedType == ANYOID || expectedType == ANYELEMENTOID` のような非配列疑似型ターゲットは `IsBinaryCoercible` へ通さず `false` とする（`ANYARRAYOID` は `IsBinaryCoercible` で実配列型のみ許可される）。

### 修正5（ガバナンス必須）: `adapter.ps1` の先行有効化分離と検証ゲート統合
- **対象**: `extensions/rum/adapter.ps1` および検証手順
- **内容**:
  - Windows EDB PG15.20 / 16.16 / 17.12 / 18.7 / 19.0 実機ビルド＆カナリア通過前は、`main` 向けおよび未検証ドラフトで `adapter.ps1` を自動適用しない（検証用ブランチでのみ明示適用）。
  - 昇格ゲートとして `#533 ADVERSARIAL.md` Section 4/5 の検証要件を全面採用する：
    - 5メジャー各々の EDB 公式 SDK / `postgres.lib` / MSVC ビルド・インポート表・ロード済み DLL SHA-256 証跡
    - 強制 `Index Scan` vs 強制 `Seq Scan + Sort` の差分カナリア（正規化 method `0,1,2,4,8,16,32`・組合せ・NULL method、混合マルチ `ORDER BY`、`LIMIT 1/2/5`＋`OFFSET`、NULL/空クエリ、`PREPARE`/`LATERAL` rescan、MVCC/HOT、**`rum_fuzzy_search_limit > 0`**、否定述語 `!bar`＋正述語、`iss_ReorderQueue` 資源計測）
    - 固定上流 `REGRESS` 35/35 全件パス（`expected/*.out` 無改変）

---

## 5. 制約遵守の確認

- 正式収録・公開・署名・マージ・CI起動: **いずれも未実施（実施しない）**。
- `expected/*.out` および上流 `sql/*.sql`: **無改変**。
- 既存PR `#529` (`41bce05d`)・`#533` (`870b7659`): **無改変**（本レビューは独立した文書のみの新規ドラフトPRとして提出）。
