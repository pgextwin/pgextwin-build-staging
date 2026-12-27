# Phase B 公開切替 オーナー最終承認サマリー（1枚版）

> **位置づけ**: Phase B（2リポジトリ一括切替）の直前に、オーナーが「公開切替へ進んでよいか」を1枚で判断するための確認書です。本書は **staging ドラフト専用** であり、正式収録・公開・実署名・マージ・改名・Public化/非公開化・削除・上流送信・課金はいずれも未実施です。

## 1. いまの確認状況（直近の実測結果・HEAD `9db2ef3`）

候補ブランチ（HEAD `9db2ef3`）で、公開切替前の主要チェック3本がいずれも **成功（success）** しています。

| チェック項目 | 実行ID（Run ID） | 結果 | 補足 |
| --- | --- | --- | --- |
| Windows CLI 候補ビルド（`cli-v1-candidate-build`） | `52164260529` | **success** | 候補 `pgextwin.exe` 生成・動作確認済み |
| CLI 契約フィクスチャ試験（`cli-contract-fixtures`） | `52164295745` | **success** | 契約テスト通過 |
| 署名フィード dry-run | `52164260518` | **success** | 署名・公開なしの事前検証のみ |

- **候補 `pgextwin.exe` の実測 SHA-256（候補値）**:
  `ff25d23ee9c50babd55fe0d0e7708d4ae5368eaf77bb98711e65914764dd0863`
  - **重要**: 上記は **候補ビルド（HEAD `9db2ef3`）の実測値であり、正式 Release の確定値ではありません**。正式 Release・実署名後に確定した値を別途反映します。

## 2. CLI 確定で即適用できる4文書の最終整合結果（4/4件 確認済み）

PR #1440（HEAD `a93dca01ba08c83f4aba55a9c1fb725b72d0f7a9`）の改訂ドラフト4文書を全文照合し、**4件すべて文面整合 OK** を確認しました。

| 対象文書 | 行数 / EN・JA対称 | 残プレースホルダ（3項目のみ） | 判定 |
| --- | --- | --- | --- |
| `docs/website/website-copy-en.md` | 25行（JAと完全対称） | `{{CLI_RELEASE_TAG}}` / `{{CLI_EXE_URL}}` / `{{CLI_SHA256}}` | **OK（即適用可）** |
| `docs/website/website-copy-ja.md` | 25行（ENと完全対称） | `{{CLI_RELEASE_TAG}}` / `{{CLI_EXE_URL}}` / `{{CLI_SHA256}}` | **OK（即適用可）** |
| `site/en/docs/install.md` | 57行（JAと完全対称） | `{{CLI_RELEASE_TAG}}` / `{{CLI_EXE_URL}}` / `{{CLI_SHA256}}` | **OK（即適用可）** |
| `site/ja/docs/install.md` | 57行（ENと完全対称） | `{{CLI_RELEASE_TAG}}` / `{{CLI_EXE_URL}}` / `{{CLI_SHA256}}` | **OK（即適用可）** |

- **確認済みの共通ルール**: PostgreSQL 15〜19・非侵襲 CLI（`list` / `download` / `verify`）・非収録29件の別掲維持・個人メール非公開（`mailto:` 0件）・セキュリティ初回応答7日以内ベストエフォート。
- **未確定値の扱い**: 候補 SHA-256 は4文書に書き込まず、`{{CLI_SHA256}}` 等のまま維持しています（正式 Release 確定値で一括置換します）。

## 3. オーナーへのお願い（Go / No-Go 確認ポイント）

以下4点に問題がなければ、Phase B 一括切替の実行をご承認ください。

1. **正式 Release 値での差し替え**: 候補値（`ff25d23ee9c5...`）ではなく、正式署名・正式 Release で確定した `CLI_RELEASE_TAG` / `CLI_EXE_URL` / `CLI_SHA256` を4文書へ投入する運用でよいか。
2. **Phase B（2リポジトリ公開切替）の着手タイミング**: `build` / `catalog` の公開切替および G1 実確認へ進んでよいか。
3. **公開後の連絡窓口方針**: 個人メール非公開のまま、GitHub Discussions / Issues / Private Vulnerability Reporting（7日以内ベストエフォート）で開始してよいか。
4. **切替後に別承認で進める作業**: 上流79件への実送信・公開告知・SEO 登録は、今回の Phase B 切替とは切り離し、別途オーナー承認後に実施する運用でよいか。

## 4. 現在の安全境界（すべて維持中）

- 切替承認提示サマリー: **0/1 → 1/1 件 ready**（4文書整合確認: **4/4 件 PASS**）
- 未実施を維持: 正式収録 / 公開 / 実署名 / マージ / 改名 / Public化・非公開化 / 削除 / 上流送信（0/79） / 実告知（0/1） / SEO（0/6） / 課金
