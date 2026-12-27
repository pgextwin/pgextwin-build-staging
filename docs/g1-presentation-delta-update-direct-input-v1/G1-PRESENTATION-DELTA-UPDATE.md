# G1 exact target 最終確認 提示パック差分更新（`#1497` 以降の純増差分のみ）

本書は、基準となる `#1497`（G1 exact target 最終確認 提示パック最終更新版、HEAD `cd2804ee12d71c0269824f25460e598d78cda029`）を作り直さずに参照統合し、`#1497` 以降に追加された **3件の純増差分** と **差分なし項目の根拠** を簡潔にまとめた直接入力束です。

## 1. 分子サマリ（水増し禁止・実作業はすべて未実施維持）

| 項目 | 状態 | 根拠 |
| --- | --- | --- |
| G1提示パック差分更新 直接入力 | `0/1 → 1/1` 件 ready | 本ドラフト PR |
| G1提示パック最終更新版 直接入力 | `1/1` 件 ready（維持） | `#1497` (`cd2804ee`) |
| **実 G1 最終確認** | **`0/1` 件（維持）** | 未実施 |
| Phase B 実行直前 runbook 直接入力 | `1/1` 件 ready（純増） | `#1499` (`a03a6acb`) |
| **Phase B 実切替** | **`0/2` リポ（維持）** | 未実施 |
| 非収録候補反映パッチ ready | `21/21` 件 ready（純増） | `#1500` (`4d6a25a1`) |
| **非収録 実表示 / 実ページ切替** | **`8/29` 件 / `0/21` 件（維持）** | 未実施 |
| CLI 候補完成（実生産） | `0/1` 件（維持） | `#1498` (`2d930f77`) |
| clean 本適用（公開ドキュメント） | `0/68` 文書（維持） | `#1493` (`5b112a0f`) |

## 2. `#1497` 以降の純増差分（3件・重複 0 / 欠落 0）

### 差分 1: `#1498` — CLI v1 既存6項目 残実工程直接入力（HEAD `2d930f77c212715d45f193977d1f605bd3a5e919`）
- **位置づけ**: dot レーンの Run `52130875900`（`cli-v1-integrated-candidate` `1cfb2625`、`sourceCheck 32/32`、fixture `false 164 / true 252`、mechanical checks `28/28 PASS`）完了後における既存6項目（`list`, `download`, `verify`, `install`, `fixed-feed-url-signature`, `windows-e2e-rollback`）の残実工程直接入力。
- **G1 への影響**: 残工程 #1 の残作業範囲と、未確定の生産IDピン3種（`catalogRepositoryId`, `buildRepositoryId`, `offlineTrustRootSha256`）が `null` 維持であることを明示。CLI 候補完成自体は `0/1` 維持、新規の正式ゲート・分母は追加しない。

### 差分 2: `#1499` — clean切替 Phase B 実行直前 runbook 最終版（HEAD `a03a6acbc6fac339a6edaae61141263446987c53`）
- **位置づけ**: `#1417`・`#1495`・`#1497` を参照統合し、build 系統と catalog 系統を分離した実行直前 runbook 最終版（`0/1 → 1/1` 件 ready、Phase B 実切替 `0/2` 維持）。
- **G1 への影響**: G1 承認直後に実施する exact target 再実測・リポ改名・アーカイブ27本保護・中止条件・切り戻し手順が1本に統合された。

### 差分 3: `#1500` — 非収録未表示21件 `catalog-clean-candidate` 候補反映パッチ束（HEAD `4d6a25a100666ab10c6b48197f818bdf22b19de1`）
- **位置づけ**: `#1433`・`#1468`・`#1474` を参照統合し、`pgextwin/catalog-clean-candidate`（`b78fbc61`）の EN/JA 4サーフェス（84反映枠）で欠落していた21件の `lastReviewedOn` を補完する統一パッチ束（`git apply --check` / `postapply` / `git apply -R` 全 PASS）。
- **G1 への影響**: 非収録候補反映パッチ ready が `0/21 → 21/21` 件へ到達（実表示 `8/29`・実ページ切替 `0/21` は維持）。

## 3. `#1497` 以降で差分なしの項目（9項目・根拠付き）

- **正式結合生産 (`296/296` 枠)**: `#1497` 以降変更なし。
- **NOTICE 正式閉包 (`83/83` 枠)**: `#1497` 以降変更なし。
- **公開ドキュメント68文書（84配置）統合直接入力 (`1/1`)**: `#1493` (`5b112a0f`) から変更なし（clean 本適用 `0/68` 維持）。
- **切替前点検 人間向け統合チェックリスト＋null台帳 (`1/1`)**: `#1495` (`edc3ec1e`) から変更なし（実点検 `0/1` 維持）。
- **公開直後外部検証 直接入力 (`1/1`)**: `#1494` (`e3cd4d13`) から変更なし（実検証 `0/1` 維持）。
- **正式公開後の告知文案 直接入力 (`1/1`)**: `#1496` (`c4bae761`) から変更なし（実投稿 `0/1` 維持）。
- **非収録21件 直接入力 (`#1468`)・EN/JA 表示確認 (`#1474`)**: 既存本体は変更なし（`#1500` がパッチ束として純増）。
- **placeholder 判断12種**: 2026-12-27 20:58 JST 決定済み（公開日等=正式切替日、廃止告知90日・セキュリティ緊急時例外、セキュリティ初回応答7日以内ベストエフォート、個人メール非公開で Private Vulnerability Reporting／Discussions 集約、GA4有効化・測定IDは SEO 工程、Discussions／Private Vulnerability Reporting 有効化）。G1 で再質問しない。
- **G1 確認本体・選択肢構造・exact target 再実測原則**: `#1497` (`cd2804ee`) と同一。

## 4. `null` トークン維持状況

- **継承分（再掲せず参照維持）**: 文書 `null` トークン18種（`#1493/#1495/#1497`）＋管理者 read-only 点検5種（`#1495/#1497`）はすべて `null` 維持。
- **今回差分3PR由来の `null` 項目（7種・すべて `null` 維持）**:
  - `#1498` 生産IDピン3種: `catalogRepositoryId`, `buildRepositoryId`, `offlineTrustRootSha256`
  - `#1500` 切替実行時未確定4種: `liveCutoverExecutedAtJst`, `livePageSwitchPublishedAtJst`, `livePagesDeploymentUrlAfterCutover`, `livePostApplyCommitSha`
