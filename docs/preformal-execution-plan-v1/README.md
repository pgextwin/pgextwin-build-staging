# 診断296/296完了後：効率順の正式結合準備計画・オーナー判断最小化（メタデータのみ）

**NO-GO / NO DISPATCH / NO MERGE / NO FORMAL COLLECTION / NO PUBLISH / NO SIGN。**
本ドキュメントは [#576](https://github.com/pgextwin/pgextwin-build-staging/pull/576)（`e1f63ed6`）・[#577](https://github.com/pgextwin/pgextwin-build-staging/pull/577)（`59b1bfb1`）・[#578](https://github.com/pgextwin/pgextwin-build-staging/pull/578)（`e72800e6`）および現行公開 `pgextwin/build`・`pgextwin/catalog`（53拡張収録済み）を横断照合し、**正式結合へ進むための残作業を効率順（時間制約・手戻り最小・再Run最小）に整理し、オーナー判断事項を最小化**する実行計画である。既存 recipe / workflow / adapter は変更せず、private 原本・承認 JSON・raw ログ・DLL/SQL は一切転載しない。診断 296/296・修正待ち 0・正式結合 0/296 を維持する。

## 1. 29生成差分・83 NOTICE・12依存bridge の照合結論

#576・#577・#578 の 296 キー一致（PG15–19 = 59/61/61/62/53、重複 0）を独立検証した。和集合は **優先 106 枠**（`Gのみ 11`・`Nのみ 65`・`G∩N 18`・`Bのみ 12`、延べ 124 から重複 18 を控除）＋ **その他 190 枠**。

| 対象群 | 枠数 | 照合結果と再Run最小化の判定 |
|---|---:|---|
| **G: 生成差分** | **29** | 内訳を実態ベースで分解すると、新規比較・条件付き再診断候補は実質 **最大 14 枠＋波及** まで圧縮できる:<br>• `pg_partman` (5): 337,874 B SQL SHA (`d0bb3f3e...`) が 55 観測と完全一致。ordinal 化単独では**再Run不要**（BGW DLL/control 一致確認のみ）。<br>• `rum` (5) + `pg_tle` (5) = 10: #550 パッチ適用の実供給 PR と実 canary（loaded DLL witness 10/10）が既に #577/#578 で結合済み。最終レシピ出力の DLL SHA が一致すれば**再Run不要**。<br>• 実質比較優先 **14 枠**: `roaringbitmap` (5, #528/#530 パッチ、依存先 `pgfaceting` 5 枠への波及判定含む)、`http` (5, Schannel-only、うち 4 枠は #577 時点で artifact 欠落)、`pg_hint_plan` PG17–19 (3, 固定 WinFlexBison 2.5.24)、`pg_bigm` PG15 (1, `_PG_init` 追加・functional smoke 例外。**現行 `pgextwin/build` の `packaging/pg_bigm.def` は全5版共通で `_PG_init` 欠落を実測確認済み**のため PG16–19 への共通適用時は 4 枠も出力比較)。 |
| **N: NOTICE/包材** | **83** | 16 拡張×5 + `pg_hint_plan` PG17–19 の 3 = 83 枠（うち 18 枠は `G∩N` として G 側と同時処理）。全 83 枠とも `manifest_install_target_delta = 0`。**純 N のみ 65 枠**は出所・原本 SHA・ZIP roster・install member 不変の静的検証のみで閉鎖でき、**ランタイム再Run不要**。#530（118 path）の一括マージは禁止し、必要な包材/NOTICE のみ cherry-pick 抽出する。 |
| **B: 依存bridge** | **12** | `pgfr_record` (4)・`pgfr_analyze` (4)・`timeseries` (4)、計 28 依存辺。共通依存元の `pg_cron` は純 N（install 不変見込み）、`pg_partman` は SQL 一致済みのため、依存元の最終 install SHA が採用診断時と不変なら **12 枠の消費者側再Runも最小化（0 件可能）**。必要なのは `invoke-central-build.ps1` の `DEPENDENCY_RUNTIME_HOLD` を #530 の Private bridge 流用ではなく正規の「同一 PG major・固定 artifact SHA・隔離 smoke」設計へ置換する純粋な実装作業のみ。 |
| **初期バッチ欠落** | **26** | #577 で現行 snapshot に artifact 期限がない 26 枠（旧報告参照 8: `vector` 5 + `pg_failover_slots` 3、未索引 18: `http` 4 + `pg_background` 5 + `pg_variables` 4 + `pgtap` 5）はすべて初期 PR #3–#57 バッチ。うち優先 106 枠と交差するのは **`http|15,17,18,19` の 4 枠のみ**。私的原本所在照合で無ければ当該枠のみ再確認。 |

## 2. オーナー判断事項の最小化（17拡張76枠 → 先行必須 1拡張5枠）

#576/#578 が `owner_category != NONE` とした **17 拡張・76 枠** を現行公開 `pgextwin/build`・`pgextwin/catalog`（53 拡張収録済み、うち 52 拡張が今回 63 拡張と重複）および既存オーナー決裁と照合した。**17 拡張中 14 拡張（65 枠）は既に正式公開済み**であり、未収録新規は `q3c` (5)・`pgtt` (5)・`pg_bulkload` (1) の 3 拡張のみ。詳細は [`owner-decision-minimization.json`](owner-decision-minimization.json) を参照。

| 区分 | 拡張 / 枠数 | 対象 | 根拠と実務閉鎖案 |
|---|---:|---|---|
| **① 先行必須のオーナー判断（唯一のブロッカー）** | **1拡張 / 5枠** | `q3c` (5, 新規) | 唯一の未収録 GPL 拡張。**「GPL 配布可否＋対応ソース提供方式（リリース同梱 vs 別アーカイブ）」の 1 問のみ**をオーナー確認する。その間も実務側で Q3C 6 controls 不整合を先に解消し、GO 即閉包可能な状態にしておく。 |
| **② 実務閉鎖：既存カタログ・ライセンス確定済み踏襲** | **9拡張 / 40枠** | `plpgsql_check` (5), `anon` (5), `h3` (5), `pg_show_plans` (5), `pg_textsearch` (3), `pg_wait_sampling` (5), `system_stats` (5), `timescaledb` (3), `timeseries` (4) | 全 9 拡張とも `pgextwin/catalog/identities/*.json` で `distributionAllowed: true`・ライセンス・説明/制限が確定公開済み。特に **`plpgsql_check`** は上流 `LICENSE` 原本（MIT）準拠で v2.12.1-windows.1 公開済みであり、上流 `META.json` の `"license": "bsd"` 差異はカタログ内部注記＋正式公開後の上流連絡リスト合流で実務閉鎖する（`sslutils` 型の権利不明ではない）。他 8 拡張も既確定の制限・外部/中央ルート方針をカタログ SSOT 自動反映で踏襲する。 |
| **③ 実務閉鎖：範囲非拡張（追加判断不要）** | **3拡張 / 15枠** | `http` (5), `odbc_fdw` (5), `pgbouncer_fdw` (5) | 全 3 拡張とも既公開。現行のローカル診断範囲をそのまま正式表記とし、外部 TLS / 外部 DSN / 実 PgBouncer 接続は未検証・非保証と明記することで**範囲拡張を行わず実務閉鎖**（将来拡張したい時のみ別起票）。 |
| **④ 過剰ゲート解除 → 最終一括確認へ合流** | **4拡張 / 16枠** | `rum` (5), `pg_tle` (5), `pg_bulkload` (1, 新規), `pgtt` (5, 新規) | `rum`・`pg_tle` は既公開（PostgreSQL / Apache-2.0）。#576/#578 の「vendor core / build map semantic proof (`UNVERIFIED_HOLD`)」は合否条件・根拠成果物・評価経路を欠くため、既存方針（曖昧な新ゲートはブロック理由にしない）により解除し、#550 ローカルパッチを `--parity`（上流差分あり・制限明記）で収録＋公開後上流連絡する既定方針を適用。新規 2 拡張の定型制限文言と合わせ、**公開直前の最終一括確認に統合**する。 |
| **⑤ 補助実務閉鎖：failure artifact 7件** | — | 失効間近 failure 7件 | 成功スロットの採用証跡に failure 生ログは不要。metadata-only のまま自然失効容認とし、オーナー判断に上げない。 |

## 3. 正式結合へ進むための効率順ロードマップ（Stage 0 → Stage 3）

時間制約（Actions artifact 失効）と手戻り・再Run最小化を軸にした実行順序。

### Stage 0【最緊急・今夜〜明日昼】：失効前 artifact の私的保全完了と 26 欠落枠の棚卸し
- **根拠（#577 `artifact-expiry-index.csv` 2026-12-25 06:55 UTC 基準実測）**: 選択候補 270 枠のうち、**今夜 21:55〜翌 03:55 JST（6–12h）だけで 178 件、翌 15:55 JST（12–24h）までにさらに 43 件**が GitHub Actions 上で失効する（直近 3–6h の 28+5 件は Muse の `preserve-2001-2156-30.json` 等と重複照合して残り回収）。これを逃すと、本来再Run不要な約 220 枠の install member 原本照合ができなくなる。
- **実務アクション**:
  1. Muse / dot の既存保全台帳（dot 40件＋Muse 累計 73件）と `artifact-expiry-index.csv` を突合し、未保全の選択候補成功 ZIP（約 178+43 件）を期限順に私的耐久保全＋SHA/CRC 検証（失敗 7 件は非取得で閉じる）。
  2. 既に snapshot 欠落の初期バッチ 26 枠（旧報告 8＋未索引 18、特に優先交差の `http|15,17,18,19`）について既存私的原本の有無を照合し、原本不在枠のみ Stage 2 の最小再確認リストへ回す。

### Stage 1【並行着手可・オーナー待ちゼロ】：クリーンレシピ束の抽出・12 bridge 正規化・Q3C 1 問投入
- **1a. 統合候補レシピ束の cherry-pick 組立**（dot / Gemini Task / agy）:
  - #530（118 path）の一括マージは行わず、29 生成差分の正本パッチ/ビルド定義（RUM #550 base+PG19 compat、pg_tle #550 C11+WinFlexBison、roaringbitmap #528、pg_bigm 共通 `.def` `_PG_init`、HTTP Schannel-only、pg_hint_plan PG17–19 Flex、pg_partman ordinal SQL）と 83 NOTICE/包材ファイルのみクリーン抽出。
  - 同時に Q3C の 6 controls 不整合（`.gitattributes` 等）を staging で解消しておく。
- **1b. 12 依存 bridge の正規設計実装**（agy / dot）:
  - `invoke-central-build.ps1` の `DEPENDENCY_RUNTIME_HOLD` を、Private bridge 流用ではなく「同一 PG major・固定 artifact SHA 検証・非 credential 隔離 smoke」の正規インターフェースへ置換。
- **1c. オーナー判断 1 問のみ投入**（Muse）:
  - `q3c` 2.0.6（5 枠）の GPL 配布可否＋対応ソース提供方式のみ番号付き選択肢でオーナー確認。他 16 拡張 71 枠は本計画の区分 ②〜④ に従い先行ブロックさせない。

### Stage 2【再Run最小化フェーズ】：296 枠の実バイト比較と差分枠だけのピンポイント再診断
- Stage 1 で組んだ最終候補レシピの出力 install member SHA と、Stage 0 保全済み readback の install member SHA / 依存 SHA を機械突合。
- **再Run 0 件で結合**: 純 N 65 枠・`pg_partman` 5 枠（BGW/control 一致確認）・`rum`/`pg_tle` 10 枠（既存 canary 10/10 一致確認）・その他 190 枠中の不変枠・依存元不変の 12 bridge 枠。
- **差分があった枠だけ単一枠再診断（Muse 個別 GO）**: `roaringbitmap` (5)＋波及 `pgfaceting` (5)、`http` (5)、`pg_hint_plan` PG17–19 (3)、`pg_bigm` (1＋共通 `.def` 影響版 4)、および初期 26 欠落枠中私的原本不在の枠のみ。

### Stage 3【正式結合準備 → 最終一括オーナー確認】
- 296 枠の 5 種 canonical digest（実効入力・install member・runtime 依存・NOTICE・outer ZIP）と、新 `catalog` SSOT（63 拡張・`--parity`・非収録 29 件・`pg_show_plans` 外部/中央ルート分離）を閉包。
- ここで初めて **org 作り直し（`-dev` 改名・非公開化・新規 Public `build`/`catalog` 作成）・正式収録・署名・公開** の最終一括オーナー確認（④ の 4 拡張注記確認を含む）を実施する。
