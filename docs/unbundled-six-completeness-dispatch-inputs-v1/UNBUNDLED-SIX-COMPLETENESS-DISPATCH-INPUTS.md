# Unbundled 6 Completeness Items — Direct Dispatch Inputs Pack (HOLD)

実行順序第4手の「非収録補完6件」について、一次資料（`pgextwin/private-prep` `candidate/final-296-v1` 再実測 HEAD、PR `#592`・`#617`・`#682`・`#684`・`#687`・`#700`・`#713`・`#714`）から対象6件（全29枠）を特定し、次回手動 `workflow_dispatch` の直接入力パックをまとめました。

- **Re-Measured Live `candidate/final-296-v1` HEAD**: `2800cdec26a0412414040d49ba179c9f0c99085b`
- **Staging `origin/main` HEAD**: `33e169ccceb5b2b73b289deba6874a5f6eaa44ab`
- **Target Scope**: `6` 件（`catalog/registry/private/current-six-scope.json` および `central-candidates.json` `upstreamScopeClass == "D"` 完全一致）、計 **`29` 枠**（PR `#592` 優先45枠内 **`5` 枠** [`pg_partman` `seq 15..19`] ＋ `otherSlots` **`24` 枠** [残5拡張]）
- **Overall Verdict**: **`NO-GO / HOLD`（ready: `0/6` 件、`0/29` 枠）**
- **Governance**: 正式収録・公開・署名・マージ・`workflow_dispatch` 実行・リポジトリ作成/改名/公開化/削除なし。dot 担当領域（`seq1` / `q3c` / PR `#712`・`#708`）への変更なし。検証器 hardening・cross-review・メタ集計なし。未確定入力（`null`）の捏造なし。

## Target 6 Items Summary (`29` Slots)

| # | extension | version / ref | slots | PR `#592` bucket | fixed inputs | `null` inputs | ready | unbundled scope (`current-six-scope.json`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `pg_partman` | `5.5.1` (`v5.5.1`) | 5 (PG 15–19) | `actions` (`seq 15..19`) | `3/6` (`expected_commit`, `slot`, `mode`) | `3/6` (`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `0/5` | 現行版のSQLによるパーティション管理と、設定した場合のBGW保守が対象です。Python補助ツール3本は本ZIPに含まれません。 |
| 2 | `pg_statviz` | `1.3` (`v1.3`) | 5 (PG 15–19) | `otherSlots` | `2/6` (`expected_commit`, `slot`) | `4/6` (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `0/5` | 現行版のSQL統計収集・保存が対象です。Pythonの可視化CLI・依存wheelは本ZIPに含まれません。 |
| 3 | `pg_variables` | `1.2.1` (`v1.2.1`) | 4 (PG 15–18) | `otherSlots` | `2/6` (`expected_commit`, `slot`) | `4/6` (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `0/4` | 現行版の新規導入とSQLによるセッション変数が対象です。旧SQL版1.0からの更新は、このZIPの確認範囲外です。 |
| 4 | `pgtap` | `1.3.4` (`v1.3.4`) | 5 (PG 15–19) | `otherSlots` | `2/6` (`expected_commit`, `slot`) | `4/6` (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `0/5` | 現行版の新規導入とSQLのTAPアサーションが対象です。旧版からの更新や別導入の補助ツールは確認範囲外です。 |
| 5 | `pg_background` | `2.0.5` (`v2.0.5`) | 5 (PG 15–19) | `otherSlots` | `2/6` (`expected_commit`, `slot`) | `4/6` (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `0/5` | 現行版の新規導入とバックグラウンドワーカーの起動・結果・終了が対象です。旧SQL版1.8からの更新は確認範囲外です。Windowsの実行中の取消は上流の注意どおりベストエフォートです。 |
| 6 | `vector` | `1.0.0` (`v1.0.0`) | 5 (PG 15–19) | `otherSlots` | `2/6` (`expected_commit`, `slot`) | `4/6` (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `0/5` | 現行版のベクトル型・演算・HNSW/IVFFlat索引が対象です。下流開発用のCヘッダーは本ZIPに含まれず、開発SDKではありません。 |

## Primary-Source Workflow Compatibility Audit (`@ 2800cdec`)

1. **`pg_partman`（優先45内 5枠: `seq 15..19`）**: `single-slot-final.py:301-304` は `slot` を受理し、`single-slot-final.yml` / `single-slot-final.py:310-313` は `mode: build_compare` を受理するため **`3/6` 確定**（`expected_commit`, `slot`, `mode`）・**`3/6` `null`**（`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`）。ただし `single-slot-final.py:84-86,315-328` の `same_run` は `pg_tle|17` と `q3c` `BUILD_COMPARE` 限定であり、`pg_partman` は未対応。また `build/extensions/pg_partman/extension.json` には Python 補助ツール3本・`doc/*.md` は未収録（`windows-package.ps1:367-368` は `install` ターゲットでの `doc/` を不可とする）。
2. **残5件（`otherSlots` 24枠: `pg_statviz` 5・`pg_variables` 4・`pgtap` 5・`pg_background` 5・`vector` 5）**: `single-slot-final.py:301-309` が優先45＋`q3c` 以外を `EXACT_ONE_REVIEWED_PRIORITY_SLOT` で fail-closed 拒否し、`single-slot-final.yml` にも通常枠／補完向け build-only `mode` が存在しないため、PR `#713` と同一根拠で **`2/6` 確定**（`expected_commit`, `slot`）・**`4/6` `null`**（`mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [Muse]）。
3. **他パックとの非重複**: PR `#617`（NOTICE 83）・PR `#713`（NOTICE 通常61）との重複は **`0/29` 枠**。PR `#714`（bridge 28辺）の consumer 枠との重複も **`0/29` 枠**（`pg_partman|15..18` は `timeseries|15..18` の上流 provider 4辺として参照される側）。
4. **実測した個別レシピ差分**:
   - `pg_statviz`: `extension.json` は `v1.3` / `sqlVersion: "1.3"` だが、`packaging.files[1].requiredMatches` が `pg_statviz--1.2.sql` / `pg_statviz--1.1--1.2.sql` のまま。
   - `pg_background`: `staging` `origin/main` には存在せず、`private-prep/build/extensions/pg_background/` のみに存在。
   - `vector`: `build/scripts/windows-package.ps1:367-368` の `install` ターゲット `.h` 許可正規表現が `^include/[^/]+\.h$` のため、C ヘッダーを `include/server/extension/vector/*.h` に収録する場合は scoped 拡張が必要。

## Blockers by Owner

- **`Owner`**:
  - `OWNER-SCOPE-SIX-DECISION`: 6件それぞれについて `current-six-scope.json` の 1.0 非収録維持とするか、実ZIPへの補完収録を行うかの最終スコープ判断。
- **`dot`**:
  - `DOT-WF-SLOT-45-ONLY` / `DOT-WF-MODE-UNSUPPORTED`（24枠: `pg_statviz`, `pg_variables`, `pgtap`, `pg_background`, `vector`）: `single-slot-final.py:301-309` の優先45限定解除および通常枠 build-only `mode` の追加。
  - `DOT-SAME-RUN-PARTMAN-NOT-WIRED`（5枠: `pg_partman`）: `same_run` 経路の拡張、またはローカル原本＋toolchain/transport/WinFlex receipt 経路の整備。
  - `DOT-RECIPE-SUPPLEMENT-IF-BUNDLED`（補完収録を選択した項目）: 各 `extension.json` 更新および `effective-recipes.json` 再計算（`expected_commit` 再固定が必要）。
  - `DOT-WINDOWS-PACKAGE-HEADER-PATH-IF-BUNDLED`（`vector` 5枠、`install` 収録時）: `windows-package.ps1:368` のヘッダー配置パス拡張。
  - `DOT-PG-STATVIZ-V13-REQUIRED-MATCHES`（`pg_statviz` 5枠）: `extension.json` `requiredMatches` の `v1.3` 整合。
- **`Muse`**:
  - `MUSE-SEQ-ORDER-15-TO-19`（`pg_partman` 5枠）: PR `#592` 優先順序 `seq 15..19` の直列ゲート。
  - `MUSE-1` / `MUSE-2` / `MUSE-3`（全29枠）: 手動 dispatch 時の `allow_pinned_get`、`sdk_preflight`（15分有効）、`private_input_envelope` の供給。
- **`Gemini`**: なし（本パック生成・一次資料再実測完了）。
