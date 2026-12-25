# オーナー判断材料パケット（HOLD-OWN-01 / owner-decision 1件）

> **ステータス**: `UNDECIDED_PENDING_OWNER`（未判断） / `actualApproved: false` / `actualChoice: null` / `formalIntegrationAllowed: false`  
> **統治ベースライン**: 診断済み `296/296` 枠 / 失敗修正待ち `0` / 正式収録 `0/296` / `workflow_dispatch: 0`  
> **注意**: 本資料はオーナーが判断するための材料を整理したものであり、**判断そのものは行っていません**。また、正式収録・公開・署名・マージ・`workflow_dispatch` は一切実施していません。

---

## 1. 判断事項の平易な説明

`#631` で集約され、`#646` および硬化版 v2（`#650`）で重複なし・欠落なし・false-GO 防止が検証された真のブロッカー 6 件のうち、`owner-decision` に分類される 1 件が **`HOLD-OWN-01`**（「実フレーム単位の真のオーナー承認および最終正式収録の実行許可（`0/296`）」）です。

オーナーに判断いただく事項は次のとおりです（根拠: `#631` `deduplicated-holds.json`, `#615` `owner-ready-input-packet.json`, `#630` `hold-breakdown.json`, `#646` `summary.json`, `#650` `summary.json`）。

1. **どの範囲を正式統合の対象とするか**（実証済み全中央スロット `A` / 明示された実証済みサブセットのみ `B` / 今回は見送り・現行旧公開を維持 `C`）。
2. **どの操作を誰にどこまで許可するか**（クリーン新規リポジトリ作成・設定・名称確定・署名・公開・デプロイの明示的許可。削除・課金・外部連絡は暗黙許可しない）。
3. **優先45行（`PRIORITY45`）の実フレーム単位の真の承認（`TRUE_APPROVAL_PER_ACTUAL_FRAME`: `45/45` 未承認）および最終正式収録（`FORMAL296`: `0/296`）へ進む条件をどう設定するか**。

### すでに別途決定済みの方針 vs. まだ未決定の事項
- **別途決定済み（再諮問不要）**: Q3C の GPL 準拠収録および source-in-ZIP 方針（2026-12-25 16:08 JST 決定）、クリーン新規リポジトリIDを用いる基本方向性（根拠: `#615` `owner-ready-input-packet.json`）。
- **未決定（本パケットの対象）**: 選択肢 `A` / `B` / `C` の採択、クリーン新規リポジトリ（`CLEAN2`: `0/2`）の実作成・可視性切替許可、実最終成果物に基づく `PRIORITY45`（`0/45`）および `FORMAL296`（`0/296`）の真の承認・署名・公開許可、公開後外部施策（`SEO6`: `0/6`、上流連絡 `actualApproved=0`）の個別許可。

### 重要な境界条件（false-GO 防止）
仮にオーナーが選択肢 `A` または `B` を選択しても、**オーナー判断単独では正式統合は解禁されません**。`#646`・`#650` が機械検証している通り、残り 5 件の真のブロッカー（`HOLD-DATA-01`, `HOLD-DATA-02`, `HOLD-IMPL-03`, `HOLD-LIVE-01`, `HOLD-LIVE-02`）がすべて `HOLD_OPEN` であり、実ホスト原本投入・実ビルド・実リードバック・検証済み旧復元タプルが揃うまで正式統合は `NO-GO` のままです。

---

## 2. 選択肢の比較（A / B / C）

### 選択肢 A: 実証済み・選択済みの全中央スロットと明示操作を正式許可（条件達成後）
- **内容**: 実際に実証・選択された中央スロット全範囲と、明示的に列挙された許可操作を正式に許可する。`#615` の記載通り、対象全範囲の実証証拠と検証済みロールバック可能性がすべて提示・検証された後にのみ推奨される選択肢であり、現時点の未供給・未観測状態では即時実行できない。
- **利点**:
  - 選択済み中央スロット全体を一貫したレジストリ・フィード・CLI 1.0・サイト投影へ単一整合で移行できる。
  - サブセット分割に伴う除外範囲の再投影・追加説明コストを避けられる。
- **欠点**:
  - 残り 5 件の真のブロッカー（`HOST9` の実ホスト投入、`PRIORITY45` の実ビルド・リードバック、`BRIDGE28` の実依存閉包、`NOTICE83`/`Q3C5`/`PLPGSQL5`/`ROARING5` の実最終ZIP・SBOM・観測証拠）がすべて揃うまで着工・公開できない。
  - 影響範囲が最大であり、名称確定・署名・公開工程の検証およびロールバック準備の負荷が最も高い。
- **可逆性**: 許可表明自体は実署名・実公開前であれば撤回可能。実署名・実公開後は完全な無痕跡撤回は困難であり、`#615` が要求する旧公開サービス（`build1405931353` / `catalog1405939279`）の実保持バイトおよび検証済み署名・経路復元タプルによる明示的ロールバックが必須。
- **前提条件**: `CLEAN2`（`0/2`）の実作成・リードバック、`HOST9`（`0/9`）の実ホスト投入（`HOLD-DATA-01/02` 解消）、`PRIORITY45`/`BRIDGE28`/`NOTICE83`/`Q3C5`/`PLPGSQL5`/`ROARING5` の実ビルド・実観測（`HOLD-IMPL-03`/`HOLD-LIVE-01/02` 解消）、旧サービス実保持バイトと復元タプル確認、`#608 ORDER-01` 準拠の明示承認。
- **根拠参照**: `#615` (`docs/owner-final-single-readiness-packet-v2/owner-ready-input-packet.json`), `#631` (`docs/formal-prehold-aggregation-v1/deduplicated-holds.json`), `#630` (`docs/priority-actions-45-validator-v1/summary.json`), `#650` (`docs/cross-review-646-hardening-v2/blockers-6-coverage-matrix.json`)

### 選択肢 B: 明示された実証済みサブセットのみを許可（296枠全体の合格とはしない）
- **内容**: 実証が完了した明示的なサブセットのみを正式統合の対象として許可し、その選択サブセットに合わせてレジストリ・フィード・CLI・サイト投影および除外範囲を再投影する。296枠全体の合格（`296 pass`）とは扱わない。
- **利点**:
  - 全296枠の実証完了を待たずに、実証済みサブセットへリスクを局所化して段階的に進められる。
  - 未実証スロットを除外境界として明示することで、根拠のない 296/296 正式化（false-GO）を防げる。
- **欠点**:
  - 選択サブセットに合わせたレジストリ・フィード・CLI・サイトの再投影と除外境界の整合検証が追加で必要になる。
  - 依存辺（`BRIDGE28`）や同一ビルド証跡がサブセット境界で分断されないための閉包検証が追加で必要になる。
  - 残余スロットの後続バッチで再度承認・再投影・公開手順が発生する。
- **可逆性**: 許可表明自体は実署名・実公開前であれば撤回・対象変更可能。実公開後は選択肢 A と同様に検証済み旧復元タプルによるロールバックが必要だが、対象範囲が限定されるため影響範囲は A より小さい。
- **前提条件**: 選択スロット集合と除外集合の明示定義、選択サブセット内の全実素材・実ビルド・実リードバック・依存閉包・ライセンス/NOTICE/SBOM 実証完了、サブセット整合の再投影検証、旧サービス復元タプル確認、296枠全体の合格ではない旨を明記したオーナー承認（`#608 ORDER-01` 準拠）。
- **根拠参照**: `#615` (`docs/owner-final-single-readiness-packet-v2/owner-ready-input-packet.json`), `#631` (`docs/formal-prehold-aggregation-v1/summary.json`), `#646` (`docs/true-blockers-6-coverage-v1/blockers-6-coverage-matrix.json`), `#650` (`docs/cross-review-646-hardening-v2/summary.json`)

### 選択肢 C: 判断を先送り・保留（現行旧公開サービスを維持、新規正式操作なし）
- **内容**: 現時点では正式統合の許可を行わず判断を保留し、現行の旧公開サービスを維持したまま新規の正式操作を一切行わない。`#615` の記録では、実素材・実リードバック・旧復元タプルが未完備の現段階における推奨状態として `C_DEFER_MAINTAIN_OLD_PUBLIC` が記載されている。
- **利点**:
  - 未供給・未検証の状態での誤った正式統合・公開（false-GO）リスクをゼロに保てる。
  - 現行旧公開サービスへの破壊的影響がない（`formalOperations=0`, `externalOperations=0`, `repoMutations=0`）。
  - 残り 5 件の真のブロッカー解消素材が揃った時点で、実データに基づき A または B を再判断できる。
- **欠点**:
  - 正式収録数は `0/296` のまま停止し、クリーン新規リポジトリでの正式公開および CLI 1.0 / 新フィード切替が後ろ倒しになる。
  - 公開後工程（`SEO6: 0/6`、`PGPORT` 実機確認、上流連絡 queue 79件）も開始できない。
- **可逆性**: **完全に可逆**。正式操作・リポジトリ変更・署名・公開を一切実行しないため、前提証拠が揃った任意の時点で A または B へ移行できる。
- **前提条件**: 追加の事前実ビルドや外部操作は不要（現行の読み取り専用・ドラフトPR・`NO-GO` 統治ベースラインを維持）。
- **根拠参照**: `#615` (`docs/owner-final-single-readiness-packet-v2/owner-ready-input-packet.json`), `#631` (`docs/formal-prehold-aggregation-v1/summary.json`), `#646` (`docs/true-blockers-6-coverage-v1/summary.json`), `#650` (`docs/cross-review-646-hardening-v2/summary.json`)

---

## 3. 判断を先送りした場合に何が起きるか

- **運用・公開への影響**:
  - 現行の旧公開サービスがそのまま維持され、正式収録は `0/296`（診断済み `296/296`・失敗修正待ち `0`）のまま継続する。
  - 新規の正式操作・外部操作・リポジトリ変更・`workflow_dispatch` はすべて `0` のまま維持される。
  - 公開後フェーズの施策（`SEO6: 0/6`、`PGPORT` 実機確認、上流連絡 queue 79件）は開始されない（これらは `#615`・`#631` 上、正式公開前ブロッカーではなく公開後工程）。
- **統治・検証資産への影響**:
  - 残り 5 件の真のブロッカー（`HOLD-DATA-01`, `HOLD-DATA-02`, `HOLD-IMPL-03`, `HOLD-LIVE-01`, `HOLD-LIVE-02`）はオーナー判断とは独立に `HOLD_OPEN` のまま残存し、これまでに構築した静的検証・クロス監査資産（`#631`, `#635`, `#639`, `#642`, `#645`, `#646`, `#650`）はそのまま保全される。
  - 実ホスト原本・実ビルド・検証済み復元タプルが揃うまで待つことで、根拠不足のまま承認するリスクを回避できる。
- **根拠参照**: `#615` (`docs/owner-final-single-readiness-packet-v2/owner-ready-input-packet.json`), `#631` (`docs/formal-prehold-aggregation-v1/summary.json`), `#646` (`docs/true-blockers-6-coverage-v1/summary.json`), `#650` (`docs/cross-review-646-hardening-v2/summary.json`)

---

## 4. 判断後に必要になる作業の順序

1. **判断記録とスコープ確定（対象: A / B / C）**: オーナー判断（A / B / C）と明示的許可範囲を公式記録へ反映する。**選択肢 C の場合はここで終了**し、現行旧公開を維持する（根拠: `#615`, `#631`）。
2. **クリーン新規プライベートリポジトリ作成と旧復元タプル検証（対象: A / B）**: 明示許可された範囲で `CLEAN2` の実作成・実数値ID・設定/権限リードバックを実施し、旧公開サービス（`build1405931353` / `catalog1405939279`）の実保持バイトと復元タプルを検証する。この段階では最終名称切替・正式署名は行わない（`#608 ORDER-01` 準拠、根拠: `#615`）。
3. **信頼済み Windows ホストへの原本投入（対象: A / B）**: `HOST9`（SDK 5件・ソース3件・WinFlex 1件）を実ホストへ投入し、実ハッシュ・ACL・隔離レシートを取得して `HOLD-DATA-01` / `HOLD-DATA-02` を解消する（根拠: `#615`, `#650`）。
4. **実プライベートビルド・実観測・実フレーム単位承認（対象: A / B）**: 選択対象（`PRIORITY45` 等）を標準単一スロットワークフローで実ビルドし、`BRIDGE28`・`NOTICE83`・`Q3C5`・`PLPGSQL5`・`ROARING5` の実最終ZIP/SBOM/ランタイム証跡を独立リードバックで検証し、`TRUE_APPROVAL_PER_ACTUAL_FRAME` を確定して `HOLD-IMPL-03` / `HOLD-LIVE-01` / `HOLD-LIVE-02` を解消する（根拠: `#630`, `#646`, `#650`）。
5. **許可済み最終署名・正式公開・独立リードバック（対象: A / B）**: 6/6 の真のブロッカーすべてが実データで解消された後、`#608 ORDER-01` に従い最終名称依存の署名・正式レジストリ/フィード/CLI 1.0/サイト反映を実行し、匿名ダウンロードと整合性を独立検証する。異常時は Step 2 で検証済みの復元タプルでロールバックする（根拠: `#615`, `#650`）。
6. **公開後の外部施策・PGPORT 実機確認（対象: A / B）**: 正式公開と独立リードバック完了後、別途の個別許可を得て `SEO6`・`PGPORT` 実機確認・上流連絡 queue 79件を順次実施する（根拠: `#615`, `#631`）。

---

## 5. 根拠参照一覧（PR番号・HEAD・ファイルパス）

| PR | HEAD | ファイルパス | 役割 |
|---|---|---|---|
| `#631` | `e88d9e2f8a68a34281f0255d3680090438fa20d4` | `docs/formal-prehold-aggregation-v1/summary.json` | pre-HOLD 集約サマリ（真のブロッカー6件） |
| `#631` | `e88d9e2f8a68a34281f0255d3680090438fa20d4` | `docs/formal-prehold-aggregation-v1/deduplicated-holds.json` | `HOLD-OWN-01` を含む重複除去済み6件定義 |
| `#646` | `1605471fa8013f773d722373e796a64446ea9945` | `docs/true-blockers-6-coverage-v1/summary.json` | 6件統合カバレッジ validator v1 サマリ |
| `#646` | `1605471fa8013f773d722373e796a64446ea9945` | `docs/true-blockers-6-coverage-v1/blockers-6-coverage-matrix.json` | 6件統合カバレッジマトリクス v1 |
| `#650` | `3bef5886f826370d9b3d35b8e83407f032a1ac19` | `docs/cross-review-646-hardening-v2/summary.json` | 硬化版 v2 統合カバレッジサマリ |
| `#650` | `3bef5886f826370d9b3d35b8e83407f032a1ac19` | `docs/cross-review-646-hardening-v2/blockers-6-coverage-matrix.json` | 硬化版 v2 6件マトリクス |
| `#650` | `3bef5886f826370d9b3d35b8e83407f032a1ac19` | `docs/cross-review-646-hardening-v2/cross-review-646-results.json` | `#646` 敵対的クロス監査結果（12/12 棄却、残存 FA 0） |
| `#615` | `5b875dad7fb1c832b335bb28938297c2bae570d9` | `docs/owner-final-single-readiness-packet-v2/owner-ready-input-packet.json` | 選択肢 A/B/C、`actualApproved=0`、`#608 ORDER-01` 原典 |
| `#630` | `03cb6b4e79e162584cf52064a333c68129b3ae8f` | `docs/priority-actions-45-validator-v1/summary.json` | 優先45行 validator サマリ（45/45 HOLD） |
| `#630` | `03cb6b4e79e162584cf52064a333c68129b3ae8f` | `docs/priority-actions-45-validator-v1/hold-breakdown.json` | `TRUE_APPROVAL_PER_ACTUAL_FRAME` 45/45 内訳 |
